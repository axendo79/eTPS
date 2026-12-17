# eTPS contributor context

Implementation: v0.1 at baseline `ea51ce82e011c7e65bdc43e9d5af923cdcec4897` remains preserved; the experimental v0.2 byte scorer, offline/live/manual runners and SQLite journal are implemented. Local runs 7 and 8 are exploratory calibration only. The state-evolution authoring pipeline merged in PR #25, with the authoring kit (PR #31) and answer contract (PR #30); the next stage is authoring a development corpus per [AUTHORING_RUNBOOK.md](docs/v0.2/AUTHORING_RUNBOOK.md), using a fresh isolated author given only [AUTHORING_BRIEF_V2.md](docs/v0.2/AUTHORING_BRIEF_V2.md). [AUTHORING_BRIEF.md](docs/v0.2/AUTHORING_BRIEF.md) remains frozen historical v1 for frozen releases. Read [README](README.md), [architecture](ARCHITECTURE.md), [status](docs/STATUS.md), [contract](docs/v0.2/MEASUREMENT_CONTRACT.md) and [provenance](docs/v0.2/PROVENANCE.md).

## Required working rules

- Read the current file before changing it; preserve user edits and the historical baseline.
- Executable counterexamples and pure scorer → reviewed workload/criteria/budgets → runner/persistence → calibration → independently attested confirmation.
- RR stays input-based, using character-aligned UTF-8 bytes and benchmark-designated obligations. TPS and RR are primary; eTPS is experimental. Do not restore v0.1's four-factor composition or eScore in v0.2.
- Binary terminal acceptance is separate from first-attempt retention and measurement validity. Retain failed and unavailable trials.
- Scripted recovery requires the linked failure, same active obligation and authorized branch. No treatment-dependent user recaps or private answer-key leakage.
- No model judge or fuzzy matching for the finite deterministic pilot. Unknown user payload and wrong model answer are different outcomes.
- Nyx must be allowed to lose. Disclose profile-author/system affiliation.
- Do not expand website, leaderboard, accounts or SEIT before validity work.
- Do not run legacy endpoint demos as if they were v0.2 validation; no dependencies are needed for document review.
- No commit or push without explicit instruction.

## Existing files

`scorer.py`: old arithmetic; `task_validator.py`: endpoint demo; `logger.py`: SQLite storage; `seit.py`: old companion calculations; `user_profile.py` and `leaderboard.py`: ancillary legacy utilities. Their existence does not imply complete v0.2 behavior. Preserve SQLite/raw-SQL conventions and old constants until versioned implementation work is authorized.

Update documentation with actual behavior and evidence. Model-authored proposals and paper cases must remain labeled. Earlier instructions are preserved under `docs/history/v0.1/`; they do not override the current contract or user directions.

## Recovery for a fresh agent

At 17 December 2026 main c2e43bc is the merged reference. The application
experiments are stacked from #40 through #50 at 28249e3 on
cloud/etps-run-provenance-011. Gate 3 and telemetry proposals #38 and #39
are independent. Verify bases before treating any of these as shipped.

Follow the reading list above and [status](docs/STATUS.md). From a complete
checkout run `python -B -m unittest discover -s tests -v` and
`python -B -m etps_v02.examples`. Synthetic tests need no model endpoint.
Keep legacy arithmetic out of v0.2. Input bytes measure designated
reconstruction while generation rate measures output. Neither establishes
completed work. Keep failed attempts visible.

Next check one synthetic example against its measurement contract and record
first versus terminal results. Isolate the authoring role. The owner must
resolve independent custody, mapping, measurement policy and authorization
for new workloads before any confirmatory use.
Follow the [development backlog](docs/DEVELOPMENT_BACKLOG.md) and review
the [December trials](docs/continuity-trials.md) before interpreting memory results.

## Close every development assignment

Update the current status and recovery notes before closing work. Record
base and development revisions, changes, failed and rejected alternatives
with reasons, checks and skips, dependencies, unresolved risks, owner
decisions and the smallest safe next step. Preserve previous findings.
Separate proposal, authorization, implementation and verification. Exclude
private records and credentials. For read-only tasks provide the update
separately and flag pending documentation. A handoff grants no authority.

## Decision Integrity recovery

Read the [trial methods and recovery](docs/decision-integrity.md) alongside
the December trials. In the earlier full-context handoff, a receiver
reported the corrected cap of 19 and incorrectly said 30 fit. Publication
stayed blocked. Keep the numerical error, format flags and publication
authority distinct. Use the frozen trial evidence for read-only review,
preserve attempted slots, and refer outstanding approvals to the maintainer.
