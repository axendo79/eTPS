"""Offline synthetic/PR evidence only. All session and API files are disposable."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from experiments.instrumentation.adapters import codex, github, local_api, match_usage
from experiments.instrumentation.demo import PUBLIC, demo, synthetic_example, write_lines
from experiments.instrumentation.evidence import encode, lines, parse, read
from experiments.instrumentation.imports import collect
from experiments.instrumentation.journal import Recorder, measure
from experiments.instrumentation.verification import verify

PAYLOAD = b"generated report\n"
HASH = sha256(PAYLOAD).hexdigest()
POLICY = {"task": "test", "deadline_ms": 2000, "kind": "sha256", "expected_sha256": HASH}


def record(*events, coverage=("human", "approvals"), end=2000, accepted=True):
    stream = StringIO()
    clock = iter([0, *(e[0] for e in events), end])
    recorder = Recorder("test", stream, clock=lambda: next(clock) * 10**6)
    for _, kind, fields in events:
        recorder.emit(kind, **fields)
    recorder.emit("completed", coverage=list(coverage), accepted=accepted, delivered_sha256=HASH)
    return lines(stream.getvalue().encode())


def assess(rows):
    return measure(rows, policy=POLICY, artifact=PAYLOAD)


class LifecycleTests(unittest.TestCase):
    def test_verified_autonomy_requires_positive_coverage_and_receipt(self):
        g = assess(record())["G"]
        self.assertEqual(g["tasks_per_second"]["value"], F(1, 2))
        self.assertEqual(g["completion_mode"]["value"], "autonomous")
        for coverage in ((), ("approvals",), ("human",)):
            g = assess(record(coverage=coverage))["G"]
            self.assertEqual(g["units"]["value"], 1)
            self.assertEqual(g["completion_mode"]["status"], "unavailable")
        for key in ("accepted", "delivered_sha256"):
            rows = record()
            del rows[-1][key]
            self.assertIsNone(assess(rows)["G"]["units"]["value"])
        self.assertIsNone(measure(record())["G"]["tasks_per_second"]["value"])

    def test_rejection_late_delivery_and_bad_content(self):
        for rows in (record(accepted=False), record(end=2001)):
            g = assess(rows)["G"]
            self.assertEqual(g["units"]["value"], 0)
            self.assertIsNone(g["completion_mode"]["value"])
        wrong = b"success"
        rows = record()
        with self.assertRaisesRegex(ValueError, "delivery_mismatch"):
            measure(rows, policy=POLICY, artifact=wrong)
        rows[-1]["delivered_sha256"] = sha256(wrong).hexdigest()
        g = measure(rows, policy=POLICY, artifact=wrong)["G"]
        self.assertFalse(g["verification"]["passed"]["value"])
        self.assertEqual(g["units"]["value"], 0)
        with self.assertRaisesRegex(ValueError, "wrong_policy"):
            measure(rows, policy=dict(POLICY, task="other"), artifact=wrong)

    def test_validation_without_budget_does_not_invent_deadline(self):
        policy = dict(POLICY)
        del policy["deadline_ms"]
        g = measure(record(), policy=policy, artifact=PAYLOAD)["G"]
        self.assertTrue(g["verification"]["passed"]["value"])
        self.assertIsNone(g["units"]["value"])
        self.assertEqual(g["within_budget"]["reason"], "no_declared_deadline")

    def test_bad_forecast_cannot_drop_task(self):
        policy = dict(POLICY, opportunities=[{"options": 2, "truth": 0, "null_per_mille": 500}])
        r = measure(record((10, "choice", {"answer": 0, "forecast": [800, 800]})),
                    policy=policy, artifact=PAYLOAD)
        self.assertEqual(r["C"]["reason"], "invalid_choice_evidence")
        self.assertEqual(r["G"]["units"]["value"], 1)

    def test_failed_open_and_zero_duration(self):
        stream = StringIO()
        r = Recorder("demo", stream, clock=iter((100, 1000)).__next__)
        opened = measure(lines(stream.getvalue().encode()))
        self.assertIsNone(opened["V"]["elapsed_ns"]["value"])
        self.assertIsNone(opened["G"]["units"]["value"])
        r.emit("failed")
        failed = measure(lines(stream.getvalue().encode()))
        self.assertEqual(failed["G"]["tasks_per_second"]["value"], 0)
        self.assertEqual(failed["V"]["elapsed_ns"]["value"], 900)
        with self.assertRaises(ValueError):
            r.emit("completed")
        self.assertIsNone(assess(record(end=0))["G"]["tasks_per_second"]["value"])

    def test_unrecognized_content_never_written(self):
        stream = StringIO()
        trace = Recorder("demo", stream)
        with self.assertRaises(ValueError):
            trace.emit("correction", text="SENSITIVE")
        self.assertNotIn("SENSITIVE", stream.getvalue())

    def test_reused_approval_and_retry_links(self):
        for source, kind, extra in (("approval_requested", "approval_resolved", {"actor": "human"}),
                                    ("attempt_failed", "retry", {}), ("work", "rework", {})):
            rows = record((10, source, {}), (15, kind, dict(extra, ref=1)), (30, kind, dict(extra, ref=1)))
            with self.assertRaisesRegex(ValueError, "reference"):
                assess(rows)
            with self.assertRaisesRegex(ValueError, "reference"):
                assess(record((5, kind, dict(extra, ref=0))))

    def test_mixed_or_disordered_lifecycle(self):
        normal = record((100, "compaction", {}))
        for delta in ({"task": "other"}, {"seq": 0}, {"at_ns": 3000 * 10**6},
                      {"start_ns": 110 * 10**6}, {"type": "failed"}, {"before_tokens": False}):
            rows = deepcopy(normal)
            rows[1].update(delta)
            with self.assertRaises(ValueError):
                assess(rows)

    def test_approval_wait_is_union_not_effort(self):
        rows = record((100, "approval_requested", {}), (200, "approval_requested", {}),
                      (400, "approval_resolved", {"ref": 1, "actor": "human"}),
                      (600, "approval_resolved", {"ref": 2, "actor": "automatic"}))
        r = assess(rows)
        self.assertEqual(r["V"]["approval_wait_ns"]["value"], 500 * 10**6)
        self.assertEqual(r["V"]["human_ns"]["value"], 0)
        self.assertEqual(r["G"]["completion_mode"]["value"], "assisted")
        rows[3]["actor"] = "automatic"
        self.assertEqual(assess(rows)["G"]["completion_mode"]["value"], "autonomous")
        rows[3]["actor"] = "unknown"
        self.assertIsNone(assess(rows)["G"]["completion_mode"]["value"])

    def test_unresolved_approval_and_unmeasured_intervention(self):
        r = assess(record((500, "approval_requested", {})))
        self.assertEqual(r["V"]["pending_approvals"]["value"], 1)
        self.assertIsNone(r["V"]["approval_wait_ns"]["value"])
        self.assertIsNone(r["G"]["completion_mode"]["value"])
        r = assess(record((500, "correction", {})))
        self.assertIsNone(r["V"]["human_ns"]["value"])
        self.assertIsNone(r["V"]["correction_bytes"]["value"])
        self.assertEqual(r["G"]["completion_mode"]["value"], "assisted")
        self.assertIsNone(r["V"]["RR"]["value"])

    def test_component_coverage_and_overlap(self):
        rows = record((50, "retrieval", {"start_ns": 0, "tokens": 10}),
                      (100, "retrieval", {"start_ns": 10, "tokens": 20, "micro_usd": 7}),
                      coverage=("retrieval",))
        v = assess(rows)["V"]
        self.assertEqual(v["retrieval_ns"]["value"], 100 * 10**6)
        self.assertEqual(v["retrieved_tokens"]["value"], 30)
        self.assertIsNone(v["retrieval_micro_usd"]["value"])
        self.assertIsNone(v["retry_count"]["value"])
        self.assertIsNone(v["context_tokens"]["value"])

    def test_explicit_opportunity_denominators_and_missing_forecasts(self):
        policy = dict(POLICY, opportunities=[{"options": 2, "truth": 0, "null_per_mille": 500}] * 2)
        rows = record((100, "choice", {"answer": None}), (300, "choice", {"answer": 0}))
        c = measure(rows, policy=policy)["C"]["value"]
        self.assertEqual((c["coverage"], c["risk"], c["excess"]), (F(1, 2), 0, F(1, 2)))
        self.assertIsNone(c["brier"])
        self.assertIsNone(measure(record(), policy=policy)["C"]["value"])
        self.assertIsNone(assess(rows)["C"]["value"])


class VerificationTests(unittest.TestCase):
    def test_recompute_research_claims(self):
        policy = {"kind": "pooled_research", "task": "study", "deadline_ms": 1000,
                  "sources": [{"id": "a", "hits": 1, "total": 5, "withdrawn": False},
                              {"id": "b", "hits": 1, "total": 2, "withdrawn": True}]}
        data = {"hits": 1, "total": 5, "citations": ["a"]}
        def check(raw):
            return verify(policy, raw)["passed"]["value"]
        self.assertTrue(check(json.dumps(data).encode()))
        for mutation in ({"hits": True}, {"total": 7}, {"citations": ["b"]}, {"claimed": True}):
            self.assertFalse(check(json.dumps({**data, **mutation}).encode()))
        self.assertFalse(check(b"not JSON"))
        self.assertFalse(check(b'{"hits":9,"hits":1,"total":5,"citations":["a"]}'))
        policy["sources"].append(policy["sources"][0])
        with self.assertRaisesRegex(ValueError, "source"):
            check(b"{}")


class AdapterTests(unittest.TestCase):
    def test_unauthorized_session_fails_before_any_read(self):
        with patch("experiments.instrumentation.imports.read") as reader:
            with self.assertRaisesRegex(ValueError, "permission"):
                collect(codex_export="unused", github_export="unused")
            reader.assert_not_called()
        with self.assertRaises(ValueError):
            codex([])

    def test_no_raw_messages_or_cumulative_usage_double_count(self):
        def event(second, kind, **payload):
            return {"type": "event_msg", "timestamp": f"2026-01-01T00:00:0{second}+00:00",
                    "payload": {"type": kind, **payload}}
        usage = {"total_token_usage": {"input_tokens": 50, "output_tokens": 10, "other": "SECRET"}}
        rows = [event(0, "task_started", turn_id="t"), event(1, "user_message", message="SECRET"),
                event(2, "token_count", info=usage), event(3, "token_count", info=usage),
                event(5, "turn_aborted", turn_id="t"), event(6, "task_started")]
        r = codex(rows, authorized=True)
        self.assertNotIn("SECRET", encode(r))
        self.assertTrue(r["open_turn"]["value"])
        self.assertEqual(r["turns"]["value"], [{"duration_us": 5000000, "outcome": "turn_aborted"}])
        self.assertEqual(r["last_usage_snapshot"]["value"]["input_tokens"], 50)
        self.assertIsNone(r["task_elapsed_ms"]["value"])
        self.assertIsNone(r["corrections"]["value"])
        for bad in ([rows[0], event(1, "task_complete", turn_id="other")], rows[::-1], [rows[4]]):
            with self.assertRaises(ValueError):
                codex(bad, authorized=True)

    def test_github_commit_and_job_binding(self):
        bundle = parse(read(PUBLIC))
        self.assertEqual(github(bundle)["jobs_succeeded"]["value"], 5)
        for target, key, value in (("workflow_query", "commit_sha", "0" * 40),
                                   ("workflow_run", "head_sha", "a" * 40), ("workflow_run", "id", 1)):
            bad = deepcopy(bundle)
            bad[target][key] = value
            with self.assertRaises(ValueError):
                github(bad)
        bundle["jobs"] *= 2
        with self.assertRaises(ValueError):
            github(bundle)

    def test_native_pr_without_ci_does_not_imply_success(self):
        r = github({"repository": "demo/repo", "pull_request": {
            "head": {"sha": "a"*40, "repo": {"full_name": "demo/repo"}}, "number": 2}})
        self.assertIsNone(r["ci"]["value"])
        self.assertIsNone(r["task_elapsed_ms"]["value"])

    def test_local_api_matched_intervals_and_unavailable_usage(self):
        def response(key, tokens, ns):
            return {"api": "ollama", "request_id": key, "response": {
                "done": True, "eval_count": tokens, "eval_duration": ns, "response": "SECRET"}}
        rows = [response("a", 5, 10**9), response("b", 55, 2*10**9)]
        r = local_api(rows)
        self.assertEqual(r["eval_tps"]["value"], 20)
        self.assertNotIn("SECRET", encode(r))
        self.assertIsNone(r["input_tokens"]["value"])
        with self.assertRaises(ValueError):
            local_api(rows * 2)
        with self.assertRaises(ValueError):
            local_api([response("a", True, 1)])
        rows[1]["response"] = {"error": "SECRET"}
        r = local_api(rows)
        self.assertEqual(r["output_tokens_coverage"]["value"], 1)
        self.assertIsNone(r["eval_tps"]["value"])
        self.assertNotIn("SECRET", encode(r))

    def test_api_id_matching_and_conflicts(self):
        records = [{"request_id": "r", "task": "test", "api": "openai-compatible",
                    "response": {"choices": [{"text": "SECRET"}],
                                 "usage": {"prompt_tokens": 4, "completion_tokens": 9}}}]
        p = local_api(records)
        self.assertEqual(p["output_tokens"]["value"], 9)
        self.assertIsNone(p["eval_tps"]["value"])
        self.assertNotIn("SECRET", encode(p))
        rows = record((500, "generation", {"request_id": "r", "output_tokens": 9}))
        self.assertEqual(match_usage(rows, records, p)["value"], 1)
        rows[1]["output_tokens"] = 8
        with self.assertRaisesRegex(ValueError, "conflicting_usage"):
            match_usage(rows, records, p)
        rows[1]["request_id"] = "another"
        self.assertIsNone(match_usage(rows, records, p)["value"])

    def test_streaming_and_incompatible_providers(self):
        packet = {"request_id": "a", "api": "ollama", "response": {"done": False}}
        with self.assertRaises(ValueError):
            local_api([packet])
        with self.assertRaises(ValueError):
            local_api([{"api": "openai-compatible", "request_id": "x",
                        "response": {"choices": [{"delta": {"content": "secret"}}]}}])
        packet["response"]["done"] = True
        with self.assertRaises(ValueError):
            local_api([packet, {"request_id": "b", "api": "openai-compatible", "response": {"choices": []}}])


class DemonstrationTests(unittest.TestCase):
    def test_public_and_disposable_evidence_are_separate(self):
        r = demo()
        public = r["public_repository"]
        self.assertIsNone(public["task_elapsed_ms"]["value"])
        self.assertTrue(public["report_hash_matches"]["value"])
        self.assertTrue(public["report_reproduces"]["value"])
        self.assertGreaterEqual(public["local_reproduction_elapsed_ns"]["value"], 0)
        synthetic = r["disposable_synthetic"]
        self.assertNotIn("DO-NOT-ECHO", encode(r))
        self.assertEqual(synthetic["matched_requests"]["value"], 1)
        v, g, c = (synthetic["task"][name] for name in "VGC")
        self.assertEqual(v["approval_wait_ns"]["value"], 10**9)
        self.assertEqual(v["retrieval_ns"]["value"], 500000000)
        self.assertEqual(v["compaction_count"]["value"], 1)
        self.assertEqual(v["session_transition_count"]["value"], 1)
        self.assertEqual(v["rework_ns"]["value"], 1100000000)
        self.assertEqual(v["retry_count"]["value"], 1)
        self.assertEqual(g["completion_mode"]["value"], "assisted")
        self.assertEqual(g["tasks_per_second"]["value"], F(1, 8))
        self.assertEqual(c["value"]["brier"], F(1, 8))

    def test_cli_loads_only_explicit_files_and_redacts_parse_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            expected = synthetic_example(folder)
            cmd = [sys.executable, "-B", "-m", "experiments.instrumentation",
                   "--journal", str(folder / "controller.jsonl"), "--policy", str(folder / "policy.json"),
                   "--artifact", str(folder / "summary.json"), "--codex-export", str(folder / "disposable.jsonl"),
                   "--local-export", str(folder / "responses.jsonl"), "--authorized-session"]
            p = subprocess.run(cmd, capture_output=True, check=True)
            self.assertEqual(json.loads(p.stdout), json.loads(encode(expected)))
            write_lines(folder / "disposable.jsonl", [{"type": "SECRET"}])
            p = subprocess.run(cmd, capture_output=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(p.stdout)
            self.assertNotIn(b"SECRET", p.stderr)
            self.assertNotIn(str(folder).encode(), p.stderr)

    def test_duplicate_keys_and_nonfinite_inputs_are_rejected(self):
        for raw in (b'{"x":1,"x":2}', b'{"x":NaN}', b'{"x":Infinity}'):
            with self.assertRaises(ValueError):
                parse(raw)
