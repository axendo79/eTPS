"""Offline projections. No source text, commands, reasoning or identifiers in session reports."""
from datetime import datetime, timedelta
from fractions import Fraction

from .evidence import derived, digest, identifier, missing, natural, observed, require

MICROSECOND = timedelta(microseconds=1)


def timestamp(value):
    require(isinstance(value, str), "missing_timestamp")
    dt = datetime.fromisoformat(value)
    require(dt.utcoffset() is not None, "ambiguous_clock")
    return dt


def codex(records, *, authorized=False):
    """Selected Codex rollout JSONL events. A turn is never silently promoted to a task."""
    require(authorized is True, "session_permission_required")
    sessions, active, turns, snapshots = set(), None, [], []
    compacted = messages = skipped = requests = 0
    previous = None
    for record in records:
        now = timestamp(record["timestamp"])
        require(previous is None or now >= previous, "session_clock_regressed")
        previous = now
        kind, payload = record["type"], record.get("payload")
        require(isinstance(payload, dict), "unsupported_payload")
        if kind == "session_meta":
            require(active is None, "session_changed_during_turn")
            sessions.add(identifier(payload["id"]))
        elif kind == "compacted":
            compacted += 1
        elif kind == "event_msg":
            event = payload["type"]
            if event in ("task_started", "turn_started"):
                require(active is None, "overlapping_turns")
                active = (now, payload.get("turn_id"))
            elif event in ("task_complete", "turn_complete", "turn_aborted"):
                require(active is not None, "orphan_turn_end")
                start, key = active
                if key is not None and payload.get("turn_id") is not None:
                    require(key == payload["turn_id"], "turn_mismatch")
                turns.append({"outcome": event, "duration_us": (now - start) // MICROSECOND})
                active = None
            elif event == "user_message":
                messages += 1
            elif event in ("exec_approval_request", "apply_patch_approval_request"):
                requests += 1
            elif event == "token_count":
                info = payload.get("info")
                if info is None:
                    skipped += 1
                    continue
                require(isinstance(info, dict), "bad_usage")
                usage = info.get("total_token_usage")
                if not isinstance(usage, dict):
                    skipped += 1
                    continue
                values = {k: usage[k] for k in ("input_tokens", "cached_input_tokens", "output_tokens",
                                                "reasoning_output_tokens", "total_tokens") if k in usage}
                require(all(natural(v) for v in values.values()), "bad_usage")
                if values:
                    snapshots.append(values)
                else:
                    skipped += 1
            else:
                skipped += 1
        else:
            skipped += 1
    require(previous is not None, "empty_session")
    return {
        "turns": derived(turns, "paired Codex task_started and terminal event timestamps"),
        "open_turn": derived(active is not None, "unmatched task_started"),
        "session_ids_seen": derived(len(sessions), "distinct session_meta IDs"),
        "compaction_records": derived(compacted, "compacted records only"),
        "user_messages": derived(messages, "user_message records"),
        "approval_request_records": derived(requests, "explicit request records"),
        "last_usage_snapshot": observed(snapshots[-1], "token_count.info.total_token_usage")
        if snapshots else missing("no_usage_snapshot"),
        "unprojected_records": derived(skipped, "unsupported or unused records"),
        "task_elapsed_ms": missing("turns_do_not_define_task_scope"),
        "corrections": missing("message_intent_unknown"),
        "autonomy": missing("human_coverage_unknown"),
    }


def github(bundle):
    """Accept a REST pull request or connector projection and optional workflow evidence."""
    pr = bundle["pull_request"]
    repo = identifier(bundle["repository"])
    if "head" in pr:
        head = pr["head"]
        commit, origin = head["sha"], head["repo"]["full_name"]
    else:
        commit, origin = pr["head_sha"], pr["head_repo_full_name"]
    digest(commit, 40)
    require(repo == origin, "unsupported_fork_or_mismatched_repository")
    out = {"head_sha": observed(commit, "GitHub pull request head"),
           "task_elapsed_ms": missing("repository_activity_only"),
           "human_interventions": missing("repository_activity_only")}
    for key in ("number", "commits", "changed_files", "additions", "deletions"):
        require(key not in pr or natural(pr[key]), "bad_pr_counter")
        out[key] = observed(pr.get(key), "pull_request." + key)
    if "created_at" in pr:
        timestamp(pr["created_at"])
        out["opened_at"] = observed(pr["created_at"], "pull_request.created_at")
    run = bundle.get("workflow_run")
    if run is None:
        require("jobs" not in bundle, "unbound_jobs")
        out["ci"] = missing("no_workflow_run")
        return out
    query = bundle.get("workflow_query", {})
    run_sha = run.get("head_sha", query.get("commit_sha"))
    require(run_sha == commit and query.get("commit_sha", commit) == commit, "ci_head_mismatch")
    require(natural(run["id"]), "bad_run_id")
    if "repository" in run:
        require(run["repository"]["full_name"] == repo, "wrong_ci_repository")
    conclusion = run.get("conclusion")
    require(conclusion is None or conclusion in ("success", "failure", "cancelled", "skipped",
            "neutral", "timed_out", "action_required", "stale", "startup_failure"), "bad_ci_status")
    out["run_id"] = observed(run["id"], "workflow_run.id")
    out["ci"] = observed(conclusion, "workflow_run.conclusion")
    if "jobs" in bundle:
        jobs = bundle["jobs"]
        require(all(natural(j["run_id"]) and j["run_id"] == run["id"] and natural(j["id"]) for j in jobs)
                and len({j["id"] for j in jobs}) == len(jobs), "duplicate_or_unbound_jobs")
        out["jobs_seen"] = derived(len(jobs), "supplied job records")
        out["jobs_succeeded"] = derived(sum(j.get("conclusion") == "success" for j in jobs),
                                        "supplied job conclusions")
    return out


def completion_usage(response, *, legacy_text=False):
    """Validate final choices before accepting optional usage. Discard response text."""
    if "error" not in response:
        choices = response.get("choices")
        require(response.get("object") != "chat.completion.chunk" and type(choices) is list
                and choices, "not_a_final_completion")
        text = (legacy_text and response.get("object") in (None, "text_completion")
                and all(type(c) is dict and "message" not in c and type(c.get("text")) is str for c in choices))
        require(text or response.get("object") != "text_completion", "wrong_completion_shape")
        for choice in choices:
            require(type(choice) is dict and "delta" not in choice, "stream_chunk")
            require(text or type(choice.get("message")) is dict, "bad_choice")
            if not text or "finish_reason" in choice:
                reason = choice.get("finish_reason")
                require(type(reason) is str and reason.strip(), "incomplete_choice")
    usage = response.get("usage")
    require(usage is None or type(usage) is dict, "bad_usage")
    return {} if usage is None else usage


def check_ollama(response):
    require(response.get("done") is True, "stream_chunk")
    prompt, decode, total = (response.get(key) for key in
                             ("prompt_eval_duration", "eval_duration", "total_duration"))
    require(all(n is None or natural(n) for n in (prompt, decode, total)), "bad_duration")
    require(total is None or (prompt or 0) + (decode or 0) <= total, "bad_duration")


def local_api(records):
    """One explicitly identified final response per request. Never sum streaming chunks."""
    seen, rows, provider = set(), [], None
    for item in records:
        key = identifier(item["request_id"])
        require(key not in seen, "duplicate_request")
        seen.add(key)
        require(provider is None or item["api"] == provider, "mixed_api_scopes")
        provider = item["api"]
        response = item["response"]
        require(isinstance(response, dict), "bad_response")
        if provider == "ollama":
            if "error" not in response:
                check_ollama(response)
            values = (response.get("prompt_eval_count"), response.get("eval_count"),
                      response.get("eval_duration"), response.get("total_duration"))
        elif provider == "openai-compatible":
            usage = completion_usage(response, legacy_text=True)
            values = (usage.get("prompt_tokens"), usage.get("completion_tokens"), None, None)
        else:
            raise ValueError("unsupported_api")
        require(all(v is None or natural(v) for v in values), "bad_api_counter")
        prompt, output, decode, total = values
        if "error" in response:
            # Preserve the error observation without trusting partial generation counters.
            decode = None
        require(decode is None or total is None or decode <= total, "bad_duration")
        rows.append({"input_tokens": prompt, "output_tokens": output, "eval_ns": decode,
                     "server_ns": total, "error_present": "error" in response})
    require(rows, "empty_responses")
    out = {"requests_seen": derived(len(rows), "unique request IDs"),
           "responses": observed(rows, provider + " projected final response fields"),
           "task_elapsed_ms": missing("server_duration_is_not_task_latency")}
    for key in ("input_tokens", "output_tokens", "eval_ns", "server_ns"):
        supplied = [r[key] for r in rows if r[key] is not None]
        out[key + "_coverage"] = derived(len(supplied), "responses with " + key)
        out[key] = (derived(sum(supplied), "sum over supplied responses")
                    if len(supplied) == len(rows) else missing("incomplete_response_fields"))
    tokens, ns = out["output_tokens"]["value"], out["eval_ns"]["value"]
    out["eval_tps"] = (derived(Fraction(tokens * 10**9, ns), "Ollama eval_count / eval_duration")
                       if tokens is not None and ns and all(r["eval_ns"] > 0 for r in rows)
                       else missing("no_complete_matching_eval_intervals"))
    return out


def match_usage(events, records, projection):
    """Only join an explicitly bound, one-to-one set. Never add duplicated totals."""
    calls = [r for r in events if r["type"] == "generation"]
    ids = [r.get("request_id") for r in calls]
    task = events[0]["task"]
    if (not calls or None in ids or len(ids) != len(set(ids)) or len(records) != len(ids)
            or any(r.get("task") != task for r in records)
            or set(ids) != {r["request_id"] for r in records}):
        return missing("no_exact_task_and_request_match")
    usage = dict(zip((r["request_id"] for r in records), projection["responses"]["value"], strict=True))
    for call in calls:
        for key in ("input_tokens", "output_tokens"):
            value = usage[call["request_id"]][key]
            if value is not None and key in call:
                require(value == call[key], "conflicting_usage")
    return derived(len(ids), "equal task and request IDs, shared counters agree")
