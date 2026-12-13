"""Recover reports offline from complete, chained task records in a bounded journal."""
from hashlib import sha256
import json
import os
from pathlib import Path

from experiments.instrumentation.evidence import encode, natural, parse, read, require
from .harness import PLAN, check_window, run, summarize
from .provenance import compare
from .report import assemble, context, html

FORMAT = "etps-applications/1"
JOURNAL = "tasks.jsonl"


def frame(previous, record):
    body = json.dumps(record, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()
    chain = sha256(previous + body).digest()
    return chain, chain.hex().encode() + b" " + body + b"\n"


def record_run(stream):
    previous = b""

    def append(record):
        nonlocal previous
        previous, line = frame(previous, record)
        stream.write(line)
        stream.flush()
        os.fsync(stream.fileno())

    append(dict(format=FORMAT, plan=list(PLAN), context=json.loads(encode(context()))))
    run(record=append)


def replay(raw, *, notify=None):
    """Recover through the last complete LF. Never accept a malformed committed frame."""
    lines = raw.split(b"\n")
    tail = lines.pop()
    require(2 <= len(lines) <= len(PLAN)+3, "invalid journal length")
    previous, records = b"", []
    for line in lines:
        record = parse(line[65:])
        previous, expected = frame(previous, record)
        require(expected[:-1] == line, "damaged journal")
        records.append(record)
    header, start_record, *entries = records
    require(header["format"] == FORMAT and header["plan"] == list(PLAN)
            and set(start_record) == {"start_ns"} and natural(start_record["start_ns"]), "wrong plan")
    comparison = compare(header["context"]["runtime"])
    if notify is not None:
        notify(comparison)
    start = start_record["start_ns"]
    ended = bool(entries and set(entries[-1]) == {"end_ns"})
    if ended:
        require(not tail, "unexpected data after completion")
        stop = entries.pop()["end_ns"]
    slots = {}
    for entry in entries:
        row = entry["row"]
        require(set(entry) == {"row"} and row["task"] in PLAN and row["task"] not in slots, "wrong slot")
        slots[row["task"]] = row
    rows = [slots[name] for name in PLAN if name in slots]
    if ended:
        measured = summarize(rows, start, stop, outputs=True)
    else:
        check_window(rows, start, outputs=True)
        measured = dict(clock="controller monotonic", interrupted=True, planned=len(PLAN),
                        start_ns=start, end_ns=None, elapsed_ns=None, occupied_ns=None, goodput=None,
                        tasks=rows, verified_observed=sum(r["units"] or 0 for r in rows),
                        unavailable=[t for t in PLAN if t not in slots or slots[t]["units"] is None])
    artifacts = {}
    data = assemble(header["context"], measured, artifacts)
    return data, artifacts, previous.hex()


def outputs(raw, *, notify=None):
    data, artifacts, chain = replay(raw, notify=notify)
    for name in PLAN:
        if name in artifacts:
            yield name + (".stl" if name.startswith("cad") else ".txt"), artifacts[name]
    yield "report.json", (encode(data) + "\n").encode()
    yield "index.html", html(data).encode()
    label = "partial" if data["applications"].get("interrupted") else "closed"
    yield "receipt.txt", (label + " " + chain + "\n").encode()


def journal(folder):
    require(not folder.is_symlink() and folder.is_dir(), "expected a report directory")
    return read(folder / JOURNAL)


def check(folder, *, notify=None):
    raw = journal(folder)
    require(raw.endswith(b"\n"), "torn journal")
    names = {JOURNAL}
    for name, expected in outputs(raw, notify=notify):
        require(read(folder / name) == expected, "report or artifact mismatch")
        names.add(name)
    require({p.name for p in folder.iterdir()} == names, "unexpected report files")
    return expected.decode().strip()


def create(folder: Path, source: Path | None = None, *, notify=None):
    """Reserve a fresh output directory. Preserve any interrupted run for recovery."""
    if source is not None:
        raw = journal(source)
        replay(raw, notify=notify)
        require(not folder.resolve().is_relative_to(source.resolve()), "destination inside source")
    folder.mkdir(exist_ok=False)
    with (folder / JOURNAL).open("xb") as stream:
        if source is None:
            record_run(stream)
        else:
            stream.write(raw[:raw.rfind(b"\n")+1])
    for name, content in outputs(journal(folder)):
        with (folder / name).open("xb") as stream:
            stream.write(content)
