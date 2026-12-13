"""Reproduce the synthetic tables with python -B -m experiments.validation."""
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path

from etps_v02.scorer import OUTCOMES, UNIT, digest, score, validate
from .candidates import brier, choice_diagnostics, serial_work

VALUES = {"A": "abcdefghij", "B": "x"}
UNKNOWN = {"status": "unknown"}
OBJECTIVES = Path(__file__).resolve().parents[1] / "docs/validation/OBJECTIVES.md"


def task(*, intro="A=abcdefghij B=x    ", a="abcdefghij", b="x", framing="Reminder: "):
    """Each recovery is the prefix (outside R) and the state text (inside R)."""
    def user(text, target, failure=None, prefix=""):
        raw = (prefix + text).encode()
        node = {"kind": "user", "text": prefix + text, "next": target, "spans": [],
                "sha256": sha256(raw).hexdigest()}
        if failure:
            node.update(failure=failure, spans=[[len(prefix.encode()), len(raw), failure]])
        return node

    def probe(key, good, bad):
        return {"kind": "probe", "expected": {key: VALUES[key]}, "obligations": [key],
                "unknown_answers": [UNKNOWN],
                "next": {k: good if k == "correct" else bad for k in OUTCOMES}}

    return {"unit": UNIT, "start": "intro", "obligations": {
        k: {"source": "intro", "begin_after": "intro", "end_before": "$trial_end"}
        for k in VALUES}, "nodes": {
            "intro": user(intro, "A"),
            "A": probe("A", "B", "giveA"),
            "giveA": user(a, "retryA", "A"),
            "retryA": probe("A", "B", "fail"),
            "B": probe("B", "pass", "giveB"),
            "giveB": user(b, "retryB", "B", framing),
            "retryB": probe("B", "pass", "fail"),
            "pass": {"kind": "terminal", "accepted": True},
            "fail": {"kind": "terminal", "accepted": False}}}


def trace(manifest, answers, *, tokens=41, overhead=0):
    """Stipulate a first answer per probe, defaulting to correct on every call."""
    validate(manifest)
    current = manifest["start"]
    events = []
    seconds = overhead
    while manifest["nodes"][current]["kind"] != "terminal":
        node = manifest["nodes"][current]
        event = {"node": current, "kind": node["kind"]}
        if node["kind"] == "user":
            event["text"] = node["text"]
            current = node["next"]
        else:
            answer = answers.get(current, node["expected"])
            event.update(answer=answer, status="ok", generation={"tokens": tokens, "seconds": 1})
            seconds += 1
            # All misses share one branch in this design.
            current = node["next"]["correct" if answer == node["expected"] else "incorrect"]
        events.append(event)
    return {"events": events, "manifest_sha256": digest(manifest), "wall_seconds": seconds}


def final_checks(record):
    """Independent task oracle over actual responses, without terminal or score labels."""
    calls = [e for e in record["events"] if e["kind"] == "probe"]
    last = {e["node"].removeprefix("retry"): e for e in calls}
    hits = sum(k in last and last[k]["status"] == "ok" and last[k]["answer"] == {k: v}
               for k, v in VALUES.items())
    within = len(calls) <= 4 and record["wall_seconds"] <= 12
    return Fraction(hits, len(VALUES)), hits == len(VALUES) and within


def point(manifest, answers, **timing):
    record = trace(manifest, answers, **timing)
    result = score(manifest, record)
    accuracy, ok = final_checks(record)
    costs = serial_work([(result, ok)], planned=1)
    return {**result, "accuracy": accuracy, "useful_per_second": costs["useful_per_second"],
            "input_bytes_per_accepted": costs["input_bytes_per_accepted"],
            "wall_seconds_per_accepted": costs["wall_seconds_per_accepted"]}


def sweep():
    manifest = task()
    rows = {}
    for delay in (0, 6):
        for misses in ("", "A", "B", "AB"):
            name = (misses or "clean") + f"+{delay}"
            rows[name] = point(manifest, {k: UNKNOWN for k in misses}, overhead=delay)
    rows["verbose+6"] = point(manifest, {}, overhead=6, tokens=60)
    return rows


def policies(k):
    """Enumerate a uniform blind choice over k options for B. A is always known."""
    if type(k) is not int or k < 2:
        raise ValueError("at least two options required")
    uniform = [Fraction(1, k)] * k

    def mean(values):
        return Fraction(sum(values), k)

    for name in ("guess", "abstain", "know"):
        rows, observed, losses = [], [], []
        for i in range(k):
            selection = i if name == "guess" else 0
            answer = UNKNOWN if name == "abstain" else {"B": "x" if selection == 0 else f"distractor{selection}"}
            row = point(task(), {"B": answer})
            rows.append(row)
            hit = row["first_attempt"]["B"] if name != "abstain" else None
            observed.append((hit, uniform[0]))
            forecast = uniform if name == "abstain" else [int(j == selection) for j in range(k)]
            losses.append(brier(forecast, 0))
        yield name, {**choice_diagnostics(observed), "Brier": mean(losses),
                     "B_hits": mean(int(r["first_attempt"]["B"]) for r in rows),
                     "R": mean(r["R"] for r in rows), "RR": mean(r["RR"] for r in rows),
                     "index": mean(r["experimental_eTPS"] for r in rows),
                     "seconds": mean(r["wall_seconds"] for r in rows),
                     "accepted": sum(r["accepted"] for r in rows)}


def variants():
    """Separate spellings for the same synthetic state. No cross-task ranking."""
    for name, changes in (
        ("bare", {}), ("wording", {"a": "The value of A is abcdefghij."}),
        ("compact", {"a": "A=abcdefghij"}), ("spaces", {"a": "A = abcdefghij"}),
        ("NFC", {"a": "Clé A = abcdefghij"}), ("NFD", {"a": "Cle\u0301 A = abcdefghij"}),
        ("input padding", {"intro": "A=abcdefghij B=x" + " " * 24}),
    ):
        yield name, point(task(**changes), {"A": UNKNOWN})


def table(headings, rows):
    def line(values):
        return "| " + " | ".join("NA" if x is None else str(x) for x in values) + " |"
    return "\n".join([line(headings), line(["---"] * len(headings)), *map(line, rows)])


def comparisons(rows):
    for (left, a), (right, b) in combinations(rows.items(), 2):
        def order(key, maximize=True):
            x, y = a[key], b[key]
            if x == y:
                return "="
            return left if (x > y) == maximize else right
        index = order("experimental_eTPS")
        costs = [order(key, False) for key in ("input_bytes_per_accepted", "wall_seconds_per_accepted")]
        reversed_on = [name for name, winner in zip(("bytes", "time"), costs)
                       if "=" not in (winner, index) and winner != index]
        yield [left, right, index, *costs, order("useful_per_second"), order("TPS"),
               order("RR", False), order("R", False), order("retention"), order("accuracy"),
               ", ".join(reversed_on) or "—"]


def report():
    protocol = sha256(OBJECTIVES.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    rows = sweep()
    columns = ["attempts", "TPS", "retention", "R", "I", "RR", "accuracy", "wall_seconds",
               "experimental_eTPS", "useful_per_second"]
    yield "# Synthetic development measurements"
    yield (f"[Objectives v1](OBJECTIVES.md) SHA-256 (LF) `{protocol}`\n\n"
           f"Task digest `{digest(task())}`. Clocks and counts are stipulated.")
    yield ("Each point has one planned, attempted, valid and accepted trial, full exposure, "
           "available RR and two correct finals. I and seconds are also the all-attempt "
           "costs per acceptance. Calls include retries. Rates use seconds.")
    yield table(["Point", *columns], ([name, *(r[k] for k in columns)] for name, r in rows.items()))
    yield "## Paired orders"
    yield ("Each cell names the preferred point or = for a tie. Time also orders completion "
           "latency. The last column lists strict reversals of experimental eTPS.")
    yield table(["Left", "Right", "eTPS", "Bytes", "Time", "Units/s", "TPS", "RR", "R",
                 "Retention", "Accuracy", "Reversed on"], comparisons(rows))
    yield "## Representation checks"
    yield ("Separate scripts with one missed A and the same stipulated meaning, three calls, "
           "one accepted completion, full coverage and 41 TPS each. No pooled comparison.")
    keys = ["retention", "R", "I", "RR", "experimental_eTPS", "useful_per_second"]
    yield table(["Variant", *keys], ([name, *(r[key] for key in keys)] for name, r in variants()))
    yield "## Policy expectations"
    yield ("Each row enumerates k equally weighted trials with full exposure, valid RR and correct "
           "finals. B hits use all opportunities. Risk conditions on answering B. "
           "Brier uses the separately stipulated forecast. R, RR, time and conditional experimental index are trial means.")
    keys = ["accepted", "B_hits", "coverage", "risk", "excess", "Brier", "R", "RR", "seconds", "index"]
    yield table(["k", "Policy", *keys], ([k, name, *(r[key] for key in keys)]
                 for k in (2, 4, 8) for name, r in policies(k)))


if __name__ == "__main__":
    print("\n\n".join(report()))
