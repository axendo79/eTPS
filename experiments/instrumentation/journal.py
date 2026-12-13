"""Provider-independent monotonic event capture and task-local V/G/C projections."""
from collections import Counter
from fractions import Fraction as F
import json
import time

from experiments.frameworks.calibration import Opportunity, diagnostics
from experiments.frameworks.measurement import Span, occupied
from .evidence import derived, digest, identifier, missing, natural, observed, require
from .verification import verify

# A coverage declaration is an assertion by the observing controller, never inferred.
CHANNELS = {
    "approvals": ("approval_requested", "approval_resolved"),
    "human": ("intervention", "correction"),
    "work": ("attempt_failed", "retry", "work", "rework"),
    "context": ("compaction", "session_transition"),
    "retrieval": ("retrieval",),
    "generation": ("generation",),
}
FIELDS = {
    "started": (), "completed": ("accepted", "delivered_sha256", "coverage"),
    "failed": ("coverage",), "approval_requested": (), "approval_resolved": ("ref", "actor"),
    "intervention": ("start_ns",), "correction": ("start_ns", "bytes"),
    "attempt_failed": (), "retry": ("ref",), "work": ("start_ns",),
    "rework": ("start_ns", "ref"), "session_transition": (),
    "compaction": ("start_ns", "before_tokens", "after_tokens"),
    "retrieval": ("start_ns", "tokens", "micro_usd"),
    "generation": ("start_ns", "input_tokens", "output_tokens", "request_id"),
    "choice": ("answer", "forecast"),
}
REFERENCES = {"retry": ("attempt_failed",), "rework": ("work", "rework"),
              "approval_resolved": ("approval_requested",)}


def _choice_payload(row):
    require("answer" in row and (row["answer"] is None or natural(row["answer"])), "bad_choice")
    if row.get("forecast") is not None:
        require(type(row["forecast"]) is list and all(natural(x) for x in row["forecast"]),
                "bad_forecast")


def shape(row, *, check_choice=True):
    kind = row["type"]
    require(isinstance(kind, str) and kind in FIELDS, "unsupported_event")
    require(row.keys() <= {"seq", "type", "at_ns", "task", *FIELDS[kind]}, "unexpected_field")
    require(natural(row["seq"]) and natural(row["at_ns"]), "bad_sequence_or_time")
    identifier(row["task"])
    if kind in REFERENCES:
        require(natural(row["ref"]), "bad_reference")
    if kind == "approval_resolved":
        require(row["actor"] in ("human", "automatic", "unknown"), "invalid_actor")
    if kind == "generation" and "request_id" in row:
        identifier(row["request_id"])
    if kind == "completed":
        require("accepted" not in row or type(row["accepted"]) is bool, "invalid_acceptance")
        if "delivered_sha256" in row:
            digest(row["delivered_sha256"])
    if kind in ("completed", "failed"):
        channels = row.get("coverage", [])
        require(type(channels) is list and all(isinstance(c, str) and c in CHANNELS for c in channels)
                and len(channels) == len(set(channels)), "bad_coverage")
    if kind == "choice" and check_choice:
        _choice_payload(row)
    for field in ("start_ns", "bytes", "tokens", "before_tokens", "after_tokens",
                  "input_tokens", "output_tokens", "micro_usd"):
        require(field not in row or natural(row[field]), "invalid_counter")


class Recorder:
    """Write metadata to a caller-owned text stream. No background collection."""
    def __init__(self, task, stream, *, clock=time.monotonic_ns):
        self.task = identifier(task)
        self.stream, self.clock = stream, clock
        self.seq, self.closed = 0, False
        self.emit("started")

    def emit(self, kind, **fields):
        require(not self.closed and (kind == "started") == (self.seq == 0), "invalid_lifecycle")
        require(not fields.keys() & {"task", "type", "seq", "at_ns"}, "reserved_field")
        seq = self.seq
        event = dict(task=self.task, seq=seq, type=kind, at_ns=self.clock(), **fields)
        shape(event)
        self.stream.write(json.dumps(event, allow_nan=False) + "\n")
        self.stream.flush()
        self.seq += 1
        self.closed = kind in ("completed", "failed")
        return seq


def validate(events, *, check_choices=True):
    require(events and events[0]["type"] == "started", "no_task_start")
    first = events[0]
    previous = first["at_ns"]
    consumed, requests = set(), set()
    for i, row in enumerate(events):
        shape(row, check_choice=check_choices)
        kind = row["type"]
        require(row["seq"] == i and row["task"] == first["task"], "noncontiguous_or_mixed_task")
        require(row["at_ns"] >= previous, "clock_regressed")
        previous = row["at_ns"]
        require((i == 0) == (kind == "started"), "duplicate_start")
        require(kind not in ("completed", "failed") or i == len(events) - 1, "after_terminal")
        if "request_id" in row:
            require(row["request_id"] not in requests, "duplicate_request")
            requests.add(row["request_id"])
        if "start_ns" in row:
            require(first["at_ns"] <= row["start_ns"] <= previous, "invalid_span")
        if kind in REFERENCES:
            ref = row["ref"]
            require(ref < i and events[ref]["type"] in REFERENCES[kind] and ref not in consumed,
                    "orphan_or_reused_reference")
            if "start_ns" in row:
                require(events[ref]["at_ns"] <= row["start_ns"], "rework_before_original")
            consumed.add(ref)


def components(events, coverage):
    counts = Counter(r["type"] for r in events)
    v = {"recorded_events": derived(dict(counts), "counts in supplied journal")}
    for channel, kinds in CHANNELS.items():
        for kind in kinds:
            v[kind + "_count"] = (derived(counts[kind], "complete " + channel + " channel")
                                   if channel in coverage else missing("coverage_not_declared"))

    def select(*kinds):
        return [r for r in events if r["type"] in kinds]

    def total(channel, kind, field):
        if channel not in coverage:
            return missing("coverage_not_declared")
        rows = select(kind)
        if not all(field in r for r in rows):
            return missing("incomplete_" + field)
        return derived(sum(r[field] for r in rows), f"sum {kind}.{field}")

    for name, channel, kind, field in (
            ("correction_bytes", "human", "correction", "bytes"),
            ("retrieved_tokens", "retrieval", "retrieval", "tokens"),
            ("retrieval_micro_usd", "retrieval", "retrieval", "micro_usd"),
            ("context_tokens", "generation", "generation", "input_tokens"),
            ("output_tokens", "generation", "generation", "output_tokens")):
        v[name] = total(channel, kind, field)
    for name, channel, kinds in (
            ("human_ns", "human", ("correction", "intervention")),
            ("retrieval_ns", "retrieval", ("retrieval",)),
            ("rework_ns", "work", ("rework",)),
            ("compaction_ns", "context", ("compaction",)),
            ("generation_ns", "generation", ("generation",))):
        rows = select(*kinds)
        if channel not in coverage or any("start_ns" not in r for r in rows):
            v[name] = missing("incomplete_interval_coverage")
        else:
            spans = [Span(r["start_ns"], r["at_ns"]) for r in rows]
            v[name] = derived(occupied(spans), "union of recorded intervals")
    v["compaction_sizes"] = observed(
        [{k: r[k] for k in ("before_tokens", "after_tokens") if k in r} for r in select("compaction")],
        "journal compaction fields when present")
    approvals = select("approval_resolved")
    pending = counts["approval_requested"] - len(approvals)
    waits = [Span(events[r["ref"]]["at_ns"], r["at_ns"]) for r in approvals]
    v["pending_approvals"] = derived(pending, "recorded requests without resolution")
    v["approval_wait_ns"] = (derived(occupied(waits), "union of request-to-resolution intervals")
                             if "approvals" in coverage and not pending else missing("incomplete_approvals"))
    human = counts["correction"] or counts["intervention"] or any(r["actor"] == "human" for r in approvals)
    unknown = (pending or not {"approvals", "human"} <= coverage
               or any(r["actor"] == "unknown" for r in approvals))
    v["human_assistance"] = (derived(True, "recorded human event") if human else
                             missing("human_coverage_unknown") if unknown else
                             derived(False, "complete human and approval channels"))
    v["RR"] = missing("no_frozen_obligation_spans")
    return v


def choices(events, policy):
    """Use explicit thousandths and a separate list of trusted finite opportunities."""
    plan = policy.get("opportunities") if policy else None
    rows = [r for r in events if r["type"] == "choice"]
    if not plan or len(rows) != len(plan):
        return missing("no_complete_choice_design")
    observations = []
    for r, spec in zip(rows, plan):
        _choice_payload(r)
        q = spec["null_per_mille"]
        require(natural(q) and q < 1000, "invalid_null")
        forecast = r.get("forecast")
        observations.append(Opportunity(spec["truth"], r["answer"], spec["options"], F(q, 1000),
                                        None if forecast is None else tuple(F(p, 1000) for p in forecast)))
    return derived(diagnostics(observations), "Candidate C over declared opportunities")


def measure(records, *, policy=None, artifact=None):
    events = list(records)
    # The sequence and field allowlist always apply. Imported optional answers
    # and forecasts are checked inside the Candidate C error boundary below.
    validate(events, check_choices=False)
    first, last = events[0], events[-1]
    if policy is not None:
        require(first["task"] == policy["task"], "wrong_policy_task")
    status = last["type"]
    finished = status in ("completed", "failed")
    coverage = set(last.get("coverage", []))
    elapsed = last["at_ns"] - first["at_ns"] if finished else None
    v = components(events, coverage)
    v["elapsed_ns"] = derived(elapsed, "terminal minus initiation") if finished else missing("open_task")
    v["terminal"] = observed(status, "journal terminal") if finished else missing("open_task")
    v["accepted"] = observed(last.get("accepted"), "controller acceptance")
    g = {"verification": missing("no_bound_artifact"), "units": missing("no_verified_outcome"),
         "tasks_per_second": missing("missing_outcome_or_duration"),
         "completion_mode": missing("no_verified_completion")}
    units = None
    if status == "failed" and elapsed:
        units = 0
    elif (status == "completed" and policy is not None and artifact is not None
          and "delivered_sha256" in last):
        proof = verify(policy, artifact)
        require(last["delivered_sha256"] == proof["artifact_sha256"]["value"], "delivery_mismatch")
        g["verification"] = proof
        if "deadline_ms" in policy:
            timely = elapsed <= policy["deadline_ms"] * 10**6
            g["within_budget"] = derived(timely, "policy deadline against task clock")
            if elapsed and "accepted" in last:
                units = int(last["accepted"] and proof["passed"]["value"] and timely)
        else:
            g["within_budget"] = missing("no_declared_deadline")
    if units is not None:
        g["units"] = derived(units, "terminal failure or checked completion within budget")
        if elapsed:
            g["tasks_per_second"] = derived(F(units * 10**9, elapsed), "units / elapsed seconds")
        if units:
            helped = v["human_assistance"]["value"]
            g["completion_mode"] = (missing("human_coverage_unknown") if helped is None else
                                    derived("assisted" if helped else "autonomous", "V human assistance"))
    try:
        c = choices(events, policy) if finished else missing("open_task")
    except (KeyError, TypeError, ValueError):
        # A bad forecast or choice declaration must not hide the task or its costs.
        c = missing("invalid_choice_evidence")
    return {"V": v, "G": g, "C": c}
