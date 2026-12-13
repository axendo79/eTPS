"""Fixed public plan. Only package-owned programs in disposable directories."""
import base64
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns, sleep
from uuid import uuid4

from experiments.frameworks.measurement import Span, occupied
from experiments.instrumentation.evidence import parse
from experiments.operations.artifacts import clamp_patch, research
from .geometry import Design, inspect_mesh
from .storage import CUTS, MODES, valid_match

SCAD = Path("/usr/bin/openscad")
WORKER = Path(__file__).resolve().with_name("worker.py")
PLAN = ("software", "extract", "pool", *MODES, "cad", "cad-wide", "wrong", "interrupt")
DESIGNS = {"cad": Design(), "cad-wide": Design(32, 8, 10, 2)}
CONTROLS = ("missing", "hang")
SOURCE = b"def clamp(x):\n    return x\n"
CSV = 'name,count,active\n"alpha, east",7,1\nbeta,5,0\nzero,0,1\n'
PAPERS = [
    dict(id="primary", hits=4, total=20, withdrawn=False),
    dict(id="retracted", hits=19, total=20, withdrawn=True),
    dict(id="replication", hits=5, total=10, withdrawn=False),
]


def child_env(folder):
    env = {key: str(folder) for key in ("HOME", "TMP", "TEMP", "TMPDIR", "USERPROFILE")}
    if os.name == "nt":
        env["SystemRoot"] = os.environ["SystemRoot"]
    return dict(env, QT_QPA_PLATFORM="offscreen", LC_ALL="C")


def _wait(proc, timeout):
    # Per-child counters avoid charging siblings' CPU or high water to this process.
    if not hasattr(os, "wait4"):
        proc.wait(timeout=timeout)
        return {}
    deadline = monotonic_ns() + int(timeout * 10**9)
    while True:
        pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
        if pid:
            proc.returncode = os.waitstatus_to_exitcode(status)
            return {"cpu_ns": round((usage.ru_utime + usage.ru_stime)*10**9),
                    "peak_rss_bytes": usage.ru_maxrss * (1024 if sys.platform == "linux" else 1)
                    if sys.platform in ("linux", "darwin") else None}
        if monotonic_ns() >= deadline:
            raise subprocess.TimeoutExpired("fixture", timeout)
        sleep(.002)


def _launch(folder, action, session, design=None):
    if action == "render" and design is not None:
        if not SCAD.is_file():
            return {"action": action, "state": "unavailable"}
        (folder / "pair.scad").write_bytes(design.program())
        command = [str(SCAD), "--export-format", "asciistl", "-o", "result", "pair.scad"]
    elif action in ("patch", "regression", "pool", "extract", "interrupt", "wrong", *CONTROLS,
                    *MODES, *("seed-"+m for m in MODES)):
        command = [sys.executable, "-IBS", str(WORKER), action, session]
    else:
        raise ValueError("unapproved action")
    stats = dict(cpu_ns=None, peak_rss_bytes=None)
    timeout = .05 if action == "hang" else 15
    with (folder / "stderr").open("wb") as log:
        start = monotonic_ns()
        with subprocess.Popen(command, cwd=folder, env=child_env(folder), stdin=subprocess.DEVNULL,
                              stdout=subprocess.DEVNULL, stderr=log, shell=False) as proc:
            try:
                stats.update(_wait(proc, timeout))
                state = ("unavailable" if proc.returncode == 78 else
                         "failed" if proc.returncode else "exited")
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
                state = "timeout"
            finally:
                if proc.returncode is None:
                    proc.kill()
                    proc.wait()
        end = monotonic_ns()
    row = dict(action=action, state=state, code=proc.returncode, start_ns=start,
               end_ns=end, elapsed_ns=end-start, **stats)
    if action == "render":
        row["parameters_mm"] = dict(vars(design))
        match = re.search(rb"Total rendering time: (\d+):(\d+):(\d+)\.(\d{3})",
                          (folder / "stderr").read_bytes())
        if match:
            hours, minutes, seconds, ms = map(int, match.groups())
            row["render_ms"] = ((hours*60+minutes)*60+seconds)*1000+ms
    return row


def verify(name, raw, session):
    """Fixed acceptance rules. Treat malformed output as a failed delivery."""
    try:
        if name in DESIGNS:
            return inspect_mesh(raw, DESIGNS[name])
        if name == "software":
            return {"cases": 201} if clamp_patch(raw) and raw != SOURCE else None
        if name == "extract":
            rows = json.loads(raw)
            if rows == [["alpha, east", 7], ["zero", 0]] and all(type(n) is int for _, n in rows):
                return {}
            return None
        if name == "pool":
            return {} if research(raw) else None
        if name in MODES:
            result = parse(raw)
            if result.get("session") != session:
                return None
            answers = result.get("answers")
            return {} if (answers == [[2, "blue"], [3, None], [4, "green"]]
                          and all(valid_match(v, cut) for v, cut in zip(answers, CUTS))) else None
        if name in ("wrong", "interrupt", *CONTROLS):
            return {} if raw == b"verified" else None
    except (ValueError, KeyError, TypeError, RecursionError):
        return None
    raise ValueError("unplanned task")


def _schedule(name):
    if name == "software":
        return [[("patch", None), ("regression", None)]]
    if name in MODES:
        return [[("seed-"+name, None), (name, None)]]
    if name in DESIGNS:
        final = [("render", DESIGNS[name])]
        return [[("render", Design(gap=2))], final] if name == "cad" else [final]
    if name in (*PLAN, *CONTROLS):
        return [[(name, None)]]
    raise ValueError("unapproved task")


def _attempt(name, steps, session, folder):
    if name == "software":
        (folder / "clamp.py").write_bytes(SOURCE)
    if name == "extract":
        (folder / "source.csv").write_text(CSV, encoding="utf-8")
    if name == "pool":
        (folder / "papers.json").write_text(json.dumps(PAPERS), encoding="utf-8")
    calls = []
    result = dict(state="failed", calls=calls)
    if name in DESIGNS:
        result["target_mm"] = dict(vars(DESIGNS[name]))
    for index, (action, design) in enumerate(steps):
        path = folder / "result"
        call = _launch(folder, action, session, design)
        calls.append(call)
        if call["state"] != "exited":
            result["state"] = call["state"]
            return result
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
            result["state"] = "bad_delivery"
            return result
        raw = path.read_bytes()
        call["sha256"] = sha256(raw).hexdigest()
        if index < len(steps)-1:
            if action == "patch" and (raw != (folder / "clamp.py").read_bytes() or not clamp_patch(raw)):
                return result
            if action.startswith("seed-"):
                try:
                    if parse(raw) != {"seeded": session}:
                        return result
                except (ValueError, RecursionError):
                    return result
            path.unlink()
    if name in DESIGNS:
        start = monotonic_ns()
        export = folder / "export.stl"
        export.write_bytes(raw)
        result["export_ns"] = monotonic_ns() - start
        if export.read_bytes() != raw:
            return result
    if name in MODES:
        try:
            data = parse(raw)
        except (ValueError, RecursionError):
            data = {}
        result.update(retrieval_ns=None, response_bytes=None)
        sizes = data.get("response_bytes")
        if (name == "external" and data.get("session") == session and type(sizes) is list
                and len(sizes) == 3 and all(type(n) is int and 0 < n <= 4096 for n in sizes)):
            result["response_bytes"] = sizes
        times = data.get("retrieval_ns")
        if (data.get("session") == session and type(times) is list and len(times) == 3
                and all(type(n) is int and n >= 0 for n in times) and sum(times) <= call["elapsed_ns"]):
            result["retrieval_ns"] = times
    proof = verify(name, raw, session)
    result.update(state="verified" if proof is not None else "rejected", proof=proof,
                  bytes=len(raw), sha256=call["sha256"])
    if proof is not None:
        result["artifact_base64"] = base64.b64encode(raw).decode("ascii")
    return result


def run_task(name):
    schedule = _schedule(name)
    session = uuid4().hex
    start = monotonic_ns()
    attempts = []
    for steps in schedule:
        try:
            with TemporaryDirectory() as root:
                attempt = _attempt(name, steps, session, Path(root))
        except (OSError, ValueError, subprocess.SubprocessError):
            attempt = dict(state="incomplete", calls=[])
        attempts.append(attempt)
        if attempt["state"] != "rejected":
            break
    stop = monotonic_ns()
    state = attempts[-1]["state"]
    units = None if state in ("incomplete", "unavailable") else int(state == "verified")
    return dict(task=name, session=session, start_ns=start, end_ns=stop, elapsed_ns=stop-start,
                attempts=attempts, state=state, units=units, retries=len(attempts)-1,
                mode="unattended script" if units else None)


def summarize(rows, start, end):
    if (tuple(r["task"] for r in rows) != PLAN or len({r["session"] for r in rows}) != len(PLAN)
            or end <= start or any(not start <= r["start_ns"] <= r["end_ns"] <= end for r in rows)):
        raise ValueError("incomplete or inconsistent plan")
    for row in rows:
        state, units = row["state"], row["units"]
        if state in ("incomplete", "unavailable"):
            valid_units = units is None
        else:
            valid_units = type(units) is int and units == int(state == "verified")
        if (state not in ("verified", "timeout", "failed", "bad_delivery", "rejected",
                          "unavailable", "incomplete")
                or not valid_units
                or row["elapsed_ns"] <= 0 or row["elapsed_ns"] != row["end_ns"] - row["start_ns"]
                or not row["attempts"] or row["attempts"][-1]["state"] != state):
            raise ValueError("inconsistent outcome")
    units = sum(r["units"] or 0 for r in rows)
    missing = [r["task"] for r in rows if r["units"] is None]
    return dict(clock="controller monotonic", start_ns=start, end_ns=end, elapsed_ns=end-start,
                occupied_ns=occupied([Span(r["start_ns"], r["end_ns"]) for r in rows]),
                verified_observed=units, unavailable=missing, tasks=rows,
                goodput=None if missing else Fraction(units*10**9, end-start))


def run():
    start = monotonic_ns()
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(run_task, PLAN))
    return summarize(rows, start, monotonic_ns())
