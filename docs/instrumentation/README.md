# Assignment 003 — offline workflow instrumentation

The [experimental package](../../experiments/instrumentation/) captures one
controller-defined task and imports separately scoped evidence. It uses
the standard library, performs no service calls and never discovers session
files. The accepted scorers, runners and historical reports are unchanged.

## Reproduce the demonstration

From the repository root run

```sh
python -B -m experiments.instrumentation --demo
python -B -m unittest discover -s tests -p test_instrumentation.py -v
python -B -m unittest discover -s tests -v
```

**Public evidence.** The [snapshot](pr41.json) preserves selected fields from
[PR #41](https://github.com/axendo79/eTPS/pull/41) at
`22ac139124d447c995f97a39ae3c7c114213872b` and its
[Actions run](https://github.com/axendo79/eTPS/actions/runs/49055598377).
The PR had three commits, 16 changed files and five successful jobs in that
run. The GitHub connector returned the run for the recorded commit query.
The snapshot retains the query separately because the projected run lacked
a head field. This is a record of the lookup, not an independent signature.

The demo checks the LF-normalized [public tables](../frameworks/RESULTS.md)
against their pinned SHA-256 and regenerates the tables using PR #41 code.
Both checks passed during development. A fresh monotonic recording measures
the local regeneration and comparison. Its elapsed time varies. Nothing in
these records establishes the historical task start, actual human effort,
model contribution or historical goodput. No historical session was read.

**Disposable synthetic evidence.** The [demo](../../experiments/instrumentation/demo.py)
creates an isolated temporary directory, writes four input types and a trusted
policy, runs the same file import path as the CLI, then removes the temporary
files. All synthetic times, usage and events below are stipulated.

| Measurement | Reproduced result | Interpretation |
|---|---:|---|
| Task elapsed | 8 s | Initiation to completion, including wait |
| Approval wait | 1 s | One human resolution |
| Active correction | 0.3 s | One recorded workflow intervention, distinct from wait |
| Retrieval | 2 calls, 0.5 s occupied | 0.3 s and 0.4 s with 0.2 s overlap |
| Retrieval volume and charge | 400 tokens, 55 micro-USD | Tokens already included in 1,400 prompt tokens |
| Compaction | 1,440 to 512 tokens | One compaction and one session transition |
| Rework | 1.1 s | Retry after a failed attempt, linked to prior work |
| Research delivery | 6 hits out of 30, sources a and c | Excludes withdrawn source b |
| Verified goodput | 1/8 tasks per second, assisted | One timely, accepted, checked delivery |
| Choice diagnostic | Brier loss 1/8 | One explicit binary forecast, no calibration claim |
| Codex-shaped turn | 3 s | Separate source scope, no inference of task duration |

The synthetic response and controller share one request ID and agree on
input and output counts. The separate Codex-shaped example is unlinked.
Neither the PR nor the disposable files establish real system performance.

## Record a task

The controller owns the task identity, timestamps, acceptance decision and
coverage assertions. Use an opaque task ID. Capture at the point of action.
A minimal local check below exercises actual elapsed time with an in-memory
journal. It verifies the existing public artifact against a known digest.
The sample deadline is illustrative. It does not change the benchmark.

```python
from hashlib import sha256
from io import StringIO
from pathlib import Path
from experiments.instrumentation.evidence import lines
from experiments.instrumentation.journal import Recorder, measure

policy = dict(task="tables", kind="sha256", deadline_ms=10000,
              expected_sha256="26497432fdfe41f5780162048c8ea57962cf17cca1cb06c102c344a4350139f0")
stream = StringIO()
trace = Recorder("tables", stream)
artifact = Path("docs/frameworks/RESULTS.md").read_bytes().replace(b"\r\n", b"\n")
trace.emit("completed", accepted=True, delivered_sha256=sha256(artifact).hexdigest(),
           coverage=["human", "approvals"])
report = measure(lines(stream.getvalue().encode()), policy=policy, artifact=artifact)
assert report["G"]["verification"]["passed"]["value"]
print(report["V"]["elapsed_ns"], report["G"]["completion_mode"])
```

For durable capture, supply a newly created UTF-8 text stream instead.
The recorder flushes each JSONL row and returns its sequence number. Use
one writer and one monotonic clock domain for the entire task. A session
transition can occur inside that observation window. Never splice clocks
across machines or reboots. An interrupted journal stays open. This layer
does not establish journal authenticity or correct for omitted activity.

### Controller event contract

Each row has `task`, contiguous zero-based `seq`, `type` and monotonic
`at_ns`. Recorder creates `started` automatically. Pass additional fields as
keywords to `emit`. For a duration, capture `start_ns=trace.clock()` before
the operation and emit at its end. Intervals are half-open. An omitted
duration is unavailable. Raw prompts, answers, reasoning and commands are
outside this schema.

| Event | Fields and interpretation |
|---|---|
| `completed`, `failed` | Terminal. Optional list `coverage`. Completion can include Boolean controller `accepted` and `delivered_sha256`. |
| `attempt_failed`, `retry` | Retry references an earlier failed attempt by `ref`. |
| `work`, `rework` | Optional start time. Rework references earlier work or rework. Each reference may be consumed once. |
| `approval_requested`, `approval_resolved` | Resolution supplies `ref` and `actor` from human, automatic or unknown. |
| `correction`, `intervention` | Human activity with optional start time. Corrections can include `bytes`. No message intent inference. |
| `compaction`, `session_transition` | Compaction can include start time and `before_tokens`, `after_tokens`. |
| `retrieval` | Optional start time, `tokens` and integer `micro_usd`. Use actual reported charges only. |
| `generation` | Optional start time, inclusive `input_tokens`, `output_tokens` and opaque `request_id`. |
| `choice` | Zero-based `answer` or explicit null deferral. Optional `forecast` is a list of integer thousandths summing to 1,000. |

Terminal coverage lists only channels observed completely for that task.
The channels are `human`, `approvals`, `work`, `context`, `retrieval` and
`generation`. Missing coverage suppresses corresponding totals. Counts in
`recorded_events` describe the supplied journal alone. A zero total requires
complete coverage. For example, a recorded correction without a duration
establishes assistance but leaves active human time unknown.

## Import authorized evidence

Use only the flags for sources available to you. These example filenames
denote explicit exports. The CLI never opens files referenced by input data.

```sh
python -B -m experiments.instrumentation --github-export docs/instrumentation/pr41.json
python -B -m experiments.instrumentation --journal task.jsonl --policy check.json --artifact result.json
python -B -m experiments.instrumentation --local-export responses.jsonl
python -B -m experiments.instrumentation --codex-export authorized.jsonl --authorized-session
```

Each input must be an explicitly named regular file up to 16 MiB. The
session flag attests existing permission. It cannot confer permission.
No home-directory scan, credential lookup, automatic upload or remote fetch
is implemented. The CLI suppresses input text in parse errors. Keep source
records under appropriate custody. Even projected counts, public hashes,
timings and opaque IDs in a journal can be sensitive.

- **Codex.** Selected rollout JSONL with timezone-aware ISO `timestamp`,
  `type` and object `payload`. The importer recognizes `session_meta`,
  `compacted`, and `event_msg` with `task_started` / `task_complete`,
  `turn_started` / `turn_complete`, `turn_aborted`, `user_message`,
  `exec_approval_request`, `apply_patch_approval_request` and `token_count`.
  Pairs are chronological and nonoverlapping. Counts refer to those record
  types only. The last reported cumulative usage snapshot is retained once.
  A turn need not equal a task. User messages do not establish corrections,
  approval actors or active labor. Unprojected rows are counted.
- **GitHub.** Use the [snapshot](pr41.json) envelope. `pull_request` can
  also be a REST PR object with `head.sha` and `head.repo.full_name`.
  Same-repository PRs only. Optional `workflow_run` must match the head
  through its own SHA or the saved connector query. Job IDs must be unique
  and bind to the run. Supplied jobs can be a subset. No CI result alone
  grants completion credit.
- **Local API.** One captured final response per JSONL row, wrapped as
  `{"api":"ollama","request_id":"r1","response":{"done":true,"eval_count":40,"eval_duration":150000000}}`.
  Ollama durations are nanoseconds. `openai-compatible` accepts a final
  response with `choices` and optional `usage.prompt_tokens` and
  `usage.completion_tokens`. Errors remain visible. Never substitute server
  duration for task time or infer decode throughput from ambiguous fields.
  Keep one provider scope per file. To reconcile a journal, include the same
  `task` in every wrapper and a distinct matching request ID in every
  generation event. The importer checks exact request sets and overlapping
  token fields. It never adds the same usage twice or silently fills gaps.

### Final response checks

Assignment 008 shares the final chat and Ollama timing checks with
[application telemetry](../applications/README.md#inference-and-future-evaluation).
Chat choices require a message object and nonblank finish reason. Usage can
be absent or null. The older local file importer still accepts untagged or
`text_completion` text-only lists without a finish reason when it was never
supplied. Explicit null reasons, mixed shapes, empty choices and deltas fail.
On error rows the file importer retains reported usage and the error flag
without response text or decode throughput. The application API accepts
successful final responses only.

If total server time is supplied, known Ollama prompt and evaluation
durations together must fit within it. Missing intervals stay missing.
Duplicate journal request IDs cannot produce a successful one-to-one join.
Codex usage snapshots without any supported counter count as unprojected.
Numeric overflow in JSON input fails before it reaches a report. These
checks concern experimental offline imports. They leave accepted v0.2
telemetry and pending bridge mapping decisions unchanged.

## Optional choice evidence

A malformed imported choice payload invalidates Candidate C for the task.
It cannot remove a verified artifact, a failure, occupied time or costs
from V or G. An explicit null answer is a deferral. An absent answer is
malformed. Missing or null forecasts retain the existing missing-confidence
behavior. A missing or unmatched opportunity design remains unavailable.
Capture and standalone journal validation still check choice fields.
Unknown fields, invalid times, broken references and mixed task identities
still invalidate the journal. The exception applies only to imported
answer and forecast values inside otherwise well-formed events.

## V, G and C projections

Every metric reports a status and value. **Observed** identifies a direct
source field or projection. **Derived** supplies the calculation basis.
**Unavailable** has a null value and reason. Nested diagnostic data retain
the [existing framework](../frameworks/README.md) null conventions.
Exact fractions use numerator and denominator. Source identifiers do not
certify accuracy or completeness.

- **V** reports elapsed time, counters and unions of intervals per activity.
  Approval wait does not equal human labor. Durations can overlap across
  activities. Do not sum them into latency. Correction bytes alone cannot
  identify RR without a frozen obligation and qualifying span.
- **G** uses one externally accepted task, exact delivered-byte binding, a
  separate artifact predicate, a declared deadline and a positive clock.
  A measured failure earns zero. Missing proof, budget or acceptance leaves
  successful credit unavailable. A verified unit is assisted after a known
  human action or human approval. Autonomous requires complete human and
  approval coverage with no human, unknown or pending decision. Otherwise
  the mode stays unknown. A rate describes one task, with all attempts
  inside its clock. Never average these rates across workloads.
- **C** calls the existing diagnostic only for a complete ordered set of
  declared choices. Supply `opportunities` in the policy, for example
  `[{"truth":0,"options":2,"null_per_mille":500}]`. Truth and null come
  from the external design. Missing forecasts leave confidence diagnostics
  unavailable. No forecast or null is inferred from natural language.

The independent policy binds to `task`. Use `kind="sha256"` with a trusted
predeclared digest for known software outputs. For `kind="pooled_research"`
supply a trusted `sources` list with unique `id`, integer `hits`, positive
`total` and Boolean `withdrawn`. The verifier recomputes totals from active
sources and checks an exact JSON object with `hits`, `total` and ordered
`citations`. It verifies arithmetic and source inclusion, not factual truth.
A delivery digest binds the bytes but cannot itself prove correctness.
Neither checker executes arbitrary submitted code.

## Consolidated maintainer review

| Open choice | Current boundary | Evidence needed before expanding |
|---|---|---|
| Task and actor attribution | A trusted controller defines task scope and coverage. No implicit joins from session text or PR timestamps. | Approve consent, retention, opaque correlations and treatment of approvals versus substantive assistance. |
| Verification and independence | Known bytes or a finite research predicate. Controller and policy custody are assumed. | Approve independently maintained test witnesses for novel code, provenance for research sources and trusted binding to the delivered revision. |
| Clock and telemetry coverage | One monotonic task clock. Separate provider and turn scopes. | Define multi-host clock reconciliation, gaps, concurrent work and minimum coverage before comparing systems. |
| Promotion | Isolated experimental reports only. | Review real authorized data quality, versioned schema and baselines before any integration. |

The eTPS author develops Nyx and owns the controls. No system identity is
used to calculate credit. This demonstration provides no evidence for or
against an actual system. No model was called or private history inspected.
