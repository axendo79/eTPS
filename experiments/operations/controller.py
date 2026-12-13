"""Controller for planned task slots. No provider code or artifact code executes here."""
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from threading import Lock
from typing import Callable

from experiments.frameworks.measurement import Span, occupied
from experiments.instrumentation.evidence import derived, identifier, missing, natural, observed, require
from experiments.instrumentation.journal import measure
from .resources import resources


@dataclass(frozen=True)
class Window:
    clock: str
    start_ns: int
    end_ns: int


@dataclass(frozen=True)
class Slot:
    task: str
    agent: str
    clock: str
    sessions: tuple[str, ...]
    deadline_ns: int
    check: Callable[[bytes], bool]
    reviewer: str | None = None
    # Ordered (truth, options, null per thousand) for finite choice opportunities.
    choices: tuple[tuple[int, int, int], ...] = ()


@dataclass(frozen=True)
class Review:
    reviewer: str
    task: str
    clock: str
    start_ns: int
    end_ns: int
    sha256: str
    passed: bool
    human: bool


@dataclass(frozen=True)
class Submission:
    task: str
    agent: str
    clock: str
    sessions: tuple[str, ...]
    events: tuple[dict, ...]
    artifact: bytes | None = None
    review: Review | None = None
    # Separately collected intervention witness. None is unobserved.
    human_seen: bool | None = None
    # Controller observation that the reviewed bytes were available before review.
    ready_ns: int | None = None


def _evaluate(slot, window, run):
    events = run.events
    require(events and events[0]["task"] == slot.task and run.sessions == slot.sessions
            and run.agent == slot.agent and run.clock == slot.clock, "wrong_assignment")
    require(run.human_seen is None or type(run.human_seen) is bool, "invalid_witness")
    policy = {"task": slot.task, "opportunities": [
        {"truth": t, "options": n, "null_per_mille": q} for t, n, q in slot.choices]}
    base = measure(events, policy=policy)
    v = base["V"]
    start, stop = events[0]["at_ns"], events[-1]["at_ns"]
    require(window.start_ns <= start < stop <= window.end_ns, "outside_window")
    terminal = v["terminal"]["value"]
    require(terminal is not None, "unfinished")
    transitions = v["recorded_events"]["value"].get("session_transition", 0)
    require(transitions < len(slot.sessions) and
            (terminal == "failed" or transitions == len(slot.sessions) - 1), "session_coverage")
    review = run.review
    correct = None
    units = 0
    review_time = None
    if terminal == "completed":
        require(type(run.artifact) is bytes and v["accepted"]["value"] is not None,
                "missing_delivery_or_acceptance")
        digest = sha256(run.artifact).hexdigest()
        require(events[-1].get("delivered_sha256") == digest, "delivery_mismatch")
        correct = slot.check(run.artifact)
        require(type(correct) is bool, "invalid_predicate_result")
        if slot.reviewer is not None:
            require(isinstance(review, Review) and review.task == slot.task and review.clock == slot.clock
                    and review.reviewer == slot.reviewer and review.sha256 == digest
                    and type(review.human) is bool and type(review.passed) is bool
                    and natural(review.start_ns) and natural(review.end_ns)
                    and natural(run.ready_ns) and events[-2]["at_ns"] <= run.ready_ns
                    and run.ready_ns <= review.start_ns < review.end_ns <= stop, "unbound_review")
            review_time = review.end_ns - review.start_ns
        else:
            require(review is None, "unexpected_review")
        units = int(correct and v["accepted"]["value"] and stop - start <= slot.deadline_ns
                    and (review is None or review.passed))
    else:
        require(review is None, "unexpected_review")
    journal_help = v["human_assistance"]["value"]
    positive = journal_help is True or run.human_seen is True or (review is not None and review.human)
    mode = None
    if units:
        if positive:
            mode = "assisted"
        elif journal_help is False and run.human_seen is False:
            mode = "autonomous"
    tokens = v["output_tokens"]["value"]
    # The V interval union measures occupancy. TPS uses the matching per-call durations.
    durations = [e["at_ns"] - e.get("start_ns", e["at_ns"]) for e in events if e["type"] == "generation"]
    speed = (derived(F(tokens * 10**9, sum(durations)), "outputs / summed generation seconds")
             if tokens is not None and durations and min(durations) > 0 else missing("no_matched_generation"))
    return {
        "task": slot.task, "agent": slot.agent, "sessions": slot.sessions[:transitions + 1], "clock": slot.clock,
        "start_ns": observed(start, "journal"), "end_ns": observed(stop, "journal"),
        "deadline_ns": observed(slot.deadline_ns, "declared plan"),
        "artifact_sha256": observed(events[-1].get("delivered_sha256"), "journal delivery"),
        "reviewer": observed(review.reviewer if review else None, "review witness"),
        "V": v, "C": base["C"], "generation_tps": speed,
        "correct": derived(correct, "independent artifact predicate") if correct is not None
        else missing("failed_task"),
        "within_budget": derived(stop - start <= slot.deadline_ns, "slot deadline"),
        "review_ns": derived(review_time, "review interval") if review else missing("no_review"),
        "review_passed": observed(review.passed, "review witness") if review else missing("no_review"),
        "human_witness": observed(run.human_seen, "separate observer"),
        "assistance_conflict": derived(journal_help != run.human_seen, "journal versus observer")
        if journal_help is not None and run.human_seen is not None else missing("incomplete_witnesses"),
        "mode": derived(mode, "assistance, coverage and witness") if mode else
        missing("unverified_completion" if not units else "incomplete_assistance_evidence"),
        "units": derived(units, "accepted, correct, timely and review satisfied"),
    }


class Controller:
    """Thread-safe receipt of independently recorded task journals in any order."""
    def __init__(self, slots, windows):
        self._windows, self._slots, self._runs = {}, {}, {}
        self._lock = Lock()
        for w in windows:
            require(identifier(w.clock) not in self._windows and natural(w.start_ns)
                    and natural(w.end_ns) and w.start_ns < w.end_ns, "invalid_window")
            self._windows[w.clock] = w
        for s in slots:
            require(identifier(s.task) not in self._slots and s.clock in self._windows
                    and natural(s.deadline_ns) and s.deadline_ns > 0 and callable(s.check)
                    and type(s.sessions) is tuple and s.sessions
                    and len(set(s.sessions)) == len(s.sessions), "invalid_slot")
            for key in (s.agent, *s.sessions):
                identifier(key)
            if s.reviewer is not None:
                require(identifier(s.reviewer) != s.agent, "self_review")
            self._slots[s.task] = s
        require(self._slots and {s.clock for s in self._slots.values()} == self._windows.keys(),
                "empty_plan_or_unused_clock")

    def submit(self, run):
        with self._lock:
            require(run.task in self._slots and run.task not in self._runs, "unexpected_or_duplicate_slot")
            self._runs[run.task] = deepcopy(run)

    def report(self, meters=None):
        with self._lock:
            runs = deepcopy(self._runs)
        meters = meters or {}
        require(meters.keys() <= self._windows.keys(), "unknown_meter_clock")
        groups = {}
        for name, window in self._windows.items():
            slots = [s for s in self._slots.values() if s.clock == name]
            issues, rows, requests = {}, [], set()
            for slot in slots:
                run = runs.get(slot.task)
                if run is None:
                    issues[slot.task] = "unattempted"
                    continue
                try:
                    row = _evaluate(slot, window, run)
                    ids = {e["request_id"] for e in run.events if "request_id" in e}
                    require(not ids & requests, "duplicate_generation")
                    requests.update(ids)
                    rows.append(row)
                except (ValueError, KeyError, TypeError, IndexError, RecursionError, OverflowError):
                    issues[slot.task] = "invalid_or_unfinished_evidence"
            elapsed = window.end_ns - window.start_ns
            spans = [Span(r["start_ns"]["value"], r["end_ns"]["value"]) for r in rows]
            units = sum(r["units"]["value"] for r in rows)
            groups[name] = {
                "planned": len(slots), "submitted": sum(s.task in runs for s in slots),
                "issues": issues, "tasks": rows,
                "window_start_ns": observed(window.start_ns, "declared window"),
                "window_end_ns": observed(window.end_ns, "declared window"),
                "window_ns": derived(elapsed, "declared end minus start"),
                "occupied_ns": derived(occupied(spans), "union of valid task intervals"),
                "verified": derived(units, "verified slots") if not issues else missing("incomplete_plan"),
                "goodput": derived(F(units * 10**9, elapsed), "verified units / full window seconds")
                if not issues else missing("incomplete_plan"),
                "resources": resources(name, window.start_ns, window.end_ns, meters.get(name)),
            }
        return groups
