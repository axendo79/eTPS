"""Offline, final-response projections. This module has no network transport."""
from fractions import Fraction
import json
import math
from time import monotonic_ns

from experiments.instrumentation.adapters import codex
from experiments.instrumentation.evidence import (derived, identifier, lines, missing, natural,
                                                   observed, parse, read, require)

ROUTES = {"ollama": "/api/generate", "llama.cpp": "/completion",
          "lm-studio": "/api/v0/chat/completions", "openai-compatible": "/v1/chat/completions"}


def codex_export(path, *, authorized=False):
    require(authorized is True, "session_permission_required")
    return codex(lines(read(path)), authorized=True)


def project(provider, request, response, *, client_ns=None, sample=None):
    """One non-streaming response and optional matched observer record."""
    identifier(request)
    require(provider in ROUTES and isinstance(response, dict) and "error" not in response,
            "bad_response")
    out = {}
    for key in ("prompt_tokens", "output_tokens", "prompt_ns", "generation_ns", "server_ns",
                "reported_tps", "ttft_ns", "context_limit", "allocated_bytes", "vram_bytes",
                "placement", "retrieval_ns", "task_ns", "client_ns"):
        out[key] = missing("no_explicit_field")
    if client_ns is not None:
        require(natural(client_ns), "bad_client_time")
        out["client_ns"] = observed(client_ns, "monotonic client request, including transport")

    def number(data, field, key, scale=1):
        value = data.get(field)
        if value is None:
            return
        source = provider + "." + field
        if scale == 1 and key != "reported_tps":
            require(natural(value), "invalid count or time")
        else:
            require(type(value) in (int, float) and 0 <= value < 10**16 and math.isfinite(value),
                    "invalid duration or rate")
        out[key] = (observed(value, source) if scale == 1 else
                    derived(Fraction(str(value))*scale, source + " converted to ns"))

    if provider == "ollama":
        require(response.get("done") is True, "stream chunk")
        for field, key in (("prompt_eval_count", "prompt_tokens"), ("eval_count", "output_tokens"),
                           ("prompt_eval_duration", "prompt_ns"), ("eval_duration", "generation_ns"),
                           ("total_duration", "server_ns")):
            number(response, field, key)
    elif provider == "llama.cpp":
        require(response.get("stop") is True, "stream chunk")
        times = response.get("timings", {})
        require(type(times) is dict)
        number(times, "prompt_n", "prompt_tokens")
        number(times, "predicted_n", "output_tokens")
        number(times, "prompt_ms", "prompt_ns", 10**6)
        number(times, "predicted_ms", "generation_ns", 10**6)
    else:
        choices = response.get("choices")
        require(response.get("object") != "chat.completion.chunk" and type(choices) is list and choices
                and all(type(c) is dict and type(c.get("message")) is dict and "delta" not in c
                        and type(c.get("finish_reason")) is str and c["finish_reason"] for c in choices), "nonfinal")
        usage = response.get("usage", {})
        require(type(usage) is dict)
        number(usage, "prompt_tokens", "prompt_tokens")
        number(usage, "completion_tokens", "output_tokens")
        if provider == "lm-studio":
            stats = response.get("stats", {})
            require(type(stats) is dict)
            number(stats, "tokens_per_second", "reported_tps")
            number(stats, "time_to_first_token", "ttft_ns", 10**9)
            number(stats, "generation_time", "generation_ns", 10**9)
    total = out["server_ns"]["value"]
    if total is not None:
        require(sum(out[k]["value"] or 0 for k in ("prompt_ns", "generation_ns")) <= total,
                "inconsistent server duration")
    if sample is not None:
        require(sample.get("request_id") == request and sample.get("provider") == provider,
                "foreign observer")
        for key in ("allocated_bytes", "vram_bytes", "retrieval_ns", "task_ns", "context_limit"):
            if key in sample:
                require(natural(sample[key]), "bad observer field")
                out[key] = observed(sample[key], "matched observer")
        if "placement" in sample:
            require(sample["placement"] in ("cpu", "gpu", "mixed"))
            out["placement"] = observed(sample["placement"], "matched observer")
    duration, tokens = out["generation_ns"]["value"], out["output_tokens"]["value"]
    out["generation_tps"] = (derived(Fraction(tokens*10**9, duration), "paired generation interval")
                             if duration and tokens is not None and provider in ("ollama", "llama.cpp")
                             else missing("no_matched_decode_counts"))
    return out


def mock_endpoint(path, payload):
    request = parse(payload)
    require(request["stream"] is False and request["model"] == "offline-fixture")
    if path == "/api/generate":
        reply = dict(done=True, prompt_eval_count=40, prompt_eval_duration=100000000,
                     eval_count=10, eval_duration=500000000, total_duration=700000000)
    elif path == "/completion":
        reply = dict(stop=True, timings=dict(prompt_n=40, predicted_n=10, prompt_ms=75.5, predicted_ms=500))
    elif path in ("/api/v0/chat/completions", "/v1/chat/completions"):
        reply = dict(choices=[dict(message=dict(role="assistant", content="mock"), finish_reason="stop")],
                     usage=dict(prompt_tokens=40, completion_tokens=10))
        if path.startswith("/api/v0"):
            reply["stats"] = dict(tokens_per_second=20, time_to_first_token=.11, generation_time=.5)
    else:
        raise ValueError("unknown mock endpoint")
    return json.dumps(reply).encode()


def mock_projections():
    projections = {}
    for provider, path in ROUTES.items():
        request = dict(model="offline-fixture", stream=False)
        if path.endswith("completions"):
            request["messages"] = [dict(role="user", content="fixture")]
        else:
            request["prompt"] = "fixture"
        body = json.dumps(request).encode()
        start = monotonic_ns()
        response = mock_endpoint(path, body)
        ns = monotonic_ns() - start
        projections[provider] = project(provider, "fixture", parse(response), client_ns=ns)
    return projections
