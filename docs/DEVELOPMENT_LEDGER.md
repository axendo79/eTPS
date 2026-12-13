# Development ledger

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
