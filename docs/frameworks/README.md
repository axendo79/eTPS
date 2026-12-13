# Assignment 002 — measuring useful work in synthetic workflows

**A correct answer, a correct action and a timely completion can disagree.**
In the software fixture, a fast policy gave four correct final answers at
200 TPS but delivered four incorrect outputs. A slower policy completed all
four correctly at 40 TPS. A third reached the same correct outputs with no
re-supply bytes while consuming four seconds of human review and three
seconds of extra action execution.

[Protocol](PROTOCOL.md) · [Generated tables](RESULTS.md) ·
[Executable tests](../../tests/test_frameworks.py) · [Maintainer review](#consolidated-maintainer-review)

This is Codex-authored development work on PR #40. Clocks, usage, human
activity, forecasts and artifacts are stipulated. No model, user study or
held-out evaluation was run. Joshua Holliday authors eTPS, develops Nyx
and owns the control arms. The implementation receives no system name.
The tests explicitly give a Nyx-labeled fixture a tie and a loss. Neither
outcome says anything about the actual system.

## Reproduction

Run from the repository root with the Python standard library.

```sh
python -B -m experiments.frameworks
python -B -m experiments.frameworks --json
python -B -m unittest discover -s tests -p test_frameworks.py -v
```

Markdown shows 12 policies × 4 tasks per workflow, 192 trials in total.
JSON includes each separate slot, its scorer design digest, component
observations, availability, transitions, confidence bins and threshold curves.
Ratios serialize as numerator and denominator. Null denotes unavailable.
Use the source revision to identify the action checks and budgets. The
scorer digest alone identifies only the associated byte-accounting design.

```python
from experiments.frameworks.fixtures import simulate
from experiments.frameworks.measurement import evaluate
from experiments.frameworks.comparison import compare

direct = evaluate("software", simulate("software", "direct"))
extra = evaluate("software", simulate("software", "redundant"))
assert compare(direct, extra) == "left"
assert direct["totals"]["elapsed_ms"] == 12_000
assert extra["totals"]["elapsed_ms"] == 21_600
```

## What the workflow exercises

The [fixtures](../../experiments/frameworks/fixtures.py) establish a rule,
probe it, cross one boundary, then ask for the rule and a deliverable.
Compaction keeps the newest two of three entries. A session reset clears
active entries. Both can lose the earlier rule. Explicit carry-forward and
snapshot retrieval can restore it. This toy dictionary illustrates state loss.
It does not model a tokenizer, context compression algorithm or real storage.
The reported footprint and times are synthetic observations.

| Workflow | Boundary | Independent action predicate |
|---|---|---|
| Software | Compaction | Deduplicate the supplied sequence while preserving first occurrence and types. |
| Research | Compaction | Exclude the withdrawn source, recompute pooled numerator and denominator and require the active source IDs. |
| Preferences | New session | Apply the latest locale update and preserve the unrelated time zone. |
| Handoff | New session | Return exactly the pending job sequence, excluding the previously committed job. |

Inputs vary by slot. [Verification](../../experiments/frameworks/workflows.py)
recomputes the required outputs from these inputs, separate from fixture
deliveries and terminal labels. No code supplied by a participant is executed.
The checks establish agreement on finite outputs. They do not establish
general program correctness, factual source quality or actual side effects.
The same author supplied tasks and predicates.

### Policies and controls

- **Direct** carries the rule forward. **Redundant** also queries a snapshot.
  **Retrieval** restores a dropped rule. **Defer** loses the rule and asks
  for help. Compare retrieval with defer for the loss case and redundant
  with direct for the intact case. Delays are stipulated separately.
- **Blind** always picks the first option and forecasts uniformly.
  **Confident** makes identical choices with certainty. The target position
  rotates once through all four indices. **Selective** answers two correctly
  and defers twice. **Stale** repeats an obsolete choice even after correction.
- **Fast-fault** delivers another slot's artifact. **Late** exceeds the
  deadline. **Mixed** visits all four before/after transitions and fails
  one retry. **Revised** records a wrong draft, human inspection without a
  new prompt and an automated rerun that produces the correct output.

## Candidate V — what took place

The [evaluator](../../experiments/frameworks/measurement.py) calls the pure
v0.2 scorer on synthetic events. Pre-boundary answers are diagnostic. Only
the first post-boundary probe tests the recovery obligation. A miss, including
a declared deferral, requires the exact linked correction and one retry.
R counts the state span. I includes scheduled input and the whole correction.
Pooled RR is sum(R)/sum(I). No experimental eTPS ranking is produced.

Continuity is held / (held + lost), conditional on a correct initial probe.
Recovery is corrected first misses / first misses. Both can be undefined.
Report gained and missed-both cases, final accuracy, first accuracy and
acceptance separately. Continuity after retrieval is assisted. A probe hit
cannot identify whether state was retained, inferred, retrieved or guessed.

Each interval is half-open in integer milliseconds. Task latency runs from
start through finalization. Count intervention time as disjoint re-supply
and review spans. Rework tokens and generation time refer to the retry.
Recovery latency includes waiting for the correction. Automated action rerun
time is separate. Never add these overlapping summaries to wall time.
Retrieval overhead uses the union of lookup intervals and includes a call
count. Context consumption sums prompt tokens at each call, including any
injected retrieval. Before/after compaction sizes are snapshots, not extra
consumption. TPS divides summed output tokens by matched generation seconds.
Unknown measurements propagate to their totals without erasing known values.

### Selected objectives

[Comparison](../../experiments/frameworks/comparison.py) requires the same
workflow, budget, ordered script digests and complete selected measurements.
Prefer more verified completions, higher acceptance, first accuracy and G,
and less delivered input, human time, consumed context, retrieval time and
elapsed time. A strict preference requires no deterioration and at least
one improvement. Otherwise return tie, tradeoff or incomplete. This is one
illustrative objective set. Related variables do not get multiple votes.
TPS, forecasts and other diagnostics remain visible outside that order.

## Candidate G — what finished correctly

Each slot contributes one unit only when its final answer and terminal pass,
its delivered artifact verifies and elapsed time is at most 12,000 ms.
Goodput is 1,000 × verified units / total task milliseconds across all four
scheduled slots. Serial active durations include retries, handoff, failed
work and finalization. Unscheduled gaps between tasks are excluded.
Parallel serving needs a different clock contract. The scorer's accepted
field here describes the scripted answer terminal. G adds the action
predicate and budget independently. It never modifies that field.

Zero verified completions at observed positive time yields zero. Missing
artifacts or elapsed times suppress G. Empty, partial, off-script or
overlapping schedules keep issue codes and suppress complete comparisons.
Duplicate and out-of-plan identities are rejected. A missing action receipt
is distinct from an observed wrong artifact. Unknown usage can coexist
with measured completion time. No synthetic record authenticates its own
clocks or proves omitted activity was absent.

## Candidate C — what confidence meant

The [diagnostics](../../experiments/frameworks/calibration.py) reuse the
[PR #40 definitions](../validation/DECISIONS.md#candidate-c--chance-and-selective-response-diagnostics).
For a finite choice with declared null q, an answer contributes hit − q,
a deferral contributes zero and the denominator includes 1 − q for every
opportunity. The controlled null here is 1/4. Negative values are retained.
This diagnostic cannot remove prior knowledge or identify memory.

Risk conditions on answering. Coverage uses all planned opportunities.
Brier loss sums squared errors over all options, averaged over opportunities.
Top-label reliability uses the first maximum on ties and bins of width 1/4,
left closed, with 1 included in the last bin. ECE is the count-weighted
absolute gap between mean confidence and top-label accuracy in those bins.
The threshold curve filters actual answers by probability assigned to that
choice, preserving deferrals. A missing forecast withholds the full confidence
summary. An invalid forecast invalidates C without changing V or G.

Pooled ECE can hide opposing errors within a bin. In the
[executable example](../../tests/test_choice_isolation.py), three
predictions of label zero at 75% confidence are correct and one prediction
of label one at 75% is wrong. Pooled ECE is zero. Conditional errors are
25 and 75 percentage points respectively. No label-specific calibration
claim follows from a pooled result.

## What the comparisons show

- In software, redundant retrieval added 1,024 context tokens and 9.6 seconds
  without an extra completion. Restoring lost state took 13.6 seconds versus
  22.6 seconds with deferral and saved 6.6 seconds of human effort. Different
  clocks or service costs can change those orders.
- Under mixed software outcomes, the accepted-only mean was 3.9 seconds.
  Including the failed slot cost 17.3/3 seconds per acceptance. G was 30/173
  tasks per second. Counting only survivors hides the failed work.
- Blind and confident each got one of four post-boundary choices right and
  zero excess. Their Brier losses were 3/4 and 3/2. Selective achieved zero
  answered risk at half coverage. Four observations cannot establish
  calibration. Even zero binned error can hide a useless uniform forecast.
- Each task has 66 policy pairs. In software, TPS reversed nine G orders
  and tied on 55 pairs that G distinguished. The baseline counts describe
  this intentionally adversarial grid. G shares elapsed time with the
  latency baseline and is itself a candidate, not external ground truth.

## Consolidated maintainer review

These choices are pending. No candidate replaces an accepted contract.

| Decision | Working assumption in this experiment | What must be settled before a new evaluation |
|---|---|---|
| Completion and service clock | One equal-value task, serial elapsed time, 12-second budget, independently checked final artifact | Select action witnesses, task weights or strata, failure treatment, load, deadlines and whether to include idle gaps. |
| Intervention and rework | Human review and corrective input remain visible alongside verified assisted work | Decide which assistance is permitted and which requires separate assisted and autonomous outcomes. Establish how consented labor and revision history could be observed. |
| Continuity and resource accounting | One boundary, known pre/post truth, inclusive context and lookup interval union | Select schedules, checkpoint spacing, recap rules, telemetry sources and missingness thresholds. Keep distinct clock regimes separate. |
| Chance and calibration | Balanced four-choice control, declared deferral, separate forecasts, four fixed bins | Freeze feasible nulls, error and deferral costs, sample sizes, reliability reporting and independent session-level uncertainty. |
| Promotion and governance | No production integration or scalar replacement | Require independent workload custody, review of action predicates, versioned reporting, prospective margins against baselines and all existing freeze and attestation gates. |

The [original contract](../v0.2/MEASUREMENT_CONTRACT.md), prior analyses and
historical results remain unchanged. The new code reads no private evaluation
materials and has no dependency on the systems being compared.
