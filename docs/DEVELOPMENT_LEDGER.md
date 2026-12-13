# Development ledger

## 2026-12-13 — 011 source identity and handoff

Branch `cloud/etps-run-provenance-011` starts at #49 head `c758175`.
Codex reproduced the lack of producer identification across a changed
source tree. The kit and checkout now share one normalized application
inventory. Independent review caught foreign-checkout imports in the
builder. Tests cover that mismatch, source changes, CRLF normalization,
older journals, identity consistency and recovery preserving the producer.

Windows CI detected a mismatch between the unresolved temporary directory
in the line-ending test and the resolved production root. The test now
uses the same root convention. The redirect check and kit bytes are
unchanged. A clean build with Python 3.13.5 and SQLite 3.46.1 also matched
the archive and recovered the 3.12 report while flagging both runtime
differences.

All 714 local tests passed. Two Python 3.12.14 builds matched ZIP SHA-256
`929c2f2fd87ccf0f3b607026db9c4107393b85e4fc9b85af14bc1107a5e2025a`.
Application source SHA-256 was
`7c72cf35158ccda2530d64eba779dadfd3a14292f0ffcb36d843e096ec3da069`.
An isolated Cloud run verified nine slots out of twelve in 662,299,199 ns.
The exact report recovered byte for byte, and the 009 run rechecked
with unavailable source attribution. These timings include checkpoint
overhead and cannot be compared to earlier windows as a speedup.
See [the decision register](DEVELOPMENT_BACKLOG.md) before resuming.

## 2026-12-13 — 010 choice payload isolation

Branch `cloud/etps-choice-isolation-010` starts at #48 head `76e02a7`.
Codex reproduced the loss of failed-task time before repair and added
[controller and recorder tests](../tests/test_choice_isolation.py).
Independent review exercised 1,008 combinations of outcomes, opportunity
designs, answers and forecasts. All non-C report fields matched the valid
control in that check. The calibration example also shows that pooled
zero error can hide label-conditional errors.

## 2026-12-13 — 009 portable development kit

Branch `cloud/etps-offline-kit-009` starts at #47 head `f90dd48`.
Codex implemented a deterministic ZIP builder with a fixed source list,
isolated launcher, preflight and [operator guide](applications/KIT.md).
Independent review prompted checks for executable availability, non-POSIX
path handling and Windows redirects. Two local builds on Python 3.12.14
matched SHA-256 `9dee442ae8a616259cc200c44bad950a8d4e66d57788c06fdff16b71305cc002`.
Only the 009 source tree has this expected development digest. The
relocated preview reproduced its own complete report after recovery.
No release was uploaded or installed.

## 2026-12-13 — 008 offline telemetry compatibility

Branch `cloud/etps-telemetry-008` starts at #46 head `2f76a62`. Codex
added [shared importer checks](instrumentation/README.md#final-response-checks)
and cross-importer regressions. The original cases failed before repair.
Independent review caught error-counter loss and a legacy text fallback
accepting tagged chat completions. Both now have regression coverage.
Run `python -B -m unittest discover -s tests -p test_offline_response_boundaries.py`.
All eight cases and the existing instrumentation suite passed. Inputs
were disposable records. No live requests, private records or changes
to the accepted bridge contract were involved.

## 2026-12-13 — 007 dense recovery validation

Branch `cloud/etps-graph-007` starts at #45 head `0bdfc16`. Codex optimized
graph searches and added an independent closure oracle and a bounded
[scaling probe](RECOVERY_GRAPH.md). Review found zero mismatches across
5,000 generated old/new comparisons. All 695 local tests passed. Legacy duplicate output can still be
quadratic. No scoring, admission or persistence semantics changed.

## 2026-12-13 — 006 application recovery

Cloud branch `cloud/etps-run-recovery-006` starts at PR #44 head
`664fbe79bc29c20b91b13c4d523d553d006d7dbd`. Codex added a chained
task journal, offline check and recovery into fresh directories. Review
reproduced false credit after relabeling a failed process, export loss,
unverified output extraction and cleanup errors. Regression coverage
includes inconsistent receipts with recomputed hashes, failed rendering
and late I/O errors. The local suite passed 691 tests and the final
application checks passed with and without the approved CAD executable.
See [recovery](applications/README.md#check-and-recover-new-runs) and
[the prioritized backlog](DEVELOPMENT_BACKLOG.md). No historical
observation or accepted measurement changed.

## 2026-12-13 — Assignment 005

Cloud branch `cloud/etps-applications-005` starts at PR #43 head
`3c7377fb94dfaad570f7f4c1ac0890fda67b3233`. Commit `c753164` adds
the application harness, storage and telemetry adapters, local report,
[observations](applications/observations.json), [geometry](applications/pair.stl)
and [separate smoke receipt](applications/nyx-smoke.json). Codex wrote
the exposed development fixtures and implementation. Independent review
prompted tests for inflated units, mismatched revisions, lost evidence,
malformed final responses and missing receipt hashes.

Cloud Linux Python 3.12.14 passed 682 tests, including 22 new tests.
OpenSCAD 2021.01 rendered both modular pairs. A temporary Python 3.14.2
runtime ran the optional pinned ProjectNyx client against a disposable
store. No Nyx source changed. See the [guide](applications/README.md)
for reproduction, limitations, affiliation, later authorization procedures
and consolidated decisions. No private histories, protected inputs,
live models, personal device deployment or accepted contract changes.

## 2026-12-13 — Assignment 004

Cloud branch `cloud/etps-operations-004` starts at the PR #42 head
`1c263a1611f7e482d66af633cbe06c26e6f9c614`. Commit `84479e3` adds
the operational controller, mock adapters, synthetic workflows, local
exports, [reproducible report](operations/RESULTS.md) and 25 tests.
Codex wrote the implementation and fixtures. Independent code review
identified weaknesses in geometry and source parsing, review timing,
generation denominators, early failure handling and mock record provenance.
The new suite includes regressions for these cases.

The initial Python 3.11 CI run caught a nested quote in the report
heading that required Python 3.12 syntax. Simplifying the expression
preserved the report byte for byte.

Cloud Linux Python 3.12.14 passed all 660 tests. Assignment 001 and 002
reports regenerated unchanged, the Assignment 003 offline demo succeeded
and the Assignment 004 Markdown matched the snapshot. Profiled JSON and
OBJ export succeeded. Host CPU and peak RSS were available for the simulator.
GPU and energy were unavailable. See the [guide](operations/README.md)
for commands, limitations, affiliation and consolidated decisions. No
private histories, protected evaluation materials, live models, deployments
or accepted contract changes were involved.

## 2026-12-12 — Assignment 003

Cloud branch `cloud/etps-instrumentation-003` starts at the verified PR #41
head `22ac139124d447c995f97a39ae3c7c114213872b`. Commit `3abbfa2` adds
the recorder, explicit offline adapters, artifact predicates, disposable
demo and tests. The [guide](instrumentation/README.md) records scope,
reproduction commands and remaining decisions. The [public evidence](instrumentation/pr41.json)
was projected from the GitHub PR and commit-scoped Actions metadata.
The replay timer belongs only to the current local check.

Codex authored the implementation and synthetic observations. Cloud Linux
Python 3.12.14 passed all 635 tests including 23 new methods. No private
session files, protected evaluation inputs, live model evaluations, production
schema changes or historical rescoring were used.

## 2026-12-12 — Assignment 002

Branch `cloud/etps-frameworks-002` starts at the verified PR #40 head
`f2eee461e4f69473a4cc11530f414af4a1802a12`. The draft targets the PR #40
branch to isolate this assignment. Commit `1955a2e` records the [synthetic
protocol](frameworks/PROTOCOL.md). Commit `ee542be` implements V, G and C,
the workflows, [results](frameworks/RESULTS.md) and adversarial tests.
The revised policy adds a rejected draft, human review and automated rerun
to isolate rework when RR is zero. It was added during development after
the first sweep. There was no held-out selection or validation.

Codex developed the synthetic design and implementation. Cloud Linux
Python 3.12.14 passed 25 new tests and 612 total tests. Reproduce with
`python -B -m unittest discover -s tests -v` and
`python -B -m experiments.frameworks`. JSON output adds per-slot detail.
The [maintainer review](frameworks/README.md#consolidated-maintainer-review)
collects decisions. No system was evaluated. Prior contracts, protected
materials, historical measurements and production paths were left alone.

## 2026-12-12 — Foundational measurement repair

Scope is axendo79/eTPS on Cloud branch `cloud/etps-foundational-validation`.
The initial main revision and checkout both resolved to
`c2e43bca780a160677d65d37e79f25ab977b3920`. No earlier standalone development
ledger was present at that revision. Earlier dated work remains in
[status](STATUS.md) and [provenance](v0.2/PROVENANCE.md).

Codex authored the fixtures, analysis and implementation. Parallel read-only
reviews covered methodology, mathematics, scorer behavior and experimental
code. One writer integrated changes. These reviews provide no independent
empirical attestation. Joshua Holliday authors eTPS, develops Nyx and owns
the control arms. Nyx must be allowed to lose. This work is separate from
ProjectNyx development and uses no evaluated-system identity.

| Stage | Record |
|---|---|
| Baseline | Python 3.12.14 on Cloud Linux passed all 567 existing synthetic tests. |
| Objectives | Commit `59f22b9` records [protocol v1](validation/OBJECTIVES.md) before running the paired sweep. The [report](validation/RESULTS.md) includes its LF-normalized SHA-256 and synthetic task digest. |
| Regression | Before repair, four new methods produced one failed admission assertion and five timing subtest errors. Commit `7c1f134` fixes both defects. All four methods passed afterward. |
| Experiments | Commit `27544f3` adds isolated candidates, 16 test methods and deterministic tables. Review caught iterator exhaustion, acceptance type shadowing and rounding risks in development code. Regression coverage includes an iterator, Boolean acceptance and non-dyadic null probabilities. |
| Interpretation | [Assessment](validation/ASSESSMENT.md) derives the failure conditions. [Decision register](validation/DECISIONS.md) separates findings from proposals and collects open choices for one review. |

Cloud verification passed **587 of 587** tests on Python 3.12.14, including
all 20 new test methods. The generated tables matched byte for byte on Linux.
Local Markdown link targets and whitespace checks passed. Other platforms
and Python versions were not run locally.

### Reproduction from repository root

```sh
python -B -m unittest discover -s tests -p test_measurement_boundaries.py -v
python -B -m unittest discover -s tests -p test_foundational_validation.py -v
python -B -m experiments.validation | diff -u docs/validation/RESULTS.md -
python -B -m unittest discover -s tests -v
git diff --check c2e43bca780a160677d65d37e79f25ab977b3920
```

The repository suite uses synthetic inputs and ephemeral test servers.
The development sweep uses only in-memory records. No protected Run 11
materials, private corpora, evaluation keys, sealed manifests or operational
model environments were used. No live models, deployments, local system
changes, accepted contract replacements or historical rescoring. No treatment
was evaluated. The public authorization covers commits and a draft PR only.
