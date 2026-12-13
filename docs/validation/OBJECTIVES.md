# Synthetic falsification protocol v1

Codex-authored development design, committed before the comparison sweep.
It deliberately targets suspected failure modes. This is neither a held-out
test nor independent attestation. No system labels, corpus or model inputs.

## Reference outcomes

Use the two separate operational criteria from [draft 4 §10](../v0.2/MEASUREMENT_CONTRACT.md#10-work-sequence-and-release-gates).
Minimize total delivered user bytes and total serial wall seconds, each
divided by accepted completions, including failed attempts in the numerators.
At zero completions both costs are undefined. Independently count a useful
unit only for one accepted task with both final values correct within the
task budget. Maximize these units per total second. Do not convert bytes or
tokens to seconds, weight tasks differently or multiply these outcomes together.
Retain unavailable results. No winner claim from incomplete comparisons.

## Paired domain

One fixed synthetic task, 20 scheduled ASCII bytes establishing A and B.
Each obligation is probed once and gets one retry on failure, with 10
re-supplied bytes for A and 1 for B. Only B has 10 additional framing bytes
outside its span. No scheduled recaps. Both final values must match, up to
four calls in 12 seconds. Vary first misses over {}, {A}, {B}, {A,B},
retry correctly, use 41 generated tokens per one-second call, and repeat
those four cases with 6 seconds of added serial overhead. Add one no-miss
case with 60 tokens per one-second call and 6 seconds of overhead.
All clocks and token counts are stipulated. This is a finite set of nine
points, each a separate one-task scenario, with no empirical sampling weights.

Compare every unordered pair within this task by exact arithmetic. Prefer
higher experimental eTPS, TPS, first retention, final accuracy and useful
units/s, lower RR, re-supply bytes and completion latency. Record both
reference orderings and every reversal individually. A strict reversal refutes
universal order agreement for that objective. A one-sided tie refutes strict
order equivalence. No frequency inference outside this grid.

## Additional falsifiers

- If an extra failure increases the index at fixed TPS while both costs rise,
  reject monotonicity in operational burden. Check plain equal-cost recovery
  as a positive control.
- Holding stipulated meaning, outcomes and elapsed cost fixed, change spelling,
  representation and spacing in separate scripts. Any movement rejects
  semantic invariance. Byte accounting itself must follow the actual payload.
- Compare blind guesses to abstention and exhaustive uniform choice nulls.
  A positive raw retention expectation under independence rejects its
  interpretation as chance-free recall. An adjusted diagnostic must center
  on zero under its declared null. Distinguish confidence from actions.
- Under deterministic recovery, search for variation in RR at identical
  complete outcome paths and design. Compare against conditioning on the
  success count alone. Separate actually observed costs from scripted ones.
- Exercise wrong finals, valid recovery, invalid traces, unavailable telemetry,
  and deliberately defective terminal declarations. Count zero useful units
  for wrong or late completions. Do not impute an index on failed trials.
