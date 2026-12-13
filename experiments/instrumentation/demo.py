"""Reproduce public repository checks and separate disposable synthetic captures."""
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .evidence import derived, lines, read, require
from .imports import collect
from .journal import CHANNELS, Recorder, measure

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "docs/instrumentation/pr41.json"
HEAD = "22ac139124d447c995f97a39ae3c7c114213872b"
REPORT_HASH = "26497432fdfe41f5780162048c8ea57962cf17cca1cb06c102c344a4350139f0"


def public_example():
    from experiments.frameworks.__main__ import report

    data = collect(github_export=PUBLIC)["github"]
    require(data["head_sha"]["value"] == HEAD, "wrong_revision")
    # The public Git blob uses LF. Windows checkouts can materialize CRLF.
    stream = StringIO()
    clock = Recorder("regenerate-tables", stream)
    delivered = read(ROOT / "docs/frameworks/RESULTS.md").replace(b"\r\n", b"\n")
    regenerated = ("\n\n".join(report()) + "\n").encode()
    data["report_hash_matches"] = derived(sha256(delivered).hexdigest() == REPORT_HASH,
                                          "PR 41 LF Git blob SHA-256")
    data["report_reproduces"] = derived(delivered == regenerated, "regenerated framework tables")
    clock.emit("completed", accepted=delivered == regenerated and sha256(delivered).hexdigest() == REPORT_HASH,
               delivered_sha256=sha256(regenerated).hexdigest())
    # This time belongs exclusively to the local check. No retrospective task or G.
    data["local_reproduction_elapsed_ns"] = measure(lines(stream.getvalue().encode()))["V"]["elapsed_ns"]
    return data


def write_lines(path, records):
    path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")


def synthetic_example(folder):
    journal = folder / "controller.jsonl"
    result = folder / "summary.json"
    policy = folder / "policy.json"
    result.write_bytes(b'{"hits":6,"total":30,"citations":["a","c"]}')
    spec = {"task": "review", "deadline_ms": 9000, "kind": "pooled_research",
            "sources": [{"id": "a", "hits": 2, "total": 10, "withdrawn": False},
                        {"id": "b", "hits": 8, "total": 10, "withdrawn": True},
                        {"id": "c", "hits": 4, "total": 20, "withdrawn": False}],
            "opportunities": [{"options": 2, "truth": 0, "null_per_mille": 500}]}
    policy.write_text(json.dumps(spec), encoding="utf-8")
    ms = 10**6
    clock = iter([0, 500, 1500, 1800, 2000, 2200, 3000, 3100, 3400, 3700, 4200, 5200, 6300, 6500, 8000])
    with journal.open("x", encoding="utf-8") as stream:
        trace = Recorder("review", stream, clock=lambda: next(clock) * ms)
        request = trace.emit("approval_requested")
        trace.emit("approval_resolved", ref=request, actor="human")
        trace.emit("retrieval", start_ns=1500 * ms, tokens=300, micro_usd=40)
        trace.emit("retrieval", start_ns=1600 * ms, tokens=100, micro_usd=15)
        trace.emit("generation", start_ns=2000 * ms, request_id="r", input_tokens=1400, output_tokens=40)
        work = trace.emit("work", start_ns=2200 * ms)
        failure = trace.emit("attempt_failed")
        trace.emit("correction", start_ns=3100 * ms, bytes=24)
        trace.emit("compaction", start_ns=3400 * ms, before_tokens=1440, after_tokens=512)
        trace.emit("session_transition")
        trace.emit("retry", ref=failure)
        trace.emit("rework", ref=work, start_ns=5200 * ms)
        trace.emit("choice", answer=0, forecast=[750, 250])
        trace.emit("completed", accepted=True, coverage=list(CHANNELS),
                   delivered_sha256=sha256(result.read_bytes()).hexdigest())

    session = folder / "disposable.jsonl"
    write_lines(session, [
        {"timestamp": "2026-01-01T00:00:00Z", "type": "session_meta", "payload": {"id": "demo"}},
        {"timestamp": "2026-01-01T00:00:01Z", "type": "event_msg",
         "payload": {"type": "task_started", "turn_id": "demo-turn"}},
        {"timestamp": "2026-01-01T00:00:02Z", "type": "event_msg",
         "payload": {"type": "user_message", "message": "SYNTHETIC-DO-NOT-ECHO"}},
        {"timestamp": "2026-01-01T00:00:03Z", "type": "compacted", "payload": {}},
        {"timestamp": "2026-01-01T00:00:04Z", "type": "event_msg",
         "payload": {"type": "task_complete", "turn_id": "demo-turn"}}])
    local = folder / "responses.jsonl"
    write_lines(local, [{"request_id": "r", "task": "review", "api": "ollama", "response": {
        "done": True, "prompt_eval_count": 1400, "eval_count": 40, "eval_duration": 150 * ms,
        "total_duration": 200 * ms}}])
    return collect(journal=journal, artifact=result, policy=policy, codex_export=session,
                   authorized_session=True, local_export=local)


def demo():
    with TemporaryDirectory() as folder:
        synthetic = synthetic_example(Path(folder))
    return {"public_repository": public_example(), "disposable_synthetic": synthetic}
