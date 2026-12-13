"""Explicit file imports. Source scopes remain separate even when supplied together."""
from .adapters import codex, github, local_api, match_usage
from .evidence import lines, parse, read, require
from .journal import measure


def collect(*, journal=None, policy=None, artifact=None, codex_export=None,
            authorized_session=False, github_export=None, local_export=None):
    require(not codex_export or authorized_session is True, "session_permission_required")
    require(any((journal, codex_export, github_export, local_export)), "no_input")
    require(not (artifact or policy) or journal, "journal_required")
    require(not artifact or policy, "policy_required")
    report = {"schema": "experimental-workflow-v1"}
    if journal:
        events = lines(read(journal))
        report["task"] = measure(events, policy=parse(read(policy)) if policy else None,
                                 artifact=read(artifact) if artifact else None)
    if codex_export:
        report["codex"] = codex(lines(read(codex_export)), authorized=authorized_session)
    if github_export:
        report["github"] = github(parse(read(github_export)))
    if local_export:
        records = lines(read(local_export))
        report["local_api"] = local_api(records)
        if journal:
            report["matched_requests"] = match_usage(events, records, report["local_api"])
    return report
