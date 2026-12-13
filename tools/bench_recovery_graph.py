"""Public synthetic development inputs. Informational validation time and Python heap only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import tracemalloc

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from etps_v02 import scorer


def workload(shape, count):
    if shape not in ("separate", "variants", "repeated") or not 2 <= count <= 1000:
        raise ValueError("expected a known shape and 2–1000 recoveries")
    text = "database=SQLite"
    base = dict(kind="user", text=text, sha256=hashlib.sha256(text.encode()).hexdigest())
    nodes = {"intro": dict(base, spans=[], next="p0"), "end": dict(kind="terminal", accepted=True)}
    for i in range(count):
        following = f"p{i+1}" if i+1 < count else "end"
        alternate = following if shape == "variants" else "end"
        nodes[f"p{i}"] = dict(kind="probe", obligations=["db"], expected={"db": "SQLite"},
                             unknown_answers=[], next={o: alternate if o == "correct" else f"u{i}"
                                                       for o in scorer.OUTCOMES})
        nodes[f"u{i}"] = dict(base, failure=f"p{i}" if shape == "separate" else "p0",
                             spans=[[0, 15, "db"]], next="end" if shape == "variants" else following)
    return dict(unit=scorer.UNIT, start="intro", nodes=nodes,
                obligations=dict(db=dict(source="intro", begin_after="intro", end_before="$trial_end")))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=300)
    size = parser.parse_args().size
    for shape in ("separate", "variants", "repeated"):
        graph = workload(shape, size)
        tracemalloc.start()
        start = time.perf_counter_ns()
        try:
            accepted = scorer.validate(graph) == []
        except scorer.InvalidRecord as exc:
            if str(exc) != "duplicate recovery authorization on a common path":
                raise
            accepted = False
        elapsed = time.perf_counter_ns() - start
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        if accepted != (shape != "repeated"):
            raise RuntimeError("unexpected validation result")
        print(json.dumps(dict(shape=shape, size=size, accepted=accepted, elapsed_ns=elapsed,
                              traced_peak_bytes=peak)))


if __name__ == "__main__":
    main()
