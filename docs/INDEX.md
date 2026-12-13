# eTPS document index

## Current operative documents

- [Portable kit](applications/KIT.md) covers preflight, offline execution, verification and recovery from a trusted ZIP.
- [Recovery graph validation](RECOVERY_GRAPH.md) records the equivalence argument, memory measurements and remaining limits.
- [Readiness backlog and decision register](DEVELOPMENT_BACKLOG.md) tracks the current development stack and review gates.
- [Assignment 005 applications](applications/README.md) documents the measured [Cloud run](applications/observations.json), [CAD sample](applications/pair.stl), [Nyx interoperability receipt](applications/nyx-smoke.json) and procedures for future authorized runs.
- [Assignment 004 operations](operations/README.md) covers concurrent plans, independent verification, mock memory services, scoped telemetry and the [synthetic report](operations/RESULTS.md).
- [Assignment 003 instrumentation](instrumentation/README.md) documents event capture, offline evidence imports, verification and the [public PR #41 snapshot](instrumentation/pr41.json).
- [Assignment 002 frameworks](frameworks/README.md), [synthetic protocol](frameworks/PROTOCOL.md) and [comparative measurements](frameworks/RESULTS.md) document isolated development candidates.
- [Foundational reassessment](validation/ASSESSMENT.md), [synthetic measurements](validation/RESULTS.md) and [decision register](validation/DECISIONS.md) cover the interpretation limits of RR and experimental eTPS.
- [Development ledger](DEVELOPMENT_LEDGER.md) records the Cloud validation changes and reproduction steps.
- [Contributor instructions](../AGENTS.md): current implementation context and required working rules for repository agents.
- [Measurement contract, draft 4](v0.2/MEASUREMENT_CONTRACT.md): adopted byte accounting and experimental measurement policy; unimplemented requirements remain requirements.
- [STATUS](STATUS.md): implementation and evidence state. Read dated appendices chronologically; old session statements such as "no commits" and ZIP delivery are historical, not the current repository state.
- [Offline runner](v0.2/OFFLINE_RUNNER.md): actual supported offline inputs, replay behavior and limitations.
- [Corpus intake](v0.2/CORPUS_INTAKE.md): blocked original-workload intake and unset decisions; no replacement corpus is implied.
- [Authoring pipeline](v0.2/README.md): neutral brief, strict authoring format, mapper, within-plan aggregation, reviewed freeze and isolated-session runbook; tooling and SYNTHETIC fixtures only.
- [BRIEF_V2](v0.2/AUTHORING_BRIEF_V2.md): current neutral authoring rules, explicit answer forms, pinned IDs and conversation/context hygiene.
- [Normalized diagnostic score](v0.2/NORMALIZED_SCORE.md): paired strict/normalized answer reports; strict acceptance remains authoritative.
- [Brief-v2 handoff](v0.2/brief-v2-run.md): local test-first evidence, commits and STUCK-DECISION items.
- [PROVENANCE](v0.2/PROVENANCE.md): authorship, authorization and explicit superseding decisions.
- [Engineering/security audit, 2026-09-29](ENGINEERING_SECURITY_AUDIT_2026-09-29.md): preserved findings at the audited revision, not a claim that all findings remain open.
- [Correctness repair handoff](V02_CORRECTNESS_REPAIR_2026-09-29.md): scope and evidence for the earlier bounded repairs. Later dated status/provenance sections record subsequent work.
- [Hardening handoff](V02_HARDENING_2026-09-29.md): resource, identity, reporting and documentation changes, with the stopped V08 conflict and current test/probe output.
- [Legacy v0.1 status](V0.1_STATUS.md): isolation and non-maintenance policy; not operative v0.2 measurement rules.

## Historical or superseded in part

- [Authoring brief v1](v0.2/AUTHORING_BRIEF.md): historical, byte-unchanged; still accepted for frozen releases.
- [CLAUSE_REVIEW](v0.2/CLAUSE_REVIEW.md): draft-2/draft-3 analysis. Token-boundary requirements are superseded by draft 4's primary UTF-8 byte accounting; historical paper cases are not new corpus tasks.
- [ACCEPTANCE_TIMING_REVIEW](v0.2/ACCEPTANCE_TIMING_REVIEW.md): historical proposed acceptance/timing gates. Use the current contract and runner documentation to distinguish adopted policy from implemented checks.
- [COUNTEREXAMPLES](v0.2/COUNTEREXAMPLES.md): retains historical rows and revisions. Old token-based rows cannot be relabeled as byte measurements or empirical results.
- [v0.1 history](history/v0.1/README.md): archived formula, workflow and public-service proposals; not current implementation guarantees.

## Retained raw evidence

The [audit script](audit_2026_09_29_probes.py) stays at its current path because
its repository-root calculation depends on this directory. Its `--inventory`
mode reads every tracked file returned by `git ls-files -z` to verify UTF-8,
including all raw artifacts below. These files therefore remain at their existing
paths under the rule to retain files read or written by scripts, tests or workflows;
existing handoff links remain valid.

- [audit_2026_09_29_results.jsonl](audit_2026_09_29_results.jsonl)
- [v02_hardening_audit_output.jsonl](v02_hardening_audit_output.jsonl)
- [v02_hardening_test_output.txt](v02_hardening_test_output.txt)
- [v02_perf_correctness_W5_conflict.txt](v02_perf_correctness_W5_conflict.txt)
- [v02_perf_correctness_bench_after.txt](v02_perf_correctness_bench_after.txt)
- [v02_perf_correctness_bench_before.txt](v02_perf_correctness_bench_before.txt)
- [v02_perf_correctness_compatibility.txt](v02_perf_correctness_compatibility.txt)
- [v02_perf_correctness_tests_W1.txt](v02_perf_correctness_tests_W1.txt)
- [v02_perf_correctness_tests_W2.txt](v02_perf_correctness_tests_W2.txt)
- [v02_perf_correctness_tests_W3.txt](v02_perf_correctness_tests_W3.txt)
- [v02_perf_correctness_tests_W4.txt](v02_perf_correctness_tests_W4.txt)
- [v02_perf_correctness_tests_W5.txt](v02_perf_correctness_tests_W5.txt)
- [v02_perf_correctness_tests_W6.txt](v02_perf_correctness_tests_W6.txt)
- [v02_perf_correctness_tests_W7.txt](v02_perf_correctness_tests_W7.txt)
- [v02_perf_correctness_tests_W8.txt](v02_perf_correctness_tests_W8.txt)
- [v02_perf_correctness_tests_before.txt](v02_perf_correctness_tests_before.txt)
- [v02_repair_audit_output.jsonl](v02_repair_audit_output.jsonl)
- [v02_repair_test_output.txt](v02_repair_test_output.txt)

No document or synthetic test here establishes benchmark validity, supplies the missing original corpus, or authorizes live model execution.
