"""Cross-importer counterexamples with disposable final response shapes only."""
import unittest
from experiments.instrumentation.adapters import codex, local_api, match_usage
from experiments.instrumentation.evidence import encode, parse
from experiments.applications.telemetry import project


def batch(provider, response):
    return local_api([dict(api=provider, request_id="one", response=response)])


class OfflineResponseTests(unittest.TestCase):
    def reject_both(self, provider, data):
        for fn in (batch, lambda p, r: project(p, "one", r)):
            with self.subTest(provider=provider, data=data), self.assertRaises(ValueError):
                fn(provider, data)

    def test_incomplete_chat_never_projects_usage(self):
        for choices in ([], [{}], [{"message": {}, "finish_reason": None}],
                        [{"message": {}, "finish_reason": " "}],
                        [{"delta": {}, "finish_reason": "stop"}]):
            self.reject_both("openai-compatible", dict(choices=choices, usage={"completion_tokens": 99}))

    def test_chat_null_usage_is_unavailable_and_wrong_types_invalid(self):
        chat = dict(choices=[dict(message=dict(content="SECRET"), finish_reason="stop")])
        for wrong in (False, [], "unknown"):
            self.reject_both("openai-compatible", dict(chat, usage=wrong))
        null = dict(chat, usage=None)
        for r in (batch("openai-compatible", null), project("openai-compatible", "one", null)):
            self.assertNotIn("SECRET", encode(r))
            self.assertIsNone(r["output_tokens"]["value"])
        for legacy in (dict(text=None), dict(text="x", finish_reason=None)):
            with self.assertRaises(ValueError):
                batch("openai-compatible", dict(choices=[legacy]))

    def test_legacy_text_cannot_stand_in_for_a_chat_reply(self):
        text = {"text": "SECRET"}
        chat = {"message": {}, "finish_reason": "stop"}
        self.reject_both("openai-compatible", dict(object="chat.completion", choices=[text]))
        self.reject_both("openai-compatible", dict(choices=[chat, text]))
        self.reject_both("openai-compatible", dict(object="text_completion", choices=[chat]))
        legacy = batch("openai-compatible", dict(object="text_completion", choices=[text]))
        self.assertNotIn("SECRET", encode(legacy))

    def test_error_usage_is_checked_without_response_text_or_throughput(self):
        response = {"error": "SECRET", "usage": {"completion_tokens": 5}}
        result = batch("openai-compatible", response)
        self.assertEqual(result["output_tokens"]["value"], 5)
        self.assertTrue(result["responses"]["value"][0]["error_present"])
        self.assertIsNone(result["eval_tps"]["value"])
        self.assertNotIn("SECRET", encode(result))
        with self.assertRaisesRegex(ValueError, "conflicting_usage"):
            match_usage([dict(task="t", type="generation", request_id="one", output_tokens=6)],
                        [dict(task="t", request_id="one")], result)
        with self.assertRaises(ValueError):
            batch("openai-compatible", dict(response, usage=False))
        self.assertIsNone(batch("openai-compatible", {"error": "x"})["output_tokens"]["value"])

    def test_prompt_and_decode_duration_boundary(self):
        data = dict(done=True, eval_count=5, eval_duration=10, total_duration=20)
        for bad in (15, -1, True, 11):
            self.reject_both("ollama", dict(data, prompt_eval_duration=bad))
        response = dict(data, prompt_eval_duration=10)
        self.assertEqual(batch("ollama", response)["eval_tps"]["value"],
                         project("ollama", "one", response)["generation_tps"]["value"])

    def test_bad_observer_and_duplicate_join(self):
        with self.assertRaises(ValueError):
            project("ollama", "one", {"done": True}, sample=[])
        response = dict(done=True, eval_count=5)
        records = [dict(request_id="one", api="ollama", response=response, task="a")]
        event = dict(type="generation", request_id="one", task="a")
        result = match_usage([event, event], records, local_api(records))
        self.assertIsNone(result["value"])

    def test_unused_codex_snapshots_are_counted(self):
        snapshots = [dict(type="event_msg", timestamp="2026-01-01T00:00:00Z",
                          payload=dict(type="token_count", info=dict(total_token_usage=v)))
                     for v in ({"input_tokens": 0}, {}, {"unmapped": "SECRET"})]
        r = codex(snapshots, authorized=True)
        self.assertEqual(r["unprojected_records"]["value"], 2)
        self.assertEqual(r["last_usage_snapshot"]["value"]["input_tokens"], 0)
        self.assertNotIn("SECRET", encode(r))

    def test_json_overflow_never_becomes_an_unserializable_observation(self):
        for literal in (b"1e9999", b"-1e9999"):
            with self.assertRaises(ValueError):
                parse(b'{"value":' + literal + b'}')
        self.assertEqual(parse(b'{"value":0.5}'), {"value": .5})
