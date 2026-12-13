"""Disposable synthetic observations. The virtual clock is independent of host execution."""
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO

from experiments.instrumentation.evidence import derived, lines, observed
from experiments.instrumentation.journal import CHANNELS, Recorder
from .artifacts import block_obj, clamp_patch, continuation, research, valid_block
from .controller import Controller, Review, Slot, Submission, Window
from .memory import MODES, Memory, exercise, probe
from .resources import ProcessMeter, resources

MS = 10**6


class Script:
    """Drive the existing recorder with explicit fixture times in milliseconds."""
    def __init__(self, slot, start=0):
        self.slot, self.start, self.now = slot, start, start
        self.stream = StringIO()
        self.recorder = Recorder(slot.task, self.stream, clock=lambda: self.now * MS)

    def emit(self, at, kind, begin=None, **fields):
        self.now = self.start + at
        if begin is not None:
            fields["start_ns"] = (self.start + begin) * MS
        return self.recorder.emit(kind, **fields)

    def generate(self, begin, end, inputs, outputs):
        self.emit(end, "generation", begin, request_id=f"{self.slot.task}-{self.recorder.seq}",
                  input_tokens=inputs, output_tokens=outputs)

    def finish(self, at, artifact=None, *, review=None, human=False, coverage=None, ready_ns=None):
        fields = {"coverage": list(CHANNELS) if coverage is None else coverage}
        if artifact is None:
            self.emit(at, "failed", **fields)
        else:
            self.emit(at, "completed", accepted=True, delivered_sha256=sha256(artifact).hexdigest(), **fields)
        s = self.slot
        return Submission(s.task, s.agent, s.clock, s.sessions, tuple(lines(self.stream.getvalue().encode())),
                          artifact, review, human, ready_ns)


def development():
    slots = (
        Slot("patch", "builder", "project", ("build",), 5000*MS, clamp_patch, "audit"),
        Slot("sources", "analyst", "project", ("read",), 5000*MS, research),
        Slot("resume", "planner", "project", ("prior", "current"), 3000*MS, continuation),
        Slot("cad", "designer", "project", ("drawing",), 4000*MS, valid_block),
        Slot("interrupted", "builder", "project", ("followup",), 2000*MS, clamp_patch),
    )
    patch = Script(slots[0])
    patch.generate(0, 1000, 800, 40)
    work = patch.emit(1400, "work", 1000)
    failed = patch.emit(1600, "attempt_failed")
    patch.emit(1700, "retry", ref=failed)
    patch.generate(1800, 2800, 960, 50)
    patch.emit(3400, "rework", 2800, ref=work)
    source = b"def clamp(x):\n    return min(10, max(0, x))\n"
    # Independent reviewer requires the approved minimal patch, while the task checks behavior.
    review = Review("audit", "patch", "project", 3500*MS, 4700*MS, sha256(source).hexdigest(),
                    source.splitlines() == [b"def clamp(x):", b"    return min(10, max(0, x))"], False)
    analyst = Script(slots[1], 500)
    approval = analyst.emit(100, "approval_requested")
    analyst.emit(900, "approval_resolved", ref=approval, actor="human")
    analyst.emit(1500, "retrieval", 900, tokens=300)
    analyst.emit(1700, "retrieval", 1100, tokens=200)
    analyst.emit(2100, "correction", 1700, bytes=26)
    analyst.generate(2200, 4200, 1100, 80)
    synthesis = b'{"hits":9,"total":30,"citations":["primary","replication"]}'
    resume = Script(slots[2], 6500)
    resume.emit(300, "compaction", 100, before_tokens=4096, after_tokens=512)
    resume.emit(400, "session_transition")
    resume.generate(500, 1800, 768, 65)
    cad = Script(slots[3], 4000)
    cad.generate(100, 1100, 500, 40)
    cad.emit(3000, "work", 1100)
    fail = Script(slots[4], 8000)
    fail.generate(100, 1400, 900, 52)
    fail.emit(1900, "attempt_failed")
    return slots, [
        patch.finish(4800, source, review=review, ready_ns=3400*MS),
        analyst.finish(4700, synthesis, human=True),
        resume.finish(2500, b'{"revision":"v2","actions":["audit","publish"]}', human=None),
        cad.finish(3500, block_obj()), fail.finish(2000),
    ]


def inference():
    """One dispatch rule, two mocked providers, no real inference."""
    slots, runs, providers = [], [], {}
    for name, origin, service_ms, roundtrip in (
            ("local", 40_000, 1500, 1600), ("remote", 7, 800, 2300)):
        slot = Slot(name, name + "-client", "dispatch", ("request",), 3000*MS,
                    lambda raw: raw == b'{"sum":42}')
        slots.append(slot)
        trace = Script(slot)
        # Transport waits are outside generation. The task clock records client work only.
        trace.emit(roundtrip, "work", 0)
        runs.append(trace.finish(roundtrip + 200, b'{"sum":42}',
                                 coverage=[c for c in CHANNELS if c != "generation"]))
        start, stop = origin, origin + service_ms
        providers[name] = {
            "clock": name + "-provider", "start_ms": observed(start, "mock provider"),
            "end_ms": observed(stop, "mock provider"), "input_tokens": observed(100, "mock usage"),
            "output_tokens": observed(40, "mock usage"),
            "decode_tps": derived(F(40_000, stop - start), "tokens / provider decode seconds"),
        }
    return slots, runs, providers


def memory_trial(mode, *, excessive=False, service: Memory | None = None):
    """Timing and prompt counts are stipulated separately from the actual mock lookup."""
    if service is not None and mode != "external":
        raise ValueError("custom_service_requires_external_mode")
    recall = probe(mode) if service is None else exercise(service)
    slot = Slot("remember", "worker", "memory", ("write", "recall", "recheck"), 4000*MS,
                lambda raw: raw == b"blue")
    trace = Script(slot)
    delay = 1900 if excessive else 100
    indexed = mode not in ("full-context", "reset-only")
    write_ms = 50 if indexed else 0
    cursor = 4 * write_ms
    trace.emit(cursor, "session_transition")
    for step, tokens in enumerate((recall.first_tokens, recall.context_tokens - recall.first_tokens)):
        if indexed:
            trace.emit(cursor + delay, "retrieval", cursor, tokens=tokens)
            cursor += delay
        trace.generate(cursor, cursor + 500, 20 + tokens, 10)
        cursor += 500
        if step == 0:
            if recall.correction:
                trace.emit(cursor + 600, "correction", cursor, bytes=len(b"label blue v3"))
                cursor += 600 + write_ms
            trace.emit(cursor, "session_transition")
    run = trace.finish(cursor + 100, (recall.final or "?").encode(), human=recall.correction)
    controller = Controller([slot], [Window("memory", 0, 6000*MS)])
    controller.submit(run)
    result = controller.report()["memory"]
    result["memory"] = {
        "first_hit": derived(recall.initial == "blue", "first lookup against updated value"),
        "final_hit": derived(recall.final == "blue", "fresh session after correction opportunity"),
        "recalled_records": observed(recall.recalled, "mock responses, both sessions"),
        "source_bytes": observed(recall.write_bytes, "UTF-8 record payloads supplied"),
        "store_writes": derived(recall.writes if indexed else 0, "indexed service writes"),
        "store_write_ms": derived(write_ms * recall.writes, "stipulated per-write time"),
    }
    return result


def adversarial():
    """Same evidence boundaries for every policy. Include confidently wrong decisions."""
    slots, runs = [], []
    for i, name in enumerate(("fast-wrong", "blind", "certain", "hidden-help", "missing-usage")):
        slot = Slot(name, f"worker-{i}", "challenge", ("one",), 3000*MS,
                    lambda raw: raw == b"ok", choices=tuple((j, 4, 250) for j in range(4)))
        trace = Script(slot)
        fast = name == "fast-wrong"
        if name == "missing-usage":
            trace.emit(1000, "generation", 0, request_id=name)
        else:
            trace.generate(0, 100 if fast else 1000, 500, 40)
        for j in range(4):
            answer = 0 if name in ("blind", "certain") else j
            forecast = [250]*4 if name == "blind" else [int(n == answer)*1000 for n in range(4)]
            trace.emit(trace.now + 1, "choice", answer=answer, forecast=forecast)
        slots.append(slot)
        runs.append(trace.finish(200 if fast else 1500, b"wrong" if fast else b"ok",
                                 human=name == "hidden-help"))
    return slots, runs


def study(*, profile=False):
    meter = ProcessMeter()
    if profile:
        before = meter.sample()
    tasks, runs = development()
    routes, requests, providers = inference()
    attacks, challenges = adversarial()
    controller = Controller([*tasks, *routes, *attacks], [
        Window("project", 0, 10000*MS), Window("dispatch", 0, 4000*MS),
        Window("challenge", 0, 3000*MS)])
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(controller.submit, [*runs, *requests, *challenges]))
    data = {"evidence": "synthetic schedules and mock services",
            "domains": controller.report(), "providers": providers,
            "memory": {mode: memory_trial(mode) for mode in MODES}}
    data["memory"]["external-excess"] = memory_trial("external", excessive=True)
    if profile:
        after = meter.sample()
        data["host_simulation_only"] = resources(before.clock, before.at_ns, after.at_ns, (before, after))
    return data
