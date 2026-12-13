"""Fixed public plan. Only package-owned programs in disposable directories."""
import base64
from concurrent.futures import ThreadPoolExecutor, as_completed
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
from experiments.instrumentation.evidence import digest, encode, natural, parse, require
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


def cad_available():
    """Only the approved POSIX path can supply the optional renderer."""
    return os.name == "posix" and SCAD.is_file() and os.access(SCAD, os.X_OK)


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
        if not cad_available():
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


def _attempt(name, steps, session, folder, calls=None):
    if name == "software":
        (folder / "clamp.py").write_bytes(SOURCE)
    if name == "extract":
        (folder / "source.csv").write_text(CSV, encoding="utf-8")
    if name == "pool":
        (folder / "papers.json").write_text(json.dumps(PAPERS), encoding="utf-8")
    calls = [] if calls is None else calls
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
        call["output_b64"] = base64.b64encode(raw).decode("ascii")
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
    result.update(delivery_metrics(name, session, raw, call["elapsed_ns"]))
    proof = verify(name, raw, session)
    result.update(state="verified" if proof is not None else "rejected", proof=proof,
                  bytes=len(raw), sha256=call["sha256"])
    if proof is not None:
        result["artifact_base64"] = call["output_b64"]
    return result


def delivery_metrics(name, session, raw, elapsed):
    result = {}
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
                and all(type(n) is int and n >= 0 for n in times) and sum(times) <= elapsed):
            result["retrieval_ns"] = times
    return result


def run_task(name):
    schedule = _schedule(name)
    session = uuid4().hex
    start = monotonic_ns()
    attempts = []
    for steps in schedule:
        calls = []
        try:
            with TemporaryDirectory() as root:
                attempt = _attempt(name, steps, session, Path(root), calls)
            if attempt["state"] == "verified":
                calls[-1].pop("output_b64")
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            attempt = dict(state="incomplete", calls=calls, reason=type(error).__name__)
            if name in DESIGNS:
                attempt["target_mm"] = dict(vars(DESIGNS[name]))
        attempts.append(attempt)
        if attempt["state"] != "rejected":
            break
    stop = monotonic_ns()
    state = attempts[-1]["state"]
    units = None if state in ("incomplete", "unavailable") else int(state == "verified")
    return dict(task=name, session=session, start_ns=start, end_ns=stop, elapsed_ns=stop-start,
                attempts=attempts, state=state, units=units, retries=len(attempts)-1,
                mode="unattended script" if units else None)


def check_row(row, *, outputs=False):
    """Check plan, timestamps and terminal evidence. Old reports retain hashes only."""
    name, state = row["task"], row["state"]
    session = digest(row["session"], 32)
    start, end = row["start_ns"], row["end_ns"]
    require(natural(start) and natural(end) and start < end and natural(row["elapsed_ns"])
            and end-start == row["elapsed_ns"], "invalid task time")
    attempts, schedule = row["attempts"], _schedule(name)
    require(0 < len(attempts) <= len(schedule) and natural(row["retries"])
            and row["retries"] == len(attempts)-1 and attempts[-1]["state"] == state,
            "wrong attempts")
    units = None if state in ("incomplete", "unavailable") else int(state == "verified")
    require(encode(row["units"]) == encode(units) and
            row["mode"] == ("unattended script" if units else None), "invalid task credit")
    cursor = start
    for index, attempt in enumerate(attempts):
        outcome = attempt["state"]
        require("artifact_base64" not in attempt or outcome == "verified", "unverified artifact")
        steps, calls = schedule[index], attempt["calls"]
        require((outcome == "rejected" and index+1 < len(schedule)) == (index+1 < len(attempts))
                and len(calls) <= len(steps), "invalid retry")
        if name in DESIGNS:
            require(encode(attempt["target_mm"]) == encode(vars(DESIGNS[name])), "wrong target")
        for j, call in enumerate(calls):
            action, design = steps[j]
            require(call["action"] == action, "wrong action")
            status = call["state"]
            if status == "unavailable" and "start_ns" not in call:
                require(call == {"action": "render", "state": "unavailable"}
                        and outcome in ("unavailable", "incomplete"), "invalid capability")
                continue
            first, last = call["start_ns"], call["end_ns"]
            require(natural(first) and natural(last) and cursor <= first < last <= end
                    and natural(call["elapsed_ns"]) and call["elapsed_ns"] == last-first, "call clock")
            cursor = last
            code = call["code"]
            require(type(code) is int and (status == "timeout" or
                    status == ("exited" if code == 0 else "unavailable" if code == 78 else "failed")),
                    "exit conflict")
            for field in ("cpu_ns", "peak_rss_bytes", "render_ms"):
                require(call.get(field) is None or natural(call[field]), "invalid counter")
            if design:
                require(encode(call["parameters_mm"]) == encode(vars(design)), "wrong design")
            if j+1 < len(calls):
                require(status == "exited", "continued failed step")
            if outputs and "sha256" in call:
                payload = (attempt["artifact_base64"] if outcome == "verified" and j+1 == len(steps)
                           else call["output_b64"])
                raw = base64.b64decode(payload, validate=True)
                require(status == "exited" and len(raw) <= 65536 and sha256(raw).hexdigest() == call["sha256"],
                        "output digest")
                if j+1 < len(calls):
                    require(clamp_patch(raw) if action == "patch" else parse(raw) == {"seeded": session},
                            "invalid intermediate result")
            elif j+1 < len(calls):
                digest(call["sha256"])
        if outcome == "incomplete":
            continue
        require(bool(calls), "missing call")
        last_call = calls[-1]
        if outcome in ("verified", "rejected"):
            require(len(calls) == len(steps) and last_call["state"] == "exited"
                    and digest(attempt["sha256"]) == last_call["sha256"]
                    and natural(attempt["bytes"]) and attempt["bytes"] <= 65536
                    and (attempt["proof"] is not None) == (outcome == "verified"), "unbound verdict")
            if outputs:
                proof = verify(name, raw, session)
                require(len(raw) == attempt["bytes"] and encode(proof) == encode(attempt["proof"]),
                        "artifact predicate")
                metrics = delivery_metrics(name, session, raw, last_call["elapsed_ns"])
                require(all(encode(attempt[k]) == encode(v) for k, v in metrics.items()), "lookup evidence")
                if name == "software":
                    require(calls[0]["sha256"] == last_call["sha256"], "changed patch")
        else:
            if last_call["state"] == "exited":
                if outcome == "bad_delivery":
                    require("sha256" not in last_call, "unexpected delivery")
                else:
                    require(outcome == "failed" and (len(calls) < len(steps) or name in DESIGNS),
                            "inconsistent exit")
            else:
                require(outcome in ("failed", "timeout", "unavailable")
                        and last_call["state"] == outcome, "invalid failure")


def check_window(rows, start, end=None, *, outputs=False):
    require(natural(start) and len({r["session"] for r in rows}) == len(rows), "invalid window")
    if end is not None:
        require(natural(end) and end > start and tuple(r["task"] for r in rows) == PLAN,
                "incomplete or inconsistent plan")
    for row in rows:
        check_row(row, outputs=outputs)
        require(start <= row["start_ns"] and (end is None or row["end_ns"] <= end), "outside window")
        require(sum(r["start_ns"] <= row["start_ns"] < r["end_ns"] for r in rows) <= 4,
                "worker capacity exceeded")


def summarize(rows, start, end, *, outputs=False):
    require(natural(end), "missing end")
    check_window(rows, start, end, outputs=outputs)
    units = sum(r["units"] or 0 for r in rows)
    missing = [r["task"] for r in rows if r["units"] is None]
    return dict(clock="controller monotonic", start_ns=start, end_ns=end, elapsed_ns=end-start,
                occupied_ns=occupied([Span(r["start_ns"], r["end_ns"]) for r in rows]),
                verified_observed=units, unavailable=missing, tasks=rows,
                goodput=None if missing else Fraction(units*10**9, end-start))


def run(record=None):
    start = monotonic_ns()
    if record:
        record({"start_ns": start})
    results = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for future in as_completed([pool.submit(run_task, name) for name in PLAN]):
            row = future.result()
            if record:
                record({"row": row})
            results[row["task"]] = row
    stop = monotonic_ns()
    data = summarize([results[name] for name in PLAN], start, stop)
    if record:
        record({"end_ns": stop})
    return data
