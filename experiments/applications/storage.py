"""Persistent retrieval controls and an external JSON Lines service boundary."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from time import monotonic_ns
from typing import Protocol

MODES = ("sqlite", "fts5", "chronological", "transitions", "external")
EVENTS = (("finish", "amber"), ("finish", "blue"), ("finish", None),
          ("finish", "green"), ("owner", "lee"), ("memo", "finish"))
CUTS = (2, 3, 6)


class MemoryService(Protocol):
    def exchange(self, request: bytes) -> bytes: ...


def valid_match(match, cut):
    if match is None:
        return True  # A miss is distinct from a retrieved deletion.
    return (type(match) is list and len(match) == 2 and type(match[0]) is int
            and 1 <= match[0] <= cut and EVENTS[match[0]-1] == ("finish", match[1]))


def query(service: MemoryService, session, cut):
    """One request and one correlated response. No endpoint discovery."""
    if type(cut) is not int or cut not in CUTS:
        raise ValueError("unknown cut")
    fields = dict(session=session, key="finish", through=cut)
    wire = json.dumps(fields).encode() + b"\n"
    start = monotonic_ns()
    reply = service.exchange(wire)
    duration = monotonic_ns() - start
    if type(reply) is not bytes or not reply.endswith(b"\n") or len(reply) > 4096 or len(reply.splitlines()) != 1:
        raise ValueError("invalid frame")

    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError("duplicate field")
        return dict(pairs)

    result = json.loads(reply, object_pairs_hook=unique)
    if (not isinstance(result, dict) or type(result.get("through")) is not int
            or result != dict(fields, value=result.get("value"), complete=True)
            or result["complete"] is not True or "value" not in result
            or not valid_match(result["value"], cut)):
        raise ValueError("invalid service reply")
    return result["value"], duration, len(reply)


def seed(mode, session):
    if mode not in MODES:
        raise ValueError("unsupported storage")
    if mode == "transitions":
        versions = {}
        for i, (key, value) in enumerate(EVENTS, 1):
            versions.setdefault(key, []).append([i, value])
        Path("versions.json").write_text(json.dumps([session, versions]), encoding="utf-8")
        return
    with closing(sqlite3.connect("events.db")) as db, db:
        db.execute("CREATE TABLE owner(id TEXT)")
        db.execute("INSERT INTO owner VALUES (?)", (session,))
        db.execute("CREATE TABLE log(k TEXT, v TEXT)")
        db.executemany("INSERT INTO log VALUES (?, ?)", EVENTS)
        if mode == "fts5":
            db.execute("CREATE VIRTUAL TABLE search USING fts5(k,v)")
            db.execute("INSERT INTO search(rowid,k,v) SELECT rowid,k,v FROM log")


def retrieve(mode, session, cut):
    if mode not in MODES:
        raise ValueError("unsupported storage")
    if mode == "transitions":
        owner, versions = json.loads(Path("versions.json").read_bytes())
        if owner != session:
            raise ValueError("foreign session")
        return next(([i, v] for i, v in reversed(versions["finish"]) if i <= cut), None)
    with closing(sqlite3.connect("file:events.db?mode=ro", uri=True)) as db:
        if db.execute("SELECT id FROM owner").fetchone() != (session,):
            raise ValueError("foreign session")
        if mode == "fts5":
            rows = db.execute("SELECT rowid,k,v FROM search WHERE search MATCH 'finish' AND rowid<=? "
                              "ORDER BY rowid DESC", (cut,))
        elif mode == "chronological":
            rows = db.execute("SELECT rowid,k,v FROM log WHERE rowid<=? ORDER BY rowid DESC LIMIT 2", (cut,))
        else:
            rows = db.execute("SELECT rowid,k,v FROM log WHERE k='finish' AND rowid<=? ORDER BY rowid DESC", (cut,))
        return next(([i, value] for i, key, value in rows if key == "finish"), None)


class SQLiteService:
    """Offline JSONL reference service, executed in the reader process."""
    def exchange(self, request):
        data = json.loads(request)
        value = retrieve("sqlite", data["session"], data["through"])
        return json.dumps(dict(data, complete=True, value=value)).encode() + b"\n"


def evaluate(mode, session, service=None):
    values, elapsed, sizes = [], [], []
    for cut in CUTS:
        if mode == "external":
            value, ns, size = query(service if service is not None else SQLiteService(), session, cut)
        else:
            start = monotonic_ns()
            value = retrieve(mode, session, cut)
            ns, size = monotonic_ns() - start, None
        values.append(value)
        elapsed.append(ns)
        sizes.append(size)
    return dict(session=session, answers=values, retrieval_ns=elapsed, response_bytes=sizes)
