"""C. Exact finite-choice diagnostics, including confidence on deferred items."""
from dataclasses import dataclass
from fractions import Fraction as F

from experiments.candidates import brier, choice_diagnostics


@dataclass(frozen=True)
class Opportunity:
    truth: int
    answer: int | None  # explicit deferral
    options: int
    null: F
    forecast: tuple | None


def ratio(numerator, denominator):
    return F(numerator, denominator) if denominator else None


def diagnostics(observations):
    rows = tuple(observations)
    outcomes, forecasts, losses = [], [], []
    for row in rows:
        if type(row.options) is not int or row.options < 2:
            raise ValueError("invalid option count")
        if type(row.truth) is not int or not 0 <= row.truth < row.options:
            raise ValueError("invalid target")
        if row.answer is not None and (type(row.answer) is not int or not 0 <= row.answer < row.options):
            raise ValueError("invalid option")
        hit = None if row.answer is None else row.answer == row.truth
        outcomes.append((hit, row.null))
        if row.forecast is not None:
            if type(row.forecast) is not tuple or len(row.forecast) != row.options:
                raise ValueError("forecast size mismatch")
            losses.append(brier(row.forecast, row.truth))
            top = max(range(row.options), key=row.forecast.__getitem__)
            forecasts.append((row.forecast[top], top == row.truth))

    result = {**choice_diagnostics(outcomes), "opportunities": len(rows),
              "answered": sum(hit is not None for hit, _ in outcomes),
              "forecast_count": len(forecasts), "brier": None, "bins": None,
              "ece": None, "curve": None}
    if not rows or len(rows) != len(forecasts):
        result["confidence_unavailable"] = "missing_forecast" if rows else "no_opportunities"
        return result

    bins = []
    for i in range(4):
        group = [(p, hit) for p, hit in forecasts if min(3, int(p * 4)) == i]
        n = len(group)
        bins.append({"lower": F(i, 4), "upper": F(i + 1, 4), "n": n,
                     "confidence": ratio(sum(p for p, _ in group), n),
                     "accuracy": ratio(sum(hit for _, hit in group), n)})
    error = sum(b["n"] * abs(b["confidence"] - b["accuracy"]) for b in bins if b["n"])
    curve = []
    for threshold in (0, F(1, 2), F(3, 4), 1):
        # Apply a confidence filter to actual choices. Never turn a deferral into an answer.
        selected = [r for r in rows if r.answer is not None and r.forecast[r.answer] >= threshold]
        curve.append({"minimum": threshold, "answered": len(selected),
                      "coverage": F(len(selected), len(rows)),
                      "risk": ratio(sum(r.answer != r.truth for r in selected), len(selected))})
    return {**result, "confidence_unavailable": None, "brier": F(sum(losses), len(rows)),
            "bins": bins, "ece": F(error, len(rows)), "curve": curve}
