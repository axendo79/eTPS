# Decision register and candidate measurement contracts

**For one maintainer review.** These are Codex proposals. The existing
[measurement contract](../v0.2/MEASUREMENT_CONTRACT.md), primary TPS and RR,
experimental index, terminal policy, storage and historical results retain
their present status. [Derivations](ASSESSMENT.md) and [executed development
fixtures](RESULTS.md) support the distinctions below.

## Evidence and disposition

| ID | Class | Finding | Disposition |
|---|---|---|---|
| D1 | Demonstrated implementation defect | A nonterminal named `$trial_end` can suppress active obligations while the final interval still appears to end at termination. | Reject the collision on new admission. Preserve historical arithmetic with a visible finding. |
| D2 | Demonstrated implementation defect | An explicitly malformed decode timing container leaks an AttributeError. | Raise InvalidRecord with event path. Missing measurements remain unavailable. |
| D3 | Demonstrated interpretation failure | A+0 versus AB+0 reverses both external criteria. Equal index values can also hide a fourfold difference in wall time. | Reject a universal productivity ranking. Keep the conditional legacy reporting meaning of v0.2 E. |
| D4 | Demonstrated interpretation failure | Length, formatting and Unicode form affect RR at constant stipulated semantics. | Keep the physical byte definition. Reject semantic invariance and unqualified comparisons across scripts. |
| D5 | Conditional mathematical result | Deterministic RR is redundant given the complete outcome path and design. Equal hit counts need not determine RR. | Show outcomes and resource quantities. Do not count RR as independent evidence of memory. |
| D6 | Demonstrated policy effect | Blind guesses earn hits and save recovery under symmetric retry rules. Abstention can avoid negative excess credit. | Require an explicit null and coverage before interpreting excess hits. Never infer honesty from a string. |
| L1 | Trust boundary | A graph can label an incorrect final as success. Synthetic clocks and supplied labels have no independent authenticity. | Review terminal semantics, budgets, exposure and action evidence before interpreting any completion. |
| L2 | Identification limit | Correct output can reflect inference, priors, retrieval, recaps or chance. No person performed the scripted reconstruction. | No claim about latent memory, user effort, system superiority or calibration on real tasks. |
| H1 | Untested hypothesis | Scripted R or recovery events may predict human re-entry effort on a particular workload. | Compare against observed labor and simple outcome baselines on independently collected data. |
| H2 | Untested hypothesis | A restricted E ordering may transfer within a narrowly fixed service regime. | Require a prospective domain, objectives and margins. The present reversals rule out universal agreement. |

### Compatibility of the bounded repairs

The [regressions](../../tests/test_measurement_boundaries.py) cover admission,
replay and decode timing. The collision check applies only when an obligation
uses the sentinel and a nonterminal has that ID. A real terminal is harmless.
Direct `score()` serves replay, so it still exposes the original numbers with
`trial_end_collision` in `authoring_findings`. Quarantine such a comparison.
Rename the node in a new version and rerun all arms before using it. No
historical artifact was searched for affected cases. For decode-v1, omit
missing timing or use an object with absent or null `decode_generation`.
Explicit non-object timing is malformed. No table migration or score
conversion is involved. Source hashes change as expected.

## Candidate V — component report

Keep the existing scorer as an observation layer. For one frozen task design
and arm report the following jointly, without a scalar ranking rule.

- Report planned, attempted, valid, complete-exposure, failed, accepted and
  unavailable counts, individual reasons, first tested hits and denominators,
  final mandatory hits and denominators, and attempts. Report how many
  obligations never reached a first probe. Separate recap-assisted observations.
- Report matched generation counts and durations and their ratio, R, I, RR,
  whole recovery-message bytes, linked re-supply events and obligations.
  For a semantic count, freeze the unit and granularity first. Splitting a
  fact into two can double its count. No count identifies subjective effort.
- Report serial task latencies, completion latency conditional on acceptance,
  total time and total new input bytes per accepted task, including failures.
  Keep retrieval, retries, prefill and persistence visible without adding
  overlapping time twice. Missing telemetry stays unavailable. Zero accepted
  makes both per-acceptance costs undefined.
- Prefer a point only on explicitly selected objectives with full comparable
  exposure, no deterioration on any selected objective and at least one strict
  improvement. Otherwise retain the tradeoff or tie. State all quality and
  budget constraints in advance. No comparison from incomplete evidence.

The [fixture report](RESULTS.md) implements the core synthetic columns.
Production exposure tracking, human time, retrieval and cost telemetry
would require reviewed instrumentation. No new report schema is installed.

## Candidate G — independently verified serial goodput

The isolated [serial_work](../../experiments/candidates.py) takes one frozen
task design, a planned count and pairs of scorer observations and external
verdicts. For every valid attempted task let u = 1 only if both the accepted
flag and a separate final correctness, action and budget check pass.
Report sum(u) / sum(T) in completed tasks per second with V. Include all
failures and retries once. Zero observed completions gives zero at positive
observed duration. Missing trials, invalid measurements, unknown verdicts,
or absent or nonpositive trial durations make this rate unavailable.
Missing generation telemetry need not hide actually observed wall time.

The fixture checks two final values, at most four calls and at most twelve
seconds independently of terminal labels. Its stipulated truth and scorer
use the same synthetic state, so this does not validate the truth source.
The caller must establish a common complete schedule, non-overlap and
clock boundaries. Heterogeneous task values, concurrent serving, censored
deadlines and differing load require separate designs. Fast abandonment
can raise a rate, so require the fixed workload, acceptance and failure
distribution beside it. Do not optimize this rate as a sole objective.

## Candidate C — chance and selective response diagnostics

For each predeclared finite opportunity i, specify a blind null hit
probability qᵢ < 1, answer indicator aᵢ and hit yᵢ. Use `choice_diagnostics`
only with an identified null and complete observations.

```text
coverage = sum(aᵢ) / n
risk = sum[aᵢ(1−yᵢ)] / sum(aᵢ)
excess = sum[aᵢ(yᵢ−qᵢ)] / sum(1−qᵢ)
```

Empty denominators are unavailable. A declared deferral contributes zero
residual and stays in the fixed opportunity denominator. A missing trial
is not a deferral. Treat malformed answers and timeouts under a frozen rule,
never by selectively dropping them. Negative excess is allowed. A perfectly
correct answering policy reaches one. Under the stated null, if conditional
hit probability when answering equals qᵢ, each expected residual is zero.
For independent guesses with fixed answer indicators, variance of the sum
is sum[aᵢqᵢ(1−qᵢ)]. Shared context or adaptive selection can invalidate this
calculation. The diagnostic is not a proper elicitation rule or identified
fraction remembered. A selective system can avoid unfavorable residuals.

Uniform k-choice guesses use 1/k. Under independent but biased choices use
the dot product of target and guess frequencies in the appropriate stratum.
The test with a 3:1 split and a constant majority answer gives excess 1/2
under a mistaken uniform null and zero under the matched null. For structured
answers, inferable facts or multiple valid spellings, freeze a feasible null
policy or withhold excess. A no-memory system may have useful priors.

If probability forecasts are elicited separately, report multiclass Brier
loss and reliability by prespecified confidence bins with counts. A uniform
forecast incurs 1−1/k and an independent random one-hot prediction averages
twice that loss. The latter is the stipulated guessing policy in the table.
A guess accompanied by uniform confidence has the same loss as deferring
with uniform confidence. No confidence is inferred from abstention. For
decision utility predeclare costs of error, delay and deferral. Do not use
C to change accepted work or retrospectively alter answer rules.

## Consolidated maintainer review

| Decision | Recommendation | Evidence required before promotion |
|---|---|---|
| Role of E and RR | Make V the default interpretation. Retain RR as a byte share and consider retiring E from headline reports. | Any narrower E claim needs a frozen objective and domain with disclosed reversals against simpler baselines. |
| Unit and resource tradeoffs | Pilot G only for equal-value serial tasks. Keep both §10 costs and quality constraints. | Approve workload mix, service budget, independent action checks, clocks and a rule for timeouts and incomplete exposure. |
| Null, uncertainty and deferral | Keep C diagnostic for enumerated choices only. | Approve task-specific blind policies, opportunity denominators, action losses and confidence collection before use. |
| Independent validation and architecture | Keep the experiments outside the runner and replay schema. | Approve independent custodians and reviewers, exposure controls, prospective report versioning and both-arm reruns for changed protocols. |

For a later authorized study, freeze objective hashes, comparisons, baseline
predictors, equivalence margins, sample size and stopping rules before any
held-out access. Randomize paired order, block by task and session, and
retain missing and failed slots. Compare time and input predictions from
TPS alone, success counts, full outcomes, R and RR against separately
observed outcomes. For H1 collect actual user re-entry time and corrections
under controlled scripts. Use held-out error and paired differences with
intervals resampling independent sessions, never individual probes from a
shared session. Disclose per-pair orders and uncertainty, reject a universal
claim on any sound counterexample, and withhold a narrower predictive claim
unless it meets its frozen margin over baselines. Follow existing custody,
freeze and attestation gates. No such study was performed or authorized here.
