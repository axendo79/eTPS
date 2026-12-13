# eTPS architecture

Status: an experimental byte scorer, offline/live/manual runners (including the authorized live exploratory adapter) and SQLite journal are implemented; the complete v0.2 measurement flow remains proposed. Baseline code inspected at `ea51ce82e011c7e65bdc43e9d5af923cdcec4897`. This document was drafted with Codex assistance; [provenance](docs/v0.2/PROVENANCE.md) distinguishes decisions from proposals.

## Existing v0.1 implementation

`task_validator.py` calls an OpenAI-compatible endpoint, derives heuristic observations from assistant output, and passes them to `scorer.py`. It prints trial summaries; it does not complete the documented logger lifecycle. `scorer.py` applies the legacy efficiency, quality and continuity formula. `logger.py` provides separate SQLite run/task storage and aggregation functions. `seit.py` consumes scorer result types. `leaderboard.py` reads logger and user-profile stores; `user_profile.py` provides profile, consent and linking utilities.

These are existing code paths, not endorsements of measurement correctness. In particular, keyword presence, estimated reconstruction, timing boundaries and aggregate persistence are inadequate for the proposed v0.2 contract. Full limitations are recorded in [v0.1 status](docs/V0.1_STATUS.md). No attempt has been made to reinterpret old stored scores as v0.2 measurements.

## Proposed complete v0.2 flow — scorer, offline/live/manual runners and journal implemented

```text
Versioned specification + frozen profile/corpus + configuration
                            |
                 Scripted task controller
                            |
              System adapter -> evaluated system
                            |
      Raw event, output, usage and timing record
                 |                        |
       Frozen answer predicate     Input span accounting
                 |                        |
       Failure/acceptance events    Verified R subset of I
                 |                        |
          Authorized recovery branch -----+
                            |
          Replayable trial record and separate metrics
```

### Specification and manifest

The specification defines meaning and authority. The manifest supplies state IDs and versions, sources, applicability, current/historical validity, obligation intervals, expected-answer predicates, complete user-event variants, recovery spans, branch rules, budgets, cache/reset policy and recap schedule. The evaluated system declares configuration only.

Detailed finite-variant matching and governance rules remain proposals in the [contract](docs/v0.2/MEASUREMENT_CONTRACT.md). The manifest is not yet authored or frozen. Primary accounting uses exact UTF-8 bytes; optional token accounting is separate.

### Controller and adapter

The controller delivers fixed scheduled user content. A recovery event requires a linked observed failure on the same active obligation and authorization by the frozen branch. Treatment identity is not a branch input. The adapter exposes only public task material to the system; private answer keys, failure annotations and scoring labels must not enter prompts or memory stores.

An unknown model answer follows the frozen failure policy. An off-script user message is a measurement protocol deviation, with RR unavailable rather than implicitly zero. Recovery is not inferred from an assistant saying “as mentioned earlier.”

The controller policy must cover every output with ordered categories and a final catch-all, including timeout, malformed data and exhausted retries. No unfamiliar answer should require operator-authored recovery. Missing transitions are protocol defects; retain their traces, report incomplete comparisons and repair only through a new frozen manifest. A run ledger records fixed planned slots and every attempted/unattempted outcome across both arms. Prior exposure declarations sit alongside independent freeze evidence but have a different, self-attested trust status.

### Independent outputs

Record binary terminal acceptance separately from first-attempt retention. Input accounting uses actual delivered text, fixed variant spans, UTF-8 identity encoding and union of qualifying byte positions. RR excludes replayed history, generated output and internal retrieval input; record those processing costs separately.

Raw generation TPS needs matching backend token counts and generation timings. Client latency, time to first token, observable inter-token/chunk timing, task elapsed time, retrieval and retry costs are separate. Missing backend observability is reported as unavailable, not estimated away.

Experimental eTPS is derived only where its components and acceptance conditions permit it. It cannot replace the recorded measurements. One result binds to one profile/version/hash and corpus release; no cross-profile metric mixing is permitted in the proposed publication rule.

### Replay and trust boundary

Retain exact delivered text, response bytes, ordered events, state/obligation references, branch/variant IDs, byte offsets, raw clocks/counts, acceptance outcomes, deviations and configuration hashes. Replay must reproduce classifications and unrounded arithmetic. The new offline journal preserves inputs and recomputes exact scorer results; legacy storage does not satisfy this requirement.

A frozen hash identifies content; confirmatory work requires independent external publication evidence and a later run-start reference to demonstrate freeze-before-run ordering. A local file timestamp or commit date alone does not establish it. OpenTimestamps is selected for confirmatory manifests. Calibration uses a committed hash and complete artifacts/attempt ledger; this is traceability, not independent timing proof.

The implemented offline controller consumes predeclared response bytes, journals public request history and follows the finite branch graph. It does not call a model or implement memory operations. SQLite stores exact source artifacts and all planned slots; aborted/incomplete attempts remain visible and cannot be silently repeated. See [offline runner limits and usage](docs/v0.2/OFFLINE_RUNNER.md).

## Isolated validation experiments

[experiments/validation.py](experiments/validation.py) builds synthetic
in-memory records and calls the pure scorer. A separate final-value and
budget check feeds [candidate diagnostics](experiments/candidates.py).
The runner, replay, storage and production reports never import this package.
The [assessment](docs/validation/ASSESSMENT.md) separates arithmetic
verification from testing the meaning of a score. See the [compatibility
notes](docs/validation/DECISIONS.md#compatibility-of-the-bounded-repairs)
for the new authoring collision check and malformed timing rejection.

[Assignment 002](docs/frameworks/README.md) adds
[experiments/frameworks](experiments/frameworks/) as a separate in-memory
consumer of the pure scorer. Synthetic workflow definitions and independent
artifact predicates live in `workflows.py`. The simulator supplies immutable
trials. `measurement.py` validates serial schedules and calculates V and G.
`calibration.py` receives first post-boundary decisions and optional forecasts
for C. Only the comparison and report layers associate results with policy
names. No production import, live adapter, database migration or rescore
is required.

[Assignment 003](docs/instrumentation/README.md) adds
[experiments/instrumentation](experiments/instrumentation/). A caller-owned
controller stream records monotonic task events. Separate adapters project
authorized files into source-specific observations. Only an explicit task and
request match reconciles API counters. A trusted policy checks the delivered
artifact separately. Task reports reuse interval unions and finite-choice
diagnostics from Assignment 002 without constructing artificial trials.
There is no production import, discovery service or live provider call.

[Assignment 004](docs/operations/README.md) adds a separate
[operational controller](experiments/operations/). A fixed plan maps task
IDs to agents, ordered sessions, clock windows, deadlines, predicates and
optional reviewers. The controller takes snapshots of submitted journals,
checks delivered bytes and reports V components and C diagnostics per task.
It computes failure-inclusive G per complete window. Resources belong to
a sampling scope, with no automatic per-agent attribution. Memory adapters
only receive synthetic writes, queries and session boundaries. Local exports
keep virtual schedules, provider clocks and host profiling separate.

[Assignment 005](docs/applications/README.md) runs
[fixed child applications](experiments/applications/) in temporary
workspaces. A controller measures concurrent attempts, process exits
and scoped resource counters. It independently evaluates collected
artifacts and retains failed attempts. The offline report separates
these measurements from earlier scripted intervention examples and
mock inference responses. The optional pinned Nyx client has a separate
entry point, store and evidence record. Neither its timings nor the mock
responses feed application goodput.

[Assignment 006](docs/applications/README.md#check-and-recover-new-runs)
adds a development-only task journal. A single controller serializes worker
results and records a final clock boundary. Offline verification rechecks
the schedule, exits, delivery bytes and task predicates before rebuilding
reports. Missing final boundaries suppress full-window rates. This format
is separate from the v0.2 SQLite journal.

The [portable kit builder](tools/build_application_kit.py) packages only
the explicit application dependency list, license and operator notes.
The [launcher](tools/application_launcher.py) checks the manifest before
package imports under isolated Python. The trust anchor for archival
distribution must be external to the ZIP. No package manager, background
process, user configuration or live model dependency is required.

The [source inventory](experiments/applications/provenance.py) is common
to kit assembly and application journals. A source discrepancy is a separate
diagnostic from internal report consistency. History without module hashes
remains unattributed. No journal-provided path is opened to compare sources.

## Scope boundaries

The standalone [opt-in answer contract](docs/v0.2/ANSWER_CONTRACT.md) supplies
public descriptor validation, compressed H3 rendering and a content-free
conformance CLI for mapper bundles. It is an implemented authoring diagnostic,
separate from scorer, runner and replay. It reads only bounded named artifacts;
its report contains rule IDs, task IDs, field names and counts. Applying new
wording in an execution still requires a new release/derivation and freeze.

Nyx is one possible treatment, not an internal dependency or source of benchmark ground truth. No Nyx-specific scoring dimension is authorized. Account systems, leaderboard infrastructure, website features and SEIT are not prerequisites for measurement validity. Real traces must test whether answer keys probe state meaning rather than wording; consistency among these documents is not empirical evidence.
