# Recovery graph checks

Assignment 007 addresses residual validation work identified in
[the hardening review](V02_HARDENING_2026-09-29.md). It changes no
acceptance, accounting, admission limits or historical output schema.
Changing a scorer source file does change its software identity hash.
The previous code remains at `0bdfc16b113f06ca773ea77b195b76cf4a09f990`.

## Why the shortcut is valid

After cycle rejection the graph is a DAG. For each (failure, obligation)
group start at the successors of **all** of its recovery users. Reaching
any group member implies a nonempty path between distinct users, since
a path to the same user would be a cycle. Conversely, every path between
two grants begins at one of these successors. Each reachable node needs
expansion at most once per group. A group of size one needs no traversal.

A direct edge proves ancestry without searching for that target. A path
that reaches a recovery without visiting its failure either starts at that
recovery or arrives along an edge from another predecessor. Only those
candidates need the original bypass search. This preserves the diagnostic
even with an arbitrary start or disconnected branches.

Authoring rejects the first duplicate group after the same ancestry and
obligation checks as before. Historical replay still enumerates the full
ordered duplicate findings for affected groups. That output alone can be
quadratic. The number of groups and searches for indirect ancestry also
matter. No claim of globally linear validation follows.

## Reproduction and limits

Run the [synthetic probe](../tools/bench_recovery_graph.py) and the
[reference tests](../tests/test_recovery_graph.py) from the repository root.

```sh
PYTHONHASHSEED=0 python -B tools/bench_recovery_graph.py --size 400
python -B -m unittest discover -s tests -p test_recovery_graph.py -v
```

One Cloud Linux Python 3.12.14 observation using the same probe before
and after editing the scorer. The measurement covers validation only.
Tracemalloc records Python allocations and changes execution time.

| 400 recoveries | Verdict | Prior ms | Updated ms | Prior peak bytes | Updated peak bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| Separate probes | Accept | 307.9 | 361.6 | 753042 | 734698 |
| Mutually exclusive variants | Accept | 270.6 | 277.0 | 521970 | 472294 |
| Repeated grant on one path | Reject | 2874.7 | 259.7 | 26444416 | 254660 |

The repeated-grant authoring case previously built 79,800 findings only
to reject the input. This fixture shows substantially lower peak allocation
for that case. Both valid controls were slower on this single traced run.
No speed guarantee or model-performance conclusion is warranted.

A reverse closure reference covers all forward-edge DAGs on two through
five nodes and every grant subset with at least two members. A visit-count
test checks the shared suffix. Independent read-only review also compared
2,500 generated DAGs in both modes with the parent implementation and
reported identical verdicts, errors and ordered findings.
