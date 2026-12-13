"""Print a reproducible report. The JSON option includes every slot and diagnostic."""
import argparse
from fractions import Fraction
import json

from .comparison import compare, disagreements, study


def table(headers, rows):
    def line(values):
        return "| " + " | ".join("NA" if v is None else str(v) for v in values) + " |"
    return "\n".join([line(headers), line(["---"] * len(headers)), *map(line, rows)])


def report():
    yield "# Synthetic framework comparisons"
    yield ("Each row measures four scheduled tasks of one type. All four were attempted, valid "
           "and fully observed. Clocks are synthetic. Durations are in milliseconds. "
           "G reports verified tasks per second. NA denotes an undefined ratio.")
    yield ("The last column compares the row with direct on the [selected objectives](README.md). "
           "Left prefers the row, right prefers direct. No pooling across workflows.")
    results = study()
    for workflow, arms in results.items():
        yield f"## {workflow.title()}"
        yield table(["Policy", "TPS", "First hits", "Final hits", "Accepted", "Action hits",
                     "Late", "Verified", "G", "Order"],
                    ([p, r["TPS"], r["first_hits"], r["final_hits"], r["accepted"],
                      r["action_hits"], r["deadline_misses"], r["verified"], r["goodput"],
                      compare(r, arms["direct"])] for p, r in arms.items()))
        keys = ("I", "R", "interventions", "human_ms", "rework_tokens", "rerun_ms", "context_tokens",
                "retrieved_tokens", "retrieval_ms", "elapsed_ms")
        yield table(["Policy", *keys, "ms/accepted"],
                    ([p, *(r["totals"][k] for k in keys), r["ms_per_accepted"]] for p, r in arms.items()))
        yield "Pairwise orders against G over the same 66 pairs. Ties are counted separately."
        yield table(["Baseline", "Agree", "Reverse", "One tie", "Both tie", "Unavailable"],
                    ([name, *counts.values()] for name, counts in disagreements(arms)))
    yield "## First responses and continuity"
    yield ("The following diagnostics are shown for software. The other three workflows "
           "use the same response pattern. The JSON report records them separately. "
           "Continuity conditions on a correct pre-boundary answer. Recovery conditions on a first miss.")
    keys = ("coverage", "risk", "excess", "brier", "ece")
    yield table(["Policy", "Held", "Lost", "Gained", "Missed both", "Continuity", "Recovery", *keys],
                ([p, *r["transitions"].values(), r["continuity"], r["recovery_rate"],
                  *(r["choice"][k] for k in keys)] for p, r in results["software"].items()))
    yield "### Mixed policy reliability and selective risk"
    sample = results["software"]["mixed"]["choice"]
    yield table(["Lower", "Upper", "Count", "Mean confidence", "Top accuracy"],
                (b.values() for b in sample["bins"]))
    yield table(["Minimum confidence", "Answered", "Coverage", "Risk"],
                (b.values() for b in sample["curve"]))


def exact(value):
    if isinstance(value, Fraction):
        return {"numerator": value.numerator, "denominator": value.denominator}
    raise TypeError(type(value).__name__)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    if parser.parse_args().json:
        print(json.dumps(study(), default=exact, allow_nan=False, indent=2))
    else:
        print("\n\n".join(report()))
