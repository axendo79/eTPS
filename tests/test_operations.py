"""Synthetic controller, positioning of independent checks and clock-domain attacks."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from experiments.operations.artifacts import block_obj, clamp_patch, continuation, research, valid_block
from experiments.operations.controller import Controller, Slot, Window
from experiments.operations.demo import MS, Script, development, memory_trial, study
from experiments.operations.memory import Fact, FileMock, LocalMemory, MODES, exercise, probe
from experiments.operations.report import controller_markdown, markdown
from experiments.operations.resources import Counters, resources


def slot(name="a", domain="clock"):
    return Slot(name, "worker-" + name, domain, ("session",), 10000*MS, lambda raw: raw == b"ok")


def group(slots, runs, start=0, end=10000):
    controller = Controller(slots, [Window("clock", start*MS, end*MS)])
    for run in runs:
        controller.submit(run)
    return controller.report()["clock"]


class ReviewRegressions(unittest.TestCase):
    def test_obj_limits_line_syntax(self):
        raw = block_obj()
        self.assertFalse(valid_block(raw.replace(b"\n", b"\x0b")))
        lines = raw.splitlines()
        self.assertFalse(valid_block(b"\n".join([lines[0], *lines[9:], *lines[1:9]])))
        self.assertTrue(valid_block(raw.replace(b"\n", b"\r\n")))

    def test_python_invalid_encoding_declaration(self):
        self.assertFalse(clamp_patch(b"# coding: garbage\ndef clamp(x): return min(10,max(0,x))"))

    def test_zero_interval_does_not_inflate_throughput(self):
        trace = Script(slot())
        trace.generate(0, 1000, 10, 10)
        trace.generate(1000, 1000, 10, 10000)
        row = group([slot()], [trace.finish(1500, b"ok")])["tasks"][0]
        self.assertIsNone(row["generation_tps"]["value"])
        self.assertEqual(row["units"]["value"], 1)

    def test_parallel_calls_have_matched_time_and_separate_occupancy(self):
        trace = Script(slot())
        trace.generate(0, 1000, 10, 10)
        trace.generate(500, 1500, 10, 10)
        row = group([slot()], [trace.finish(2000, b"ok")])["tasks"][0]
        self.assertEqual(row["generation_tps"]["value"], 10)
        self.assertEqual(row["V"]["generation_ns"]["value"], 1500*MS)

    def test_cannot_return_unsupplied_records(self):
        class Invented(LocalMemory):
            def lookup(self, key):
                return (Fact("label", "blue", 999),)
        with self.assertRaisesRegex(ValueError, "unbound"):
            exercise(Invented("reset-only"))

    def test_review_not_before_delivery_or_from_invalid_witness(self):
        slots, runs = development()
        for witness in ({}, replace(runs[0].review, start_ns=1, end_ns=2)):
            controller = Controller(slots[:1], [Window("project", 0, 10000*MS)])
            controller.submit(replace(runs[0], review=witness))
            self.assertIn("patch", controller.report()["project"]["issues"])

    def test_early_failure_counts_even_before_planned_transition(self):
        s = replace(slot(), sessions=("one", "two"))
        failed = Script(s).finish(1000)
        self.assertEqual(group([s], [failed])["goodput"]["value"], 0)
        self.assertIsNone(group([s], [Script(s).finish(1000, b"ok")])["goodput"]["value"])


class ControllerTests(unittest.TestCase):
    def test_exhaustive_small_overlap_and_clock_origin_shift(self):
        slots = (slot(), slot("b"))
        intervals = [(a, b) for a in range(4) for b in range(a+1, 5)]
        for (a, b), (c, d) in product(intervals, repeat=2):
            expected = len(set(range(a, b)) | set(range(c, d)))
            for offset in (0, 123456):
                x = Script(slots[0], a + offset).finish(b-a, b"ok")
                y = Script(slots[1], c + offset).finish(d-c, b"ok")
                r = group(slots, [y, x], offset, offset + 4)
                self.assertEqual(r["occupied_ns"]["value"], expected * MS)
                self.assertEqual(r["goodput"]["value"], 500)

    def test_failures_and_unattempted_slots(self):
        a, b = slot(), slot("b")
        good = Script(a).finish(2000, b"ok")
        fail = Script(b, 2000).finish(8000)
        r = group([a, b], [good, fail])
        self.assertEqual(r["goodput"]["value"], F(1, 10))
        self.assertEqual(group([b], [fail])["goodput"]["value"], 0)
        partial = group([a, b], [good])
        self.assertEqual(partial["issues"], {"b": "unattempted"})
        self.assertIsNone(partial["goodput"]["value"])
        self.assertIsNone(partial["verified"]["value"])
        self.assertEqual(partial["tasks"][0]["units"]["value"], 1)

    def test_no_cross_clock_subtraction_or_corruption(self):
        a, b = slot(), slot("remote", "different")
        c = Controller([a, b], [Window("clock", 0, 5000*MS),
                                Window("different", 50000*MS, 51000*MS)])
        c.submit(Script(a).finish(1000, b"ok"))
        c.submit(Script(b, 50000).finish(1000, b"ok"))
        result = c.report()
        self.assertEqual(set(result), {"clock", "different"})
        self.assertEqual(result["clock"]["goodput"]["value"], F(1, 5))
        self.assertEqual(result["different"]["goodput"]["value"], 1)
        bad = replace(Script(a).finish(1000, b"ok"), clock="different")
        self.assertIsNone(group([a], [bad])["goodput"]["value"])

    def test_rejected_reviews_count_as_failure_unbound_reviews_are_missing(self):
        slots, runs = development()
        s, r = slots[0], runs[0]
        def assess(review):
            c = Controller([s], [Window("project", 0, 5000*MS)])
            c.submit(replace(r, review=review))
            return c.report()["project"]
        self.assertEqual(assess(replace(r.review, passed=False))["goodput"]["value"], 0)
        self.assertEqual(assess(replace(r.review, human=True))["tasks"][0]["mode"]["value"], "assisted")
        for delta in (dict(reviewer=s.agent), dict(sha256="b"*64), dict(task="other"),
                      dict(clock="other"), dict(passed=1), dict(end_ns=4900*MS)):
            self.assertIsNone(assess(replace(r.review, **delta))["goodput"]["value"])
        with self.assertRaisesRegex(ValueError, "self_review"):
            Controller([replace(s, reviewer=s.agent)], [Window("project", 0, 5000*MS)])

    def test_plan_identity_deadline_and_copy(self):
        s = replace(slot(), deadline_ns=1000*MS)
        r = Script(s).finish(1000, b"ok")
        c = Controller([s], [Window("clock", 0, 10000*MS)])
        c.submit(r)
        with self.assertRaises(ValueError):
            c.submit(r)
        with self.assertRaises(ValueError):
            c.submit(replace(r, task="extra"))
        r.events[-1]["accepted"] = False
        self.assertEqual(c.report()["clock"]["verified"]["value"], 1)
        self.assertEqual(group([s], [Script(s).finish(1001, b"ok")])["verified"]["value"], 0)
        for delta in (dict(artifact=b"substituted"), dict(agent="x"), dict(sessions=("y",)),
                      dict(events=r.events[:-1])):
            self.assertIsNone(group([s], [replace(r, **delta)])["goodput"]["value"])

    def test_mismatched_windows_and_reused_request_ids(self):
        a, b = slot(), slot("other")
        for bad in (Window("clock", 10, 10), Window("clock", 11, 10), Window("clock", False, 2)):
            with self.assertRaises(ValueError):
                Controller([a], [bad])
        self.assertIsNone(group([a], [Script(a).finish(10001, b"ok")])["goodput"]["value"])
        traces = [Script(a), Script(b)]
        for t in traces:
            t.emit(900, "generation", 100, request_id="reused", output_tokens=10)
        self.assertIsNone(group([a, b], [t.finish(1000, b"ok") for t in traces])["goodput"]["value"])

    def test_hidden_help_and_confidence(self):
        rows = {row["task"]: row for row in study()["domains"]["challenge"]["tasks"]}
        self.assertEqual(rows["fast-wrong"]["generation_tps"]["value"], 400)
        self.assertEqual(rows["fast-wrong"]["units"]["value"], 0)
        self.assertTrue(rows["hidden-help"]["assistance_conflict"]["value"])
        self.assertEqual(rows["hidden-help"]["mode"]["value"], "assisted")
        self.assertIsNone(rows["missing-usage"]["generation_tps"]["value"])
        self.assertEqual(rows["missing-usage"]["units"]["value"], 1)
        blind, certain = (rows[name]["C"]["value"] for name in ("blind", "certain"))
        self.assertEqual((blind["excess"], certain["excess"]), (0, 0))
        self.assertEqual((blind["brier"], certain["brier"]), (F(3, 4), F(3, 2)))

    def test_rework_is_not_an_extra_unit(self):
        r = study()["domains"]["project"]
        self.assertEqual(r["verified"]["value"], 4)
        self.assertEqual(r["goodput"]["value"], F(2, 5))
        patch, research_row, resume = r["tasks"][:3]
        self.assertEqual(patch["V"]["retry_count"]["value"], 1)
        self.assertEqual(patch["V"]["rework_ns"]["value"], 600*MS)
        self.assertEqual(patch["units"]["value"], 1)
        self.assertEqual(research_row["V"]["retrieval_ns"]["value"], 800*MS)
        self.assertEqual(research_row["V"]["approval_wait_ns"]["value"], 800*MS)
        self.assertEqual(research_row["mode"]["value"], "assisted")
        self.assertIsNone(resume["mode"]["value"])
        self.assertEqual(resume["V"]["compaction_count"]["value"], 1)


class ResourceTests(unittest.TestCase):
    def test_counters_once_per_shared_window(self):
        a, b = slot(), slot("second")
        c = Controller([a, b], [Window("clock", 0, 5000*MS)])
        for s in (a, b):
            c.submit(Script(s).finish(5000, b"ok"))
        begin = Counters("clock", 0, "device", 10, 50, 100, 80)
        end = Counters("clock", 5000*MS, "device", 310, 950, 170, 480)
        group_result = c.report({"clock": (begin, end)})["clock"]
        self.assertEqual(group_result["goodput"]["value"], F(2, 5))
        meters = group_result["resources"]
        self.assertEqual([meters[k]["value"] for k in
                          ("cpu_ns", "gpu_busy_ns", "peak_rss_bytes", "energy_uj")], [300, 900, 170, 400])

    def test_reset_missing_and_incompatible_counter_scopes(self):
        a = Counters("c", 1, "d", energy_uj=20)
        b = replace(a, at_ns=11, energy_uj=10)
        meters = resources("c", 1, 11, (a, b))
        self.assertIsNone(meters["cpu_ns"]["value"])
        self.assertEqual(meters["energy_uj"]["reason"], "counter_reset_or_wrap")
        for delta in (dict(clock="bad"), dict(at_ns=12), dict(scope="other"), dict(cpu_ns=True)):
            with self.assertRaises(ValueError):
                resources("c", 1, 11, (a, replace(b, **delta)))
        self.assertEqual(resources("c", 1, 11)["energy_uj"]["status"], "unavailable")


class MemoryTests(unittest.TestCase):
    def test_custom_external_adapter_can_lose(self):
        class Stale(LocalMemory):
            def lookup(self, key):
                return super().lookup(key)[:1]
        result = memory_trial("external", service=Stale("exact"))
        self.assertEqual(result["verified"]["value"], 0)
        self.assertEqual(result["tasks"][0]["V"]["correction_count"]["value"], 1)
        self.assertFalse(result["memory"]["final_hit"]["value"])
        with self.assertRaises(ValueError):
            memory_trial("exact", service=Stale("exact"))

    def test_arms_independent_of_order(self):
        expected = {m: probe(m) for m in MODES}
        self.assertEqual(expected, {m: probe(m) for m in reversed(MODES)})
        self.assertEqual(expected["exact"], expected["external"])
        self.assertGreater(expected["full-text"].context_tokens, expected["exact"].context_tokens)
        self.assertTrue(expected["chronological"].correction)
        self.assertEqual(expected["chronological"].final, "blue")
        self.assertIsNone(expected["reset-only"].final)

    def test_reject_reuse_of_persistent_file(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "records.jsonl"
            store = FileMock(path)
            self.assertEqual(exercise(store).final, "blue")
            with self.assertRaises(FileExistsError):
                FileMock(path)
        self.assertFalse(path.exists())

    def test_retrieval_cost_can_reverse_completion(self):
        no_memory = memory_trial("reset-only")
        quick = memory_trial("external")
        slow = memory_trial("external", excessive=True)
        self.assertEqual(no_memory["verified"]["value"], 0)
        self.assertEqual(quick["verified"]["value"], 1)
        self.assertEqual(slow["verified"]["value"], 0)
        self.assertTrue(slow["tasks"][0]["correct"]["value"])
        self.assertEqual(quick["tasks"][0]["V"]["context_tokens"]["value"], 52)
        self.assertEqual(quick["memory"]["store_writes"]["value"], 4)
        self.assertEqual(memory_trial("chronological")["memory"]["store_writes"]["value"], 5)


class DeliveryTests(unittest.TestCase):
    def test_parametric_mesh_rejects_wrong_size_open_duplicate_and_inverted_faces(self):
        for width, height in product((1, 13, 70), (1, 4, 40)):
            raw = block_obj(width, height)
            self.assertTrue(valid_block(raw, width, height))
            self.assertFalse(valid_block(raw, width+1, height))
        raw = block_obj()
        self.assertFalse(valid_block(raw, 20.0, 6))
        for bad in (b"", raw.replace(b"mm", b"cm"), raw[:-10], raw.replace(b"f 1 4 3", b"f 1 3 4"),
                    raw.replace(b"f 1 4 3", b"f 1 3 2"), raw.replace(b"f 1 4 3", b"f 1 1 3"),
                    raw.replace(b"v 0 0 0", b"v 0 0 1"), raw.replace(b"f 1 4 3", b"f 1 4 9")):
            self.assertFalse(valid_block(bad))

    def test_software_research_and_continuation_predicates(self):
        self.assertTrue(clamp_patch(b"def clamp(x): return max(0,min(x,10))"))
        for source in (b"def clamp(x): return x", b"def clamp(x): return min(9,max(x,0))",
                       b"def clamp(x): return print(x)", b"def clamp(x): return True"):
            self.assertFalse(clamp_patch(source))
        self.assertFalse(research(b'{"hits":9,"total":30,"citations":["primary","retracted"]}'))
        self.assertFalse(continuation(b'{"revision":"v2","actions":["parse","audit","publish"]}'))

    def test_partial_export(self):
        a, b = slot(), slot("missing")
        snapshot = group([a, b], [Script(a).finish(1, b"ok")])
        report = controller_markdown({"clock": snapshot})
        self.assertIn("missing | unattempted", report)
        self.assertIn("| NA | NA |", report)
        self.assertNotIn("Provider clocks", report)
        self.assertEqual(snapshot["window_end_ns"]["value"], 10_000*MS)
        self.assertEqual(snapshot["tasks"][0]["deadline_ns"]["value"], a.deadline_ns)

    def test_reproducible_export_and_cli(self):
        target = Path(__file__).resolve().parents[1] / "docs/operations/RESULTS.md"
        self.assertEqual(markdown(study()), target.read_text(encoding="utf-8"))
        with TemporaryDirectory() as folder:
            report = Path(folder) / "out.json"
            obj = Path(folder) / "block.obj"
            cmd = [sys.executable, "-B", "-m", "experiments.operations", "--json", "--profile",
                   "--output", str(report), "--cad-out", str(obj)]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertTrue(valid_block(obj.read_bytes()))
            data = json.loads(report.read_bytes())
            self.assertIsNone(data["host_simulation_only"]["energy_uj"]["value"])
            self.assertIsNone(data["domains"]["project"]["resources"]["cpu_ns"]["value"])
            self.assertEqual(data["domains"]["dispatch"]["goodput"]["value"],
                             {"numerator": 1, "denominator": 2})
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
