# Assignment 002 synthetic protocol v1

Codex development design based on PR #40 at
`f2eee461e4f69473a4cc11530f414af4a1802a12`. All clocks, people, requests,
artifacts and response policies are simulated. This defines no production gate.

- Use four serial slots for each workflow, with the correct option rotating
  through four positions. Compare only identical task, slot and budget designs.
  Never pool across workflows. The profiles are a software fix and a research
  synthesis after context compaction, plus persistent preferences and a
  resumable job across session boundaries.
- Establish a fact and test it before the boundary. Ask again without recap.
  Exactly one authorized re-supply and retry follows a post-boundary miss.
  Check both answers and a separate delivered artifact. Report paired state
  transitions, retry recovery and all costs, including failed tasks.
- Use the existing byte scorer for scheduled inputs and linked corrective
  spans. Keep per-call context inclusive of retrieval tokens. Time in human
  intervention, retrieval and rework can overlap. Count wall time once.
  Include boundary processing, handoff and finalization in task latency.
- For G require a correct final, accepted terminal, correct action evidence
  and at most 12 seconds per task. Use the sum of serial elapsed times,
  including failures. Suppress rates for incomplete evidence. No imputation.
- For C use the first post-boundary opportunity per slot. A uniform blind
  choice has hit probability 1/4. Log explicit deferrals separately. Evaluate
  top-label confidence in four equal-width bins and report selective risk
  at minimum confidences 0, 1/2, 3/4 and 1. Do not infer confidence from actions.
- Compare direct, redundant retrieval, effective retrieval, blind, defer,
  selective and fast erroneous policies. Include at least one valid tie and a
  strict regression when extra retrieval does no useful work. Compare TPS,
  acceptance, first hits, bytes, intervention, latency and verified completions.
  Check tradeoffs directly without a combined score or winner from missing data.

Falsify the implementation if dropping a slot improves a complete rate,
duplicating a completion earns credit, a failed proof earns a unit, overlapping
durations inflate elapsed time, abstention erases an opportunity, relabeling an
arm changes a measurement, or recovery erases a first miss. Challenge the
interpretation if fast failures, false claims or selective policies can improve
a single baseline while reducing verified work or coverage.
