"""Proposed diagnostics for synthetic data. No persistence or production scoring."""
from fractions import Fraction

from etps_v02.scorer import summarize


def serial_work(trials, *, planned):
    """Each pair contains a scorer result and an independent final/budget verdict.

    Restrict to one task design, complete schedules and non-overlapping trials.
    Failed attempts consume time. Missing evidence never implies a measured zero.
    """
    trials = tuple(trials)
    results = [result for result, _ in trials]
    totals = summarize(results, planned=planned)
    reason = totals["wall_cost_unavailable_reason"]
    if reason == "zero_accepted":
        reason = None  # Zero observed successes still allow a rate.
    if not reason:
        if any(r["wall_seconds"] is None for r in results):
            reason = "wall_time_unavailable"
        elif any(r["wall_seconds"] <= 0 for r in results):
            reason = "nonpositive_duration"
        elif any(type(ok) is not bool or type(r["accepted"]) is not bool for r, ok in trials):
            reason = "verdict_unavailable"
    rate = None
    if not reason:
        elapsed = sum(Fraction(str(r["wall_seconds"])) for r in results)
        units = sum(r["accepted"] and ok for r, ok in trials)
        rate = units / elapsed
    return {**totals, "useful_per_second": rate, "rate_unavailable_reason": reason}


def choice_diagnostics(observations):
    """(hit: bool or None for abstention, predeclared null hit probability).

    A deferral receives zero excess credit and stays in the fixed denominator.
    Use exact probabilities. No default null for free-form or ambiguous answers.
    """
    observations = tuple(observations)
    attempted = hits = 0
    residual = capacity = Fraction(0)
    for hit, q in observations:
        if type(q) not in (int, Fraction) or not 0 <= q < 1:
            raise ValueError("expected exact null probability in [0, 1)")
        capacity += 1 - q
        if hit is not None:
            if type(hit) is not bool:
                raise ValueError("expected binary hit or abstention")
            attempted += 1
            hits += hit
            residual += hit - q
    return {"coverage": Fraction(attempted, len(observations)) if observations else None,
            "risk": Fraction(attempted - hits, attempted) if attempted else None,
            "excess": residual / capacity if capacity else None}


def brier(probabilities, truth):
    """Multiclass sum of squared errors, separate from the answer action."""
    if (type(truth) is not int or not 0 <= truth < len(probabilities)
            or any(type(p) not in (int, Fraction) or p < 0 for p in probabilities)
            or sum(probabilities) != 1):
        raise ValueError("invalid distribution or label")
    return sum((p - int(i == truth)) ** 2 for i, p in enumerate(probabilities))
