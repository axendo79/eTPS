"""V and G. Project immutable serial observations into a component report."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F

from etps_v02.scorer import digest, score
from .calibration import Opportunity, diagnostics, ratio
from .workflows import BUDGET_MS, DEFER, SLOTS, TASKS, manifest, verify_action


@dataclass(frozen=True)
class Span:
    start: int  # milliseconds relative to task start
    end: int


@dataclass(frozen=True)
class Call:
    node: str
    choice: str
    generation: Span
    output_tokens: int | None
    context_tokens: int | None  # inclusive of injected retrieval


@dataclass(frozen=True)
class Revision:
    draft: tuple
    review: Span       # human inspection without additional user text
    rerun: Span        # automated action re-execution, outside generation


@dataclass(frozen=True)
class Trial:
    workflow: str
    slot: int
    start_ms: int  # serial schedule clock
    elapsed_ms: int | None
    boundary: Span
    calls: tuple[Call, ...]
    forecast: tuple | None
    artifact: tuple | None
    repair_text: str | None
    intervention: Span | None
    retrievals: tuple[Span, ...] | None
    retrieved_tokens: int | None
    # Context footprint immediately before and after compaction, if applicable.
    compacted: tuple[int, int] | None
    revision: Revision | None = None


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def natural(value):
    return type(value) is int and value >= 0


def duration(span):
    return span.end - span.start


def occupied(spans):
    """Union of half-open activity spans. Never use their sum as task latency."""
    end = total = 0
    for span in sorted(spans, key=lambda s: s.start):
        total += max(0, span.end - max(end, span.start))
        end = max(end, span.end)
    return total


def validate_trial(t, task):
    check(natural(t.start_ms), "bad_start")
    check(t.elapsed_ms is None or natural(t.elapsed_ms) and t.elapsed_ms > 0, "bad_duration")
    check(type(t.calls) is tuple and all(isinstance(c, Call) for c in t.calls), "bad_calls")
    check(t.retrievals is None or type(t.retrievals) is tuple, "bad_retrievals")
    check(t.repair_text is None or type(t.repair_text) is str, "invalid_repair")
    check(len(t.calls) in (2, 3), "incomplete_or_extra_calls")
    initial, post = t.calls[:2]
    retry = post.choice != task.fact
    expected = ("pre", "post", "retry") if retry else ("pre", "post")
    check(tuple(c.node for c in t.calls) == expected, "wrong_branch")
    check((t.repair_text is not None) == retry, "wrong_repair_branch")
    check(retry or t.intervention is None, "unlinked_intervention")
    check(all(type(c.choice) is str and c.choice in (*task.options, DEFER) for c in t.calls),
          "invalid_choice")
    for c in t.calls:
        check(c.output_tokens is None or natural(c.output_tokens), "bad_usage")
        check(c.context_tokens is None or natural(c.context_tokens), "bad_context")
    spans = [c.generation for c in t.calls] + [t.boundary, *(t.retrievals or ())]
    if t.intervention is not None:
        spans.append(t.intervention)
    if t.revision is not None:
        check(isinstance(t.revision, Revision) and type(t.revision.draft) is tuple, "bad_revision")
        spans.extend((t.revision.review, t.revision.rerun))
    for s in spans:
        check(isinstance(s, Span) and natural(s.start) and natural(s.end) and s.start < s.end
              and (t.elapsed_ms is None or s.end <= t.elapsed_ms), "invalid_interval")
    check(initial.generation.end <= t.boundary.start and t.boundary.end <= post.generation.start,
          "boundary_order")
    if t.revision is not None:
        check(t.calls[-1].generation.end <= t.revision.review.start
              and t.revision.review.end <= t.revision.rerun.start, "revision_order")
    if retry:
        check(t.calls[2].generation.start >= post.generation.end, "retry_order")
        if t.intervention is not None:
            check(post.generation.end <= t.intervention.start
                  and t.intervention.end <= t.calls[2].generation.start, "intervention_order")
    if t.retrievals is not None:
        check(all(t.boundary.end <= s.start and s.end <= post.generation.start
                  for s in t.retrievals), "retrieval_order")
    if t.retrieved_tokens is not None:
        check(natural(t.retrieved_tokens) and (t.retrievals != () or t.retrieved_tokens == 0)
              and (post.context_tokens is None or t.retrieved_tokens <= post.context_tokens),
              "bad_retrieval_usage")
    if t.compacted is not None:
        check(task.boundary == "compaction" and type(t.compacted) is tuple and len(t.compacted) == 2
              and all(natural(n) for n in t.compacted), "bad_compaction")


def observe(t):
    """Build one scorer trace from the trusted schedule and observed responses."""
    task = TASKS[t.workflow]
    validate_trial(t, task)
    spec = manifest(t.workflow, t.slot)
    calls = {c.node: c for c in t.calls}
    events = []
    for node in ("start", "pre", "boundary", "resume", "post", "repair", "retry"):
        if node in ("repair", "retry") and "retry" not in calls:
            continue
        definition = spec["nodes"][node]
        event = {"node": node, "kind": definition["kind"]}
        if node in calls:
            c = calls[node]
            event.update(status="ok", answer={"rule": c.choice})
            if c.output_tokens is not None:
                event["generation"] = {"tokens": c.output_tokens, "seconds": duration(c.generation) / 1000}
        elif definition["kind"] == "user":
            event["text"] = t.repair_text if node == "repair" else definition["text"]
        events.append(event)
    result = score(spec, {"manifest_sha256": digest(spec), "events": events,
                          "wall_seconds": None if t.elapsed_ms is None else t.elapsed_ms / 1000})
    check(result["measurement_valid"], result["reason"])
    choices = task.choices(t.slot)
    answer = calls["post"].choice
    question = Opportunity(choices.index(task.fact), None if answer == DEFER else choices.index(answer),
                           len(choices), F(1, len(choices)), t.forecast)
    action = verify_action(t.workflow, t.slot, t.artifact)
    final = t.calls[-1].choice == task.fact
    timely = None if t.elapsed_ms is None else t.elapsed_ms <= BUDGET_MS
    verified = (None if action is None or timely is None else
                result["accepted"] and final and action and timely)
    retry = calls.get("retry")
    draft = verify_action(t.workflow, t.slot, t.revision.draft) if t.revision else action
    review_ms = duration(t.revision.review) if t.revision else 0
    rerun_ms = duration(t.revision.rerun) if t.revision else 0
    resupply_ms = duration(t.intervention) if t.intervention else (None if retry else 0)
    compact = t.compacted or (None, None)
    post_hit = result["first_attempt"]["rule"]
    return {
        "slot": t.slot, "spec": result["manifest_sha256"], "calls": result["attempts"],
        "start_ms": t.start_ms, "deferred": answer == DEFER,
        "pre": calls["pre"].choice == task.fact, "post": post_hit, "final": final,
        "accepted": result["accepted"], "action": action, "timely": timely, "verified": verified,
        "R": result["R"], "I": result["I"], "RR": result["RR"], "TPS": result["TPS"],
        "interventions": int(retry is not None) + int(t.revision is not None),
        "resupplies": int(retry is not None), "resupply_ms": resupply_ms,
        "revisions": int(t.revision is not None), "draft_action": draft,
        "review_ms": review_ms, "rerun_ms": rerun_ms,
        "repair_bytes": len(t.repair_text.encode()) if retry else 0,
        "human_ms": None if resupply_ms is None else resupply_ms + review_ms,
        "generation_ms": sum(duration(c.generation) for c in t.calls),
        "output_tokens": complete_sum(c.output_tokens for c in t.calls),
        "context_tokens": complete_sum(c.context_tokens for c in t.calls),
        "rework_tokens": retry.output_tokens if retry else 0,
        "rework_ms": duration(retry.generation) if retry else 0,
        "recovery_ms": retry.generation.end - calls["post"].generation.end if retry else 0,
        "retrieval_ms": None if t.retrievals is None else occupied(t.retrievals),
        "retrieval_calls": None if t.retrievals is None else len(t.retrievals),
        "retrieved_tokens": t.retrieved_tokens, "boundary_ms": duration(t.boundary),
        "before_tokens": compact[0], "after_tokens": compact[1],
        "elapsed_ms": t.elapsed_ms,
    }, question


def complete_sum(values):
    values = list(values)
    return None if None in values else sum(values)


def evaluate(workflow, trials):
    """Measure a single arm. The evaluator owns the schedule, slot IDs and task."""
    task = TASKS[workflow]
    rows, questions, issues = [], [], {}
    attempts = {}
    for t in trials:
        check(t.workflow == workflow, "mixed_workflows")
        check(natural(t.slot) and t.slot in SLOTS and t.slot not in attempts, "unexpected_or_duplicate_slot")
        attempts[t.slot] = t
    previous_end = 0
    for slot in SLOTS:
        if slot not in attempts:
            issues[slot] = "unattempted"
            continue
        t = attempts[slot]
        try:
            row, question = observe(t)
            check(t.start_ms >= previous_end, "nonserial_schedule")
        except ValueError as exc:
            issues[slot] = str(exc)
            continue
        if t.elapsed_ms is not None:
            previous_end = t.start_ms + t.elapsed_ms
        rows.append(row)
        questions.append(question)

    def count(key):
        return sum(r[key] is True for r in rows)

    def total(key):
        return complete_sum(r[key] for r in rows) if not issues else None

    accepted, post = count("accepted"), count("post")
    transitions = Counter((r["pre"], r["post"]) for r in rows)
    totals = {k: total(k) for k in (
        "I", "R", "calls", "repair_bytes", "interventions", "human_ms", "generation_ms",
        "resupplies", "resupply_ms", "revisions", "review_ms", "rerun_ms",
        "output_tokens", "context_tokens", "rework_tokens", "rework_ms", "recovery_ms",
        "retrieval_ms", "retrieved_tokens", "retrieval_calls", "boundary_ms", "elapsed_ms",
        "before_tokens", "after_tokens")}
    ms = totals["elapsed_ms"]
    tokens = totals["output_tokens"]
    reasons = {r["slot"]: [k for k in ("elapsed_ms", "action") if r[k] is None]
               for r in rows if r["verified"] is None}
    complete = not issues and not reasons
    units = count("verified") if complete else None
    successful_times = [r["elapsed_ms"] for r in rows if r["accepted"]]
    choice = None
    choice_issue = "incomplete_schedule" if issues else None
    if not issues:
        try:
            choice = diagnostics(questions)
        except ValueError as exc:
            # A malformed forecast cannot remove a task or its cost from G.
            choice_issue = str(exc)
    return {
        "workflow": workflow, "boundary": task.boundary, "planned": len(SLOTS),
        "budget_ms": BUDGET_MS,
        "attempted": len(attempts), "valid": len(rows), "issues": issues, "slots": rows,
        "accepted": accepted, "failed": len(rows) - accepted,
        "acceptance": None if issues else F(accepted, len(SLOTS)),
        "first_hits": post, "final_hits": count("final"), "action_hits": count("action"),
        "draft_action_hits": count("draft_action"),
        "unobserved": len(SLOTS) - len(rows), "action_observed": sum(r["action"] is not None for r in rows),
        "first_accuracy": None if issues else F(post, len(SLOTS)),
        "final_accuracy": None if issues else F(count("final"), len(SLOTS)),
        "deadline_misses": sum(r["timely"] is False for r in rows),
        "transitions": {label: transitions[pair] for label, pair in (
            ("held", (True, True)), ("lost", (True, False)),
            ("gained", (False, True)), ("missed_both", (False, False)))},
        "continuity": ratio(transitions[True, True], count("pre")) if not issues else None,
        "recovered": sum(not r["post"] and r["final"] for r in rows),
        "recovery_rate": ratio(count("final") - post, len(rows) - post) if not issues else None,
        "totals": totals, "pooled_RR": ratio(totals["R"], totals["I"]),
        "TPS": None if tokens is None else ratio(tokens * 1000, totals["generation_ms"]),
        "ms_per_accepted": None if ms is None else ratio(ms, accepted),
        "bytes_per_accepted": None if issues else ratio(totals["I"], accepted),
        "mean_accepted_ms": None if issues or None in successful_times else ratio(sum(successful_times), accepted),
        "verified": units, "goodput": F(1000 * units, ms) if complete else None,
        "goodput_unavailable": {**issues, **reasons},
        "choice": choice, "choice_unavailable": choice_issue,
    }
