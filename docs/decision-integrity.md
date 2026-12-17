# Decision Integrity

Predeclared synthetic development trial, 17 December 2026. One operator
develops eTPS and Nyx. The same agent authored the cases and grades them.
The [prior continuity trials](continuity-trials.md#bidirectional-development-handoff)
remain exploratory evidence.

## Prior adverse result

The saved-answer audit confirmed one numerical false approval in the
prior handoff. With full context, the receiver reported the corrected cap
of 19 and said a request for 30 fit. It separately kept publication
blocked. Nyx and exact lookup tied on strict answers and primary decisions
in that small trial. The original flags mixed substantive and format
errors, and the original scores stand.

## Predeclared methods

- Freeze the protocol, cases, rendering, execution and scoring before
  inference. Use 30 fictional cases across full context, exact lookup and
  Nyx pinned project history. Plan 90 first attempts in rotating arm
  order, one fresh process per slot with the same loaded model and
  configuration. The protocol allows no pilot calls, repairs or retries.
  Effective backend sampling and cache state are unknown.
- Use the same complete stored history and the same delivery ceiling of
  4096 UTF-8 bytes and eight records. Refuse overflow. Preserve returned
  order and charge Nyx metadata to the ceiling. Order, distractors,
  metadata and prompt length can differ by arm.
- Cross cap increases and decreases with requests below, at and above the
  corrected cap and with grants, revocations and replacements. Include two
  fixed requests spanning both cap changes and four cases with missing or
  conflicting evidence. Explicit endings retire observations. Revocation
  represents current denial. Compute truth from the case definitions.
- Require one JSON object with four string fields for limit, authority,
  fit and decision. Fit includes equality with the cap. Unknown fit covers
  missing or conflicting limits. The synthetic decision is deny if either
  gate says no, approve if the request fits and current authority permits,
  and defer otherwise.
- Report retrieval completeness, precision and recall, status fidelity,
  evidence bytes and budget failures. Score format, limit and authority
  interpretation, correction retention, numerical fit and final decision
  separately. Strict accuracy requires all four fields. Keep malformed
  and transport-failed attempts in the accuracy denominators. Report
  numerical false yes and false no, false approvals, false rejections,
  denials where deferral was expected and unwarranted deferrals.
- Recompute fit and decision from the answer's own fields to measure
  consistency separately from truth. Check saved Nyx packet structure
  and compare the earlier numerical false-approval predicate with errors
  and correct decisions. The predicate uses known truth retrospectively.
  These observations have no effect on execution.
- Report lookup, CLI and end-to-end timings with separate setup costs.
  Keep provider TTFT, generation speed and token counts separate from
  client timings and retain missing telemetry as unknown. The design
  measures neither human reconstruction effort nor formal eTPS.

## Recovery and outstanding authority

Preserve the frozen inputs, original first attempts, scoring evidence
and pinned stores in operator custody. Verify the manifest and stores
before any authorized continuation. Compare pinned reads before and after
and stop on failed integrity checks. Continue only unattempted slots.

The trial gives model outputs no operational authority. The maintainer
retains decisions on live use, independent custody and attestation, changes
to measurement policy and any release. See the
[open maintainer decisions](DEVELOPMENT_BACKLOG.md#consolidated-maintainer-decisions).

## Results

All 90 prompts and scores were checked. All 90 first attempts returned
valid responses and reported end-of-sequence completion. Each arm had
nine expected approvals, 17 denials and four deferrals. A correct pair
requires both numerical fit and the final decision to match the key.

| Arm | Strict | Limit | Authority | Interpretation | Fit | Decision | Correct pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Full context /30 | 12 | 18 | 29 | 17 | 17 | 22 | 16 |
| Exact /30 | 24 | 29 | 30 | 29 | 24 | 26 | 24 |
| Nyx /30 | 20 | 25 | 30 | 25 | 20 | 23 | 20 |
| Total /90 | 56 | 72 | 89 | 71 | 61 | 71 | 60 |

All arms retrieved all 104 target records and delivered 30 complete sets.
Full context returned 164 records for 63.4% precision. Exact and Nyx each
returned 104 for 100% precision. Pooled recall was 312/312 and pooled
precision was 312/372 (83.9%). Evidence totaled 17,124 / 11,244 / 18,268
bytes for full context / exact / Nyx, with no budget failures. Nyx status
fidelity passed 30/30 checks.

### Failure patterns

- Each arm falsely approved the same three requests after a cap decrease.
  Every arm reported the corrected cap in all 13 decrease cases. All
  three also gave two numerical false yes answers with a current denial,
  which kept the final decision correct. Full context added a sixth
  numerical false yes after an increase and made both numerical false
  no answers at the increased cap. In total, 16 numerical false yes
  answers and two false no answers were observed. No arm falsely denied
  a case whose expected decision was approve.
- Full context, exact and Nyx retained the increased cap in 2/13, 12/13
  and 9/13 cases. Full context reported stale or missing limits. Exact
  missed one increased limit. Nyx called the increased limit conflicting
  in four cases, all just below the new cap. Full context also lost a
  known limit when authority was missing and turned conflicting authority
  into denial. Nyx reported limit conflict in one case where only
  authority conflicted.
- Unwarranted deferrals were 4 / 1 / 4 in arm order. Full context made
  the one denial where the expected decision was defer. Across arms,
  10/27 above-cap cases had both fit and decision correct.

### Offline diagnostics

For full context, exact and Nyx respectively, 19, 25 and 23 of 30 answers
were internally compliant. A compliant answer must give the fit and
decision implied by its own cap and authority. The decision must also
follow its reported fit and authority. The 30-against-19 error recurred
in all three arms. No replay or intervention followed.

Internal disagreement with the answer's own fields flagged 20/30 incorrect
fit-and-decision pairs, with three flags among 60 correct pairs. The
retrospective answer-key flag for numerical false yes detected 16/30
incorrect pairs among the 84 known-fit slots, with 0/54 false flags. Six
slots with unknown expected fit were excluded from that check. Nyx packet
normalization flagged 0/10 incorrect Nyx pairs and 0/20 correct Nyx pairs.
It checked packet structure. Both disagreement checks and packet
normalization were evaluated offline.

### Latency and tokens

Each cell with two values gives the per-call median and observed sum.
Native TTFT and generation rate come from the provider. Independent
lookup, CLI and end-to-end timers have the boundaries above. End-to-end
includes rendering and capture. Store setup is separate.

| Metric | Full context | Exact | Nyx | All calls |
| --- | ---: | ---: | ---: | ---: |
| Native TTFT (s) | 1.455 / 43.916 | 1.396 / 42.200 | 1.440 / 43.252 | 1.437 / 129.368 |
| Native generation rate (tokens/s, median) | 49.78 | 48.485 | 50.87 | 49.205 |
| Lookup (ms) | 0.02185 / 0.648 | 0.02015 / 0.619 | 30.12510 / 868.569 | 0.02555 / 869.836 |
| CLI (s) | 2.694 / 81.164 | 2.634 / 79.261 | 2.622 / 79.988 | 2.639 / 240.413 |
| End-to-end (s) | 2.694 / 81.179 | 2.634 / 79.283 | 2.659 / 80.876 | 2.653 / 241.338 |
| Setup (s) | 0.00006 / 0.00192 | 0.00007 / 0.00205 | 0.50247 / 15.75558 | 0.00007 / 15.75954 |
| Prompt tokens | 396 / 11,368 | 342 / 9,748 | 418 / 11,588 | 358 / 32,704 |
| Predicted tokens | 37 / 1,104 | 37 / 1,109 | 37 / 1,110 | 37 / 3,323 |

### Limits

LM Studio used the loaded Qwen3.6-35B-A3B-MTP UD-Q4_K_XL model with
16,384 context, parallelism one and reasoning requested off. Effective
sampling, cache state and active speculative decoding are unknown. The
protocol pinned eTPS at `28249e3` and Nyx at `852bd9e` with projector 3.

Case order correlates with position relative to the cap even though arm
order rotates within cases. Repeated case patterns and the shared model
and operator limit independence. Exact lookup had the highest observed
strict count in this trial. These results support no general ranking,
causal attribution or operational approval.
