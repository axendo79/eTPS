"""Within-workflow orders. Directions are explicit, and no weighted index is produced."""
from itertools import combinations

from .fixtures import POLICIES, simulate
from .measurement import evaluate
from .workflows import TASKS

# Higher is better for outcomes, lower for resources. TPS is a separate baseline.
BENEFITS = ("verified", "acceptance", "first_accuracy", "goodput")
COSTS = ("I", "human_ms", "context_tokens", "retrieval_ms", "elapsed_ms")


def compatible(left, right):
    if left["workflow"] != right["workflow"] or left["budget_ms"] != right["budget_ms"]:
        raise ValueError("different workflows")
    if left["issues"] or right["issues"]:
        return False
    if [r["spec"] for r in left["slots"]] != [r["spec"] for r in right["slots"]]:
        raise ValueError("different task designs")
    return True


def compare(left, right):
    if not compatible(left, right):
        return "incomplete"
    preferred = set()
    for key in BENEFITS + COSTS:
        if key in BENEFITS:
            x, y = left[key], right[key]
        else:
            x, y = left["totals"][key], right["totals"][key]
        if x is None or y is None:
            return "incomplete"
        if x != y:
            preferred.add("left" if (x > y) == (key in BENEFITS) else "right")
    if len(preferred) == 2:
        return "tradeoff"
    return next(iter(preferred), "tie")


def study():
    return {workflow: {p: evaluate(workflow, simulate(workflow, p)) for p in POLICIES}
            for workflow in TASKS}


def disagreements(arms):
    """Compare simple baselines to G, keeping one-sided and joint ties explicit."""
    for name, key in (("TPS", "TPS"), ("acceptance", "acceptance"), ("first hits", "first_accuracy"),
                      ("less input", "I"), ("less labor", "human_ms"), ("less time", "elapsed_ms")):
        counts = dict(agree=0, reverse=0, one_tie=0, both_tie=0, unavailable=0)
        for a, b in combinations(arms.values(), 2):
            if not compatible(a, b):
                counts["unavailable"] += 1
                continue
            x, y = (a[key], b[key]) if key not in COSTS else (b["totals"][key], a["totals"][key])
            g, h = a["goodput"], b["goodput"]
            if None in (x, y, g, h):
                outcome = "unavailable"
            elif x == y or g == h:
                outcome = "both_tie" if x == y and g == h else "one_tie"
            else:
                outcome = "agree" if (x > y) == (g > h) else "reverse"
            counts[outcome] += 1
        yield name, counts
