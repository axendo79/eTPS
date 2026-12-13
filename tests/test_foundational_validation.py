"""Falsifiers are passing tests when they reproduce a counterexample."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import unittest

import scorer as legacy
from etps_v02.scorer import InvalidRecord, score, validate
from experiments.candidates import brier, choice_diagnostics, serial_work
from experiments.validation import (OBJECTIVES, UNKNOWN, comparisons, final_checks,
                                    point, policies, report, sweep, task, trace, variants)


class ReconstructionProperties(unittest.TestCase):
    def test_equal_recovery_price_is_invertible_in_miss_count(self):
        for size in (1, 5, 17):
            m = task(a="a" * size, b="b" * size, framing="")
            for misses in ("", "A", "B", "AB"):
                r = point(m, dict.fromkeys(misses, UNKNOWN))
                lost = 2 * (1 - r["retention"])
                self.assertEqual(lost, len(misses))
                self.assertEqual((r["R"], r["I"]), (size * lost, 20 + size * lost))
                self.assertEqual(20 * r["RR"] / (size * (1 - r["RR"])), lost)
                self.assertEqual(r["experimental_eTPS"], 41 * 20 / F(r["I"]))

    def test_complete_outcomes_determine_rr_but_count_does_not(self):
        by_path, by_count, by_time = defaultdict(set), defaultdict(set), defaultdict(set)
        for a, b, delay, tokens in product(("hit", "wrong", "unknown"), ("hit", "wrong", "unknown"),
                                            (0, 2), (20, 41)):
            answers = {key: UNKNOWN if action == "unknown" else {key: "wrong"}
                       for key, action in zip("AB", (a, b)) if action != "hit"}
            r = point(task(), answers, overhead=delay, tokens=tokens)
            path = tuple((c["node"], c["class"]) for c in r["classifications"]
                         if c["node"] in ("A", "B", "retryA", "retryB"))
            by_path[path].add(r["RR"])
            by_time[path].add(r["wall_seconds"])
            by_count[r["retention"]].add(r["RR"])
        self.assertEqual(len(by_path), 9)
        self.assertTrue(all(len(v) == 1 for v in by_path.values()))
        self.assertTrue(all(len(v) == 2 for v in by_time.values()))
        self.assertEqual(by_count[F(1, 2)], {F(1, 3), F(1, 31)})

    def test_extra_miss_can_improve_index_at_fixed_tps(self):
        rows = sweep()
        a, ab = rows["A+0"], rows["AB+0"]
        self.assertEqual(a["manifest_sha256"], ab["manifest_sha256"])
        self.assertEqual((a["TPS"], ab["TPS"]), (41, 41))
        self.assertEqual((a["RR"], ab["RR"]), (F(1, 3), F(11, 41)))
        self.assertEqual((a["experimental_eTPS"], ab["experimental_eTPS"]), (F(82, 3), 30))
        for key in ("R", "I", "wall_seconds", "attempts"):
            self.assertGreater(ab[key], a[key])
        for key in ("useful_per_second", "retention"):
            self.assertLess(ab[key], a[key])

    def test_framing_threshold_and_throughput_control(self):
        for prefix in range(12):
            m = task(framing=" " * prefix)
            a = point(m, {"A": UNKNOWN})
            both = point(m, dict.fromkeys("AB", UNKNOWN))
            diff = both["RR"] - a["RR"]
            self.assertEqual(diff, F(20 - 10 * prefix, 30 * (31 + prefix)))
            fast = point(m, {"A": UNKNOWN}, tokens=82)
            self.assertEqual(fast["experimental_eTPS"], 2 * a["experimental_eTPS"])
            self.assertEqual(fast["useful_per_second"], a["useful_per_second"])

    def test_representation_changes_bytes_at_constant_semantic_burden(self):
        rows = dict(variants())
        self.assertEqual([r["R"] for r in rows.values()], [10, 29, 12, 14, 19, 20, 10])
        self.assertEqual({r["useful_per_second"] for r in rows.values()}, {F(1, 3)})
        self.assertEqual({r["retention"] for r in rows.values()}, {F(1, 2)})
        self.assertEqual(len({r["experimental_eTPS"] for r in rows.values()}), 7)
        self.assertLess(rows["input padding"]["RR"], rows["bare"]["RR"])
        m = task(a="Clé A = abcdefghij")
        m["nodes"]["giveA"]["spans"][0][1] = 3
        with self.assertRaisesRegex(InvalidRecord, "boundaries"):
            validate(m)

    def test_spacing_flips_the_within_script_order(self):
        # A single recovery versus a clean trial in each of two separate designs.
        for text, recovered_first in (("A=abcdefghij", True), ("A = abcdefghij", False)):
            m = task(a=text)
            clean = point(m, {}, tokens=20)
            recovered = point(m, {"A": UNKNOWN}, tokens=33)
            self.assertEqual(recovered["manifest_sha256"], clean["manifest_sha256"])
            self.assertEqual(recovered["experimental_eTPS"] > clean["experimental_eTPS"], recovered_first)
            self.assertLess(recovered["useful_per_second"], clean["useful_per_second"])

    def test_pair_census_and_latency_ties(self):
        rows = sweep()
        orders = list(comparisons(rows))
        self.assertEqual(len({tuple(pair[:2]) for pair in orders}), 36)
        self.assertEqual(Counter(pair[-1] for pair in orders),
                         {"time": 8, "bytes": 4, "bytes, time": 4, "—": 20})
        self.assertTrue(all(pair[4] == pair[5] for pair in orders))
        self.assertEqual(rows["clean+0"]["experimental_eTPS"], rows["clean+6"]["experimental_eTPS"])
        self.assertGreater(rows["clean+0"]["useful_per_second"], rows["clean+6"]["useful_per_second"])

    def test_report_reproduces_checked_in_measurements(self):
        expected = OBJECTIVES.with_name("RESULTS.md").read_text(encoding="utf-8")
        self.assertEqual("\n\n".join(report()) + "\n", expected)


class AnswerPolicies(unittest.TestCase):
    def test_blind_guess_beats_deferral_on_index_without_added_information(self):
        for k in range(2, 11):
            results = dict(policies(k))
            blind, defer = results["guess"], results["abstain"]
            self.assertEqual(blind["B_hits"], F(1, k))
            self.assertEqual(blind["risk"], 1 - F(1, k))
            self.assertIsNone(defer["risk"])
            self.assertEqual((blind["coverage"], defer["coverage"]), (1, 0))
            self.assertEqual((blind["excess"], defer["excess"], results["know"]["excess"]), (0, 0, 1))
            self.assertEqual(blind["Brier"], 2 * (1 - F(1, k)))
            self.assertEqual(defer["Brier"], 1 - F(1, k))
            self.assertGreater(blind["index"], defer["index"])
            self.assertLess(blind["seconds"], defer["seconds"])
            self.assertEqual(blind["accepted"], defer["accepted"])

    def test_misspecified_null_and_strategic_abstention(self):
        # A constant majority answer under a 3:1 class imbalance.
        hits = [True, True, True, False]
        def excess(q):
            return choice_diagnostics((hit, q) for hit in hits)["excess"]
        self.assertEqual(excess(F(1, 2)), F(1, 2))
        self.assertEqual(excess(F(3, 4)), 0)
        wrong = choice_diagnostics([(False, F(1, 2))])
        self.assertEqual(wrong["excess"], -1)
        selective = choice_diagnostics([(True, F(1, 2)), (None, F(1, 4))])
        self.assertEqual(selective, {"risk": 0, "coverage": F(1, 2), "excess": F(2, 5)})

    def test_missing_and_invalid_forecasts(self):
        self.assertIsNone(choice_diagnostics([])["excess"])
        for q in (True, -1, 1, None):
            with self.assertRaises(ValueError):
                choice_diagnostics([(True, q)])
        for vector, label in (([1, 1], 1), ([-1, 2], 1), ([1, 0], -1), ([1, 0], True)):
            with self.assertRaises(ValueError):
                brier(vector, label)


class CompletionProperties(unittest.TestCase):
    def test_recovery_is_one_completion_and_failure_costs_stay_in_denominator(self):
        m = task()
        good = point(m, {"B": UNKNOWN})
        bad = point(m, {"B": UNKNOWN, "retryB": {"B": "wrong"}})
        self.assertIs(good["accepted"], True)
        self.assertIs(bad["accepted"], False)
        self.assertEqual((good["accuracy"], bad["accuracy"]), (1, F(1, 2)))
        self.assertEqual(good["RR"], bad["RR"])
        self.assertIsNone(bad["experimental_eTPS"])
        self.assertEqual(bad["useful_per_second"], 0)
        self.assertIsNone(bad["wall_seconds_per_accepted"])
        totals = serial_work(iter([(good, True), (bad, False)]), planned=2)
        self.assertEqual(totals["acceptance_rate"], F(1, 2))
        self.assertEqual(totals["input_bytes_per_accepted"], 62)
        self.assertEqual(totals["wall_seconds_per_accepted"], 6)
        self.assertEqual(totals["useful_per_second"], F(1, 6))

    def test_no_recovery_policy_can_hide_failure_in_rr(self):
        m = task()
        for outcome in m["nodes"]["B"]["next"]:
            if outcome != "correct":
                m["nodes"]["B"]["next"][outcome] = "fail"
        del m["nodes"]["giveB"], m["nodes"]["retryB"]
        good = point(m, {})
        failed = point(m, {"B": {"B": "wrong"}}, tokens=1000)
        self.assertEqual((good["RR"], failed["RR"]), (0, 0))
        self.assertIs(failed["accepted"], False)
        self.assertIsNone(failed["experimental_eTPS"])
        self.assertEqual(failed["useful_per_second"], 0)

    def test_trusted_terminal_is_not_an_independent_correctness_check(self):
        m = task()
        m["nodes"]["retryB"]["next"]["incorrect"] = "pass"
        r = point(m, {"B": UNKNOWN, "retryB": {"B": "wrong"}})
        self.assertTrue(r["accepted"])  # Deliberately bad task declaration.
        self.assertIsNotNone(r["experimental_eTPS"])
        self.assertEqual((r["accuracy"], r["useful_per_second"]), (F(1, 2), 0))
        self.assertEqual(point(task(), {}, overhead=10)["useful_per_second"], F(1, 12))
        self.assertEqual(point(task(), {}, overhead=11)["useful_per_second"], 0)

    def test_no_imputation_for_missing_and_invalid_trials(self):
        m = task()
        record = trace(m, {})
        good = score(m, record)
        self.assertIsNone(serial_work([(good, True)], planned=2)["useful_per_second"])
        self.assertIsNone(serial_work([(good, None)], planned=1)["useful_per_second"])
        for wall in (0, None):
            self.assertIsNone(serial_work([(dict(good, wall_seconds=wall), True)],
                                          planned=1)["useful_per_second"])
        offline = score(m, dict(record, purpose="offline-verification"))
        self.assertIsNone(offline["TPS"])
        self.assertIsNone(offline["experimental_eTPS"])
        record["events"][0]["text"] += " "
        invalid = score(m, record)
        self.assertTrue(final_checks(record)[1])
        for key in ("RR", "accepted", "experimental_eTPS"):
            self.assertIsNone(invalid[key])
        self.assertIsNone(serial_work([(invalid, True)], planned=1)["useful_per_second"])

    def test_legacy_failure_can_outrank_success(self):
        def index(tps, failed):
            return legacy.calculate_etps(tps, legacy.TokenCounts(total=100),
                                         legacy.PenaltyRecord(task_failed=failed),
                                         legacy.ContinuityRecord()).etps
        self.assertEqual((index(100, True), index(40, False)), (50, 40))
