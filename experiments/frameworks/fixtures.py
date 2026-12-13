"""Synthetic observations. Policy names never enter the measurement functions."""
from fractions import Fraction as F

from .measurement import Call, Revision, Span, Trial
from .workflows import DEFER, SLOTS, TASKS, correction


# Stipulated deliveries, separate from the rule-based verifier in workflows.py.
DELIVERIES = {
    "software": ((8, 1, 3), (9, 1, 3), (10, 1, 3), (11, 1, 3)),
    "research": ((6, 30, "S1", "S3"), (7, 30, "S1", "S3"),
                 (8, 30, "S1", "S3"), (9, 30, "S1", "S3")),
    "preferences": tuple((("locale", language), ("zone", "UTC"))
                         for language in ("fr", "de", "es", "it")),
    "handoff": ((11, 12, 13), (10, 12, 13), (10, 11, 13), (10, 11, 12)),
}
POLICIES = ("direct", "redundant", "retrieval", "blind", "confident", "defer",
            "selective", "stale", "fast-fault", "late", "mixed", "revised")


def resume_rule(task, policy):
    """Tiny state simulation. Keep the newest two entries or start a new session."""
    entries = [("rule", task.fact), ("draft", "v1"), ("checkpoint", "saved")]
    snapshot = dict(entries)
    active = dict(entries[-2:]) if task.boundary == "compaction" else {}
    if policy in ("direct", "redundant", "late", "fast-fault", "revised"):
        active["rule"] = snapshot["rule"]  # Explicit carry-forward.
    if policy in ("retrieval", "redundant"):
        active.update(snapshot)
    return active.get("rule", DEFER)


def simulate(workflow, policy):
    if policy not in POLICIES:
        raise ValueError("unknown synthetic policy")
    task = TASKS[workflow]
    start = 0
    for slot in SLOTS:
        choices = task.choices(slot)
        answer = resume_rule(task, policy)
        if policy in ("blind", "confident"):
            answer = choices[0]
        if policy == "selective" and slot < 2:
            answer = task.fact
        if policy == "stale":
            answer = task.options[1]
        uncertain = policy == "blind" or answer == DEFER
        forecast = tuple(F(1, 4) if uncertain else int(c == answer) for c in choices)

        pre_answer = task.fact
        if policy == "mixed":
            # Each of the four pre/post transitions occurs once. One retry fails.
            pre_answer = task.fact if slot >= 2 else task.options[1]
            answer = task.fact if slot in (0, 3) else task.options[1]
            confidence = (F(3, 4), F(1, 2), F(3, 4), F(1))[slot]
            forecast = tuple(confidence if c == answer else (1 - confidence) / 3 for c in choices)

        # Generation, handoff and a final action use disjoint serial intervals.
        # Retrieval requests overlap one another. The prompt includes both results.
        fast = policy == "fast-fault"
        decode = 200 if fast else 1000
        pre = Call("pre", pre_answer, Span(0, decode), 40, 2048)
        compact = task.boundary == "compaction"
        boundary = Span(decode, decode + (500 if compact else 1000))
        cursor = boundary.end
        lookups = ()
        if policy in ("redundant", "retrieval"):
            delay = 2400 if policy == "redundant" else 400
            lookups = (Span(cursor, cursor + delay), Span(cursor + 100, cursor + delay))
            cursor += delay
        injected = 128 * len(lookups)
        post = Call("post", answer, Span(cursor, cursor + decode), 40, (512 if compact else 128) + injected)
        calls = [pre, post]
        cursor = post.generation.end
        repair = human = None
        if answer != task.fact:
            repair = correction(task)
            human = Span(cursor, cursor + 1500 + 100 * slot)
            cursor = human.end
            retry = answer if policy == "stale" or (policy == "mixed" and slot == 1) else task.fact
            calls.append(Call("retry", retry, Span(cursor, cursor + decode), 40, post.context_tokens + 64))
            cursor += decode
        artifact = DELIVERIES[workflow][slot]
        if fast or policy == "stale":
            artifact = DELIVERIES[workflow][(slot + 1) % len(SLOTS)]
        revision = None
        if policy == "revised":
            revision = Revision(DELIVERIES[workflow][(slot + 1) % len(SLOTS)],
                                Span(cursor, cursor + 1000), Span(cursor + 1000, cursor + 1750))
            cursor = revision.rerun.end
        elapsed = cursor + (11000 if policy == "late" else 500)
        yield Trial(workflow, slot, start, elapsed, boundary, tuple(calls), forecast, artifact,
                    repair, human, lookups, injected, (2048, 512) if compact else None, revision)
        start += elapsed
