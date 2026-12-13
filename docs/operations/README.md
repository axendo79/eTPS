# Assignment 004 — operational measurement

The [controller](../../experiments/operations/controller.py) evaluates a declared
set of tasks from [Assignment 003 journals](../instrumentation/README.md).
The [report](RESULTS.md) is a **synthetic experiment**. Codex wrote the
fixtures, policies and checks. Observed means read from a supplied source.
Most sources here are scripts with stipulated values. Only the optional
process profile measures this machine. No model, memory provider or human
participant was evaluated.

Joshua Holliday authors eTPS and develops Nyx. This affiliation matters for
workload selection, control design and interpretation. No Nyx implementation
or private evaluation material is used here. All examples are public
development cases and unsuitable for future held-out testing. The original
metrics, accepted contracts and historical runs remain unchanged.

## Reproduce

Use the standard library from the repository root. Choose fresh paths for
file exports. The CLI refuses to overwrite an existing file.

```sh
python -B -m experiments.operations
python -B -m experiments.operations | diff -u docs/operations/RESULTS.md -
python -B -m experiments.operations --json --output run.json --cad-out block.obj
python -B -m experiments.operations --profile
python -B -m unittest discover -s tests -p test_operations.py -v
python -B -m unittest discover -s tests -v
```

The Markdown snapshot is deterministic. JSON retains nanoseconds, exact
fractions, field sources, derivations and reasons for missing measurements.
The profile varies by execution. The demo reopens and validates the exported
OBJ. Its temporary memory store is discarded after the trial.

## Integrate a controller

Plan slots and clock windows **before** receiving evidence. One slot represents
one possible unit. Here is an executable example that starts with an incomplete
plan, accepts a verified delivery and records a failure in the same window.

```python
from experiments.operations.controller import Controller, Slot, Window
from experiments.operations.demo import MS, Script
from experiments.operations.report import controller_markdown
from experiments.instrumentation.evidence import encode

def check(data):
    return data == b"42"

a = Slot("one", "solver", "lab", ("s1",), 1500*MS, check)
b = Slot("two", "other", "lab", ("s2",), 1500*MS, check)
c = Controller([a, b], [Window("lab", 0, 2000*MS)])
c.submit(Script(a).finish(1000, b"42"))
assert c.report()["lab"]["goodput"]["value"] is None
c.submit(Script(b, 500).finish(1500))
snapshot = c.report()
assert snapshot["lab"]["goodput"]["value"] == 1/2
print(controller_markdown(snapshot))
print(encode(snapshot))
```

`Script` drives the recorder with a virtual millisecond schedule and
synthetic coverage declarations. In an integration, supply a `Submission`
per slot with the assigned agent, clock, planned session IDs, ordered journal
events and the delivered bytes. Use a controller-owned clock and acceptance
policy. Session order comes from the plan and transition count from the
journal. Early failures retain the observed prefix. Identity labels and
coverage are trusted inputs. The lock protects concurrent submissions and
report snapshots. Threads in the demo submit prebuilt journals, so thread
scheduling has no effect on fixture timings.

- **Candidate V** retains recorded components and coverage, including
  approval waits, corrections, rework linked to original work, retries,
  retrieval, prompt consumption and compaction sizes. Per-channel time is
  an interval union. Never add overlapping channels to elapsed time or
  add retrieval tokens again to a prompt that already includes them.
  Generation throughput divides output tokens by the sum of matched call
  durations. It requires complete usage and positive durations. Concurrent
  call durations describe service work. Occupancy uses their union.
- **Candidate G** gives one unit for an accepted, correct delivery within
  its relative deadline, including any required review. SHA-256 binds
  terminal delivery and review to the checked bytes. A separately named
  reviewer must start after readiness and all prior recorded work and finish
  by the terminal event. Rejection, incorrect work, lateness and terminal
  failure earn zero. Retries cannot add units. Missing slots, inconsistent
  evidence or duplicate request IDs within a clock suppress the complete
  count and rate. Inspect `issues` and the remaining valid rows.
- **Candidate C** uses the ordered finite opportunities in the slot alongside
  journal answers and forecasts. Missing or invalid choice evidence leaves
  diagnostics unavailable. These outcomes do not override the artifact check.
  No reconstruction ratio is inferred from session or retrieval sizes.

For each clock, goodput is verified units divided by the **full declared
window in seconds**, including idle time and failed work. Occupancy is the
union of valid task intervals within that window. Durations and absolute
timestamps from unrelated clocks are never pooled. An incomplete plan can
still show partial occupancy. Each memory configuration has a separate trial.

Completion is assisted if logged help, a human review or a separate
intervention witness shows help. Autonomous classification requires complete
negative journal coverage for human events and approvals **and** an explicit
negative independent witness. Otherwise a verified task has unknown mode.
The witness can flag a contradiction without supplying a duration. Logged
human time excludes approval waits and review time, which are shown separately.
No instrumentation here detects collusion, help hidden from every observer,
omissions before planning or replay under new identifiers. Predicates must
be trusted, deterministic and specific to their workload. Hash checks alone
cannot establish who produced an artifact.

## What the fixtures exercise

| Workflow | Independent evidence and result |
| --- | --- |
| Software | A restricted AST interpreter checks integer clamping from −100 through 100 without executing submitted Python. A separate mock review checks the exact allowed patch. One retry and 600 ms of rework still yield one unit. |
| Research | Recompute pooled counts from the two eligible synthetic sources, require both citations and exclude the withdrawn source. The two overlapping lookups occupy 800 ms. |
| Continuation | After compaction and a session transition, require revision v2 and exactly the remaining ordered actions. Missing witness evidence leaves assistance unknown. |
| Parametric CAD | Generate a 40 × 20 × 6 mm block with length twice width. Check a restricted OBJ grammar, corner set, face planes, oriented triangle areas and paired directed edges. These checks establish neither mechanical strength nor manufacturability. |
| Orchestration | Both scripted routes deliver the required sum. Remote decode is faster (50 vs 80/3 tokens/s), yet client completion takes 2.5 vs 1.8 s. Each provider has its own timestamp origin. |
| Manipulation | A wrong 400 tokens/s delivery earns zero. The uniform and certain guessing policies have identical chance-level hits. Their multiclass Brier losses are 3/4 and 3/2. Four opportunities cannot validate calibration. |

The project window verifies four of five slots in ten seconds, including a
two-second failed slot. The [regressions](../../tests/test_operations.py)
also shift clock origins, enumerate overlapping intervals, drop submissions,
substitute bytes, forge reviews, hide intervention and omit usage. The
observations demonstrate how the controller behaves under these inputs.
They provide no estimates of population performance.

## Memory adapter

Implement [Memory](../../experiments/operations/memory.py) with
`put(Fact)`, `next_session()` and `lookup(key) -> tuple[Fact, ...]`.
Use a fresh isolated mock for every call to
`memory_trial("external", service=mock)` in
[demo.py](../../experiments/operations/demo.py). The adapter only sees
supplied records and queries. Keep the verifier outside it. A returned
record must match a prior write. This check cannot prove durable storage.
Adapter exceptions abort the demo and must be investigated before comparison.

The first session writes an outdated label, its update and two distractors.
The second queries the label. The evaluator selects the latest matching
returned revision and supplies one correction on a miss. Every arm crosses
a third session boundary and is queried again. Only the final delivery is
eligible for credit. The first hit and correction remain visible.

- Full context replays all records. Reset-only drops them between sessions.
- Chronological returns the last two records. Exact returns all matching keys.
  Full-text uses case-folded word matching across the rendered record,
  including distractors.
- The external mock reopens a disposable JSONL file on every operation.
  It ties exact retrieval here. A stale adapter can fail after correction.

Prompts use 20 stipulated base tokens plus whitespace-delimited returned
words per query. Indexed writes cost 50 ms each. Each indexed lookup costs
100 ms, or 1,900 ms in the excessive-retrieval variant. These are simulation
parameters. The latter yields the correct result in 5,100 ms and misses the
4,000 ms deadline. Context replay and reset have no indexed store charges.
Payload bytes exclude serialization overhead. No tokenizer, database
performance or service cost has been measured.

## Resource adapters

A [Meter](../../experiments/operations/resources.py) returns cumulative
`Counters`. Supply `controller.report(meters={clock: (before, after)})`
with matching window endpoints, clock and scope. Count the pair once for
the whole domain. CPU ns may include multiple cores. GPU busy ns represents
one device and cannot exceed elapsed time. Energy is in microjoules.
Missing counters, detected resets and impossible GPU deltas remain unavailable.
Peak RSS is the lifetime high-water mark at the end, never a per-task delta.
The opt-in simulator profile uses Python process CPU time and Linux/macOS
RSS where supported. There is no built-in GPU or energy sampler.
Host observations cannot be charged to any virtual agent or provider.

## Consolidated maintainer review

Before using this experiment for comparative claims, resolve these together.

1. Agree on a preregistered workload mix, task boundaries, observation windows,
   deadlines, terminal policy and treatment of incomplete submissions.
2. Assign independent custody of future unseen tasks, checks, reviewer identities
   and intervention records. Decide which assistance categories are meaningful
   and what evidence can substantiate an autonomous completion.
3. Approve symmetric memory capacity, reset and correction policies, tokenizer,
   retrieval budgets, independent service isolation and resource attribution.
   Decide which device meters and clock alignment evidence would be adequate.

No live evaluation, replacement score, deployment or contract adoption is
part of this draft.
