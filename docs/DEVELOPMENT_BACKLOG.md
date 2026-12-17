# Operational readiness backlog

## Handoff and order

Start from the newest verified draft head. Each successor targets its parent
branch. Never infer adoption or merge permission from successful CI.
Keep a single writer and use independent review on changed behavior.

| Order | Work | Evidence or exit condition | State |
| --- | --- | --- | --- |
| 006 | Recoverable application evidence and replay integrity | Reproduce exit-9 relabeling and interrupted export. Recheck deliveries and failures without running children. | [#45](https://github.com/axendo79/eTPS/pull/45) |
| 007 | Bound dense recovery graph validation work | Preserve all legacy ordered findings and authoring rejections, check equivalence and scaling. | [#46](https://github.com/axendo79/eTPS/pull/46) |
| 008 | Align offline telemetry validation | Both import paths must reject malformed final responses and inconsistent intervals. Preserve legacy text evidence. | [#47](https://github.com/axendo79/eTPS/pull/47) |
| 009 | Reproducible offline release preparation | Exercise from a clean location without installed project packages. Verify contents, doctor output and recovery. | [#48](https://github.com/axendo79/eTPS/pull/48) |
| 010 | Keep optional confidence errors from hiding task failures | Reviewer reproduced two different V/G results from equally invalid forecasts. Preserve structural validation and isolate the payload. | [#49](https://github.com/axendo79/eTPS/pull/49) |
| 011 | Identify the producing source during offline replay | A 009 run checks cleanly after changing journal code. Report the difference without rescoring or invalidating earlier evidence. | [#50](https://github.com/axendo79/eTPS/pull/50) |

## Restart checkpoint

At this checkpoint, draft #50 on `cloud/etps-run-provenance-011` is at
`28249e3`. Its parent draft #49 is recorded at `c758175`.

Resolve the exact head and base from Git, match them to the drafts and check
the five job conclusions. The draft chain is #50 → #49 → #48 → #47 → #46 →
#45 → #44. No parent has been merged by this work. See the
[ledger](DEVELOPMENT_LEDGER.md) for baseline commits and build hashes.

From a trusted checkout run the suite and build to a new file.

```sh
python -B -m unittest discover -s tests -v
python -IBS tools/build_application_kit.py ../etps-kit-011.zip
```

Compare against the saved build digest before extraction. Follow the
[kit instructions](applications/KIT.md) outside the checkout. If evidence
changes, retain the original journal, identify the relevant source revision
and reproduce using disposable records. Keep new adjudication, live
execution and publication decisions below outside the development path.

## Review basis

The starting candidate is [#44](https://github.com/axendo79/eTPS/pull/44)
at `664fbe79bc29c20b91b13c4d523d553d006d7dbd`. All five CI jobs passed.
The initial repository inventory covered the legacy scripts, scorer,
intake, runners and storage, experimental packages, tools, CI, tests,
audits, status, provenance and the [ledger](DEVELOPMENT_LEDGER.md).
There was no tracked GAPS file, no open GitHub issue and no unresolved
inline review thread on #40–44 at intake. The backlog draws on actual
failures and the existing hardening notes. Private, protected or sealed
materials remain outside review.

## Memory comparison

Pending the measurement and bridge decisions below, use the
[operations fixture](../experiments/operations/memory.py) to check one
changed value across a session boundary. Verify record identity and
revision before interpreting the answer. The external adapter supplies
records. A caller that selects the maximum revision has already performed
part of the task. Keep that result separate from unassisted model uptake.

Before a wider trial, fix unseen synthetic cases, repeat counts, evidence
limits, acceptance, allowed recovery and cost boundaries. Compare reset,
full verbatim history, the last two records, exact lookup and Nyx under
the same ceiling. Retain each attempt, including missing measurements.
Separate retrieval hits, evidence sent, first-answer accuracy, correction
retention, eventual success, user resupply, false commitments and false
reminders. Reject a comparison with unequal help or omitted failures.
Require wider context or another pass to justify its added cost against
ordinary recall. Nyx can lose.

Keep [reconstruction obligations](v0.2/MEASUREMENT_CONTRACT.md) separate
from prompt volume. Record lookup time, provider TTFT and generation
rate, and independently timed end-to-end latency with their respective
boundaries. [Offline telemetry](../experiments/applications/telemetry.py)
can project explicit final-response fields. Missing fields stay unknown.
Do not add overlapping intervals or infer user effort from token counts.

## Consolidated maintainer decisions

| Area | Decision that remains open | Current constraint |
| --- | --- | --- |
| Measurement | Ratify any new workload, acceptance, assistance, chance, latency or comparison policy independently of these mechanics. | Existing contracts remain in force. V, G and C are experimental. |
| Custody | Appoint independent authors and reviewers for unseen data, acceptance records and intervention witnesses. Choose retention and attestation. | Development fixtures are public. Journal checks do not authenticate the operator. |
| Memory | Approve bridge mapping and treatment of shared allocations, caches, retries and partial costs. | [#38](https://github.com/axendo79/eTPS/pull/38) and [#39](https://github.com/axendo79/eTPS/pull/39) are separate proposals. No mapping or allocation inferred. |
| Execution | Approve future device-specific tools, telemetry, resource attribution, CAD profiles and model access. | No live inference, private histories, protected inputs or operational deployment. |
| Release | Choose supported distribution, signing custody and review order of the draft stack. | No merge, publication of release assets or production adoption. |

Joshua Holliday authors eTPS and develops Nyx. The same independent
acceptance criteria must permit unfavorable results. See the
[application review](applications/README.md#consolidated-maintainer-review)
and [earlier operational decisions](operations/README.md#consolidated-maintainer-review).

## Synthetic handoff evidence

The [December trials](continuity-trials.md) preserve failed answers and distinguish delivery from uptake. Existing decision gates still apply.

## Decision Integrity follow-up

The [predeclared development trial](decision-integrity.md) addresses the
prior mismatch between a recalled cap and a numerical decision. Review
results by arm, including missing attempts, numerical errors and final
decision errors. Treat the offline checks as diagnostics. Any use in a live
decision path, any measurement-policy change and any confirmatory work
remain owner decisions under the gates above.
