"""Assignment 002. Synthetic measurements and attacks on the observation boundary."""
from dataclasses import replace
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from experiments.frameworks.__main__ import exact, report
from experiments.frameworks.calibration import Opportunity, diagnostics
from experiments.frameworks.comparison import compare, disagreements, study
from experiments.frameworks.fixtures import DELIVERIES, POLICIES, simulate
from experiments.frameworks.measurement import Span, evaluate, occupied
from experiments.frameworks.workflows import BUDGET_MS, SLOTS, TASKS, verify_action


def measured(policy="direct", workflow="software"):
    return evaluate(workflow, simulate(workflow, policy))


def altered(policy="direct", index=0, **changes):
    trials = list(simulate("software", policy))
    trials[index] = replace(trials[index], **changes)
    return evaluate("software", trials)


class ComponentTests(unittest.TestCase):
    def test_linked_recovery_and_exact_bytes(self):
        r = measured("blind")
        self.assertEqual((r["first_hits"], r["final_hits"], r["accepted"]), (1, 4, 4))
        t = r["totals"]
        self.assertEqual((t["I"], t["R"], t["repair_bytes"]), (804, 18, 48))
        self.assertEqual(r["pooled_RR"], F(18, 804))
        self.assertEqual((t["interventions"], t["human_ms"], t["rework_tokens"]), (3, 5100, 120))
        self.assertEqual((t["rework_ms"], t["recovery_ms"], t["elapsed_ms"]), (3000, 8100, 20100))
        self.assertEqual((t["calls"], t["generation_ms"], t["output_tokens"]), (11, 11000, 440))
        self.assertEqual(r["bytes_per_accepted"], 201)

    def test_compaction_and_session_transitions(self):
        for flow in TASKS:
            with self.subTest(flow=flow):
                r = measured("mixed", flow)
                self.assertEqual(r["transitions"], {"held": 1, "lost": 1, "gained": 1, "missed_both": 1})
                self.assertEqual((r["continuity"], r["recovery_rate"]), (F(1, 2), F(1, 2)))
                self.assertEqual((r["recovered"], r["failed"]), (1, 1))
                t = r["totals"]
                if flow in ("software", "research"):
                    self.assertEqual((t["boundary_ms"], t["before_tokens"], t["after_tokens"]),
                                     (2000, 8192, 2048))
                else:
                    self.assertEqual((t["boundary_ms"], t["before_tokens"], t["after_tokens"]),
                                     (4000, None, None))

    def test_no_prior_success_cannot_demonstrate_continuity(self):
        trials = [replace(t, calls=(replace(t.calls[0], choice="last"), t.calls[1]))
                  for t in simulate("software", "direct")]
        r = evaluate("software", trials)
        self.assertEqual(r["transitions"]["gained"], 4)
        self.assertIsNone(r["continuity"])
        self.assertIsNone(r["recovery_rate"])

    def test_overlapping_lookups_never_add_to_wall_or_context_twice(self):
        self.assertEqual(occupied([Span(10, 15), Span(0, 5), Span(2, 6), Span(10, 12)]), 11)
        t = measured("retrieval")["totals"]
        self.assertEqual((t["retrieval_calls"], t["retrieval_ms"], t["retrieved_tokens"]), (8, 1600, 1024))
        self.assertEqual((t["context_tokens"], t["elapsed_ms"]), (11264, 13600))

    def test_human_review_and_action_rework_without_reconstruction(self):
        r = measured("revised")
        t = r["totals"]
        self.assertEqual((r["draft_action_hits"], r["action_hits"], r["verified"]), (0, 4, 4))
        self.assertEqual((t["R"], t["resupplies"], t["rework_tokens"]), (0, 0, 0))
        self.assertEqual((t["review_ms"], t["human_ms"], t["interventions"]), (4000, 4000, 4))
        self.assertEqual((t["rerun_ms"], t["revisions"], t["elapsed_ms"]), (3000, 4, 19000))
        self.assertEqual(r["goodput"], F(4, 19))
        self.assertEqual(r["TPS"], measured()["TPS"])
        rev = next(simulate("software", "revised")).revision
        invalid = altered("revised", revision=replace(rev, review=Span(0, 400)))
        self.assertIsNone(invalid["goodput"])

    def test_missing_usage_is_not_zero_or_a_reason_to_erase_work(self):
        first = next(simulate("software", "direct"))
        calls = (first.calls[0], replace(first.calls[1], output_tokens=None, context_tokens=None))
        r = altered(calls=calls, retrievals=None, retrieved_tokens=None)
        for key in ("output_tokens", "context_tokens", "retrieval_ms", "retrieval_calls", "retrieved_tokens"):
            self.assertIsNone(r["totals"][key])
        self.assertIsNone(r["TPS"])
        self.assertEqual(r["goodput"], F(1, 3))
        self.assertEqual(compare(r, measured()), "incomplete")
        self.assertIsNone(altered("defer", intervention=None)["totals"]["human_ms"])

    def test_tps_uses_pooled_generation_intervals(self):
        first = next(simulate("software", "direct"))
        calls = (replace(first.calls[0], generation=Span(0, 500)), first.calls[1])
        r = altered(calls=calls)
        self.assertEqual(r["TPS"], F(320000, 7500))
        self.assertEqual(r["goodput"], F(1, 3))

    def test_corrupt_intervals_branch_and_counters(self):
        first = next(simulate("software", "defer"))
        for mutation in (dict(intervention=Span(0, 1)), dict(boundary=Span(1000, 1800)),
                         dict(repair_text="free correction"), dict(calls=first.calls[:2]),
                         dict(compacted=(2048, -1)), dict(retrieved_tokens=True),
                         dict(retrievals=(Span(0, 50),)), dict(elapsed_ms=0),
                         dict(calls=(replace(first.calls[0], output_tokens=True), *first.calls[1:]))):
            with self.subTest(mutation=mutation):
                r = altered("defer", **mutation)
                self.assertEqual((r["valid"], r["attempted"], r["unobserved"]), (3, 4, 1))
                self.assertIn(0, r["issues"])
                self.assertIsNone(r["acceptance"])
                self.assertIsNone(r["goodput"])
                self.assertIsNone(r["choice"])


class GoodputTests(unittest.TestCase):
    def test_artifact_checks_reject_cross_slot_replay_and_type_coercion(self):
        for workflow in TASKS:
            for slot in SLOTS:
                with self.subTest(workflow=workflow, slot=slot):
                    artifacts = DELIVERIES[workflow]
                    self.assertTrue(verify_action(workflow, slot, artifacts[slot]))
                    self.assertFalse(verify_action(workflow, slot, artifacts[(slot + 1) % 4]))
                    self.assertFalse(verify_action(workflow, slot, artifacts[slot] + ("extra",)))
        self.assertFalse(verify_action("software", 0, (8, True, 3)))
        self.assertFalse(verify_action("research", 0, (6.0, 30, "S1", "S3")))

    def test_wrong_action_and_late_completion_do_not_earn_credit(self):
        for flow in TASKS:
            for policy in ("fast-fault", "late"):
                r = measured(policy, flow)
                self.assertEqual((r["accepted"], r["verified"], r["goodput"]), (4, 0, 0))
                self.assertEqual(r["deadline_misses"], 4 if policy == "late" else 0)
                self.assertEqual(r["action_hits"], 4 if policy == "late" else 0)
        self.assertEqual(altered(index=3, elapsed_ms=BUDGET_MS)["verified"], 4)
        self.assertEqual(altered(index=3, elapsed_ms=BUDGET_MS + 1)["verified"], 3)

    def test_failed_time_and_retries_are_retained(self):
        r = measured("mixed")
        self.assertEqual(r["mean_accepted_ms"], 3900)
        self.assertEqual(r["ms_per_accepted"], F(17300, 3))
        self.assertEqual(r["goodput"], F(3000, 17300))
        self.assertEqual(r["action_hits"], 4)
        self.assertEqual(r["verified"], 3)
        stale = measured("stale")
        self.assertEqual(stale["goodput"], 0)
        self.assertIsNone(stale["ms_per_accepted"])
        self.assertIsNone(stale["bytes_per_accepted"])

    def test_missing_receipt_and_clock_stay_unavailable(self):
        for key, reason in (("artifact", "action"), ("elapsed_ms", "elapsed_ms")):
            r = altered(**{key: None})
            self.assertIsNone(r["verified"])
            self.assertIsNone(r["goodput"])
            self.assertEqual(r["goodput_unavailable"], {0: [reason]})
            self.assertEqual(r["acceptance"], 1)
            self.assertEqual(compare(measured(), r), "incomplete")

    def test_no_cherry_picking_or_duplicate_credit(self):
        trials = list(simulate("software", "mixed"))
        del trials[1]  # Drop the failed task.
        r = evaluate("software", trials)
        self.assertEqual((r["attempted"], r["accepted"], r["issues"]), (3, 3, {1: "unattempted"}))
        self.assertIsNone(r["goodput"])
        self.assertIsNone(r["pooled_RR"])
        self.assertEqual(compare(r, measured()), "incomplete")
        self.assertIsNone(evaluate("software", [])["goodput"])
        for extra in (trials[0], replace(trials[0], slot=True), replace(trials[0], slot=4),
                      replace(trials[0], workflow="research")):
            with self.assertRaises(ValueError):
                evaluate("software", trials + [extra])

    def test_overlap_cannot_inflate_serial_rate(self):
        r = altered(index=1, start_ms=2999)
        self.assertEqual(r["issues"], {1: "nonserial_schedule"})
        self.assertIsNone(r["goodput"])


class ConfidenceTests(unittest.TestCase):
    def test_equal_choices_with_different_confidence(self):
        blind, certain = (measured(p)["choice"] for p in ("blind", "confident"))
        for r in (blind, certain):
            self.assertEqual((r["coverage"], r["risk"], r["excess"]), (1, F(3, 4), 0))
        self.assertEqual((blind["brier"], blind["ece"]), (F(3, 4), 0))
        self.assertEqual((certain["brier"], certain["ece"]), (F(3, 2), F(3, 4)))

    def test_deferral_and_below_chance(self):
        defer = measured("defer")["choice"]
        self.assertEqual((defer["opportunities"], defer["answered"], defer["coverage"]), (4, 0, 0))
        self.assertIsNone(defer["risk"])
        self.assertEqual((defer["excess"], defer["brier"]), (0, F(3, 4)))
        self.assertTrue(all(p["risk"] is None for p in defer["curve"]))
        self.assertEqual(measured("stale")["choice"]["excess"], F(-1, 3))
        selective = measured("selective")["choice"]
        self.assertEqual((selective["risk"], selective["coverage"], selective["excess"]),
                         (0, F(1, 2), F(1, 2)))

    def test_bin_edges_and_risk_at_fixed_thresholds(self):
        c = measured("mixed")["choice"]
        self.assertEqual([b["n"] for b in c["bins"]], [0, 0, 1, 3])
        self.assertIsNone(c["bins"][0]["accuracy"])
        self.assertEqual((c["ece"], c["brier"]), (F(1, 4), F(5, 8)))
        self.assertEqual([p["answered"] for p in c["curve"]], [4, 4, 3, 1])
        self.assertEqual([p["risk"] for p in c["curve"]], [F(1, 2), F(1, 2), F(1, 3), 0])

    def test_top_label_and_chosen_action_are_distinct(self):
        c = diagnostics([Opportunity(0, 1, 2, F(1, 2), (1, 0))])
        self.assertEqual((c["ece"], c["risk"]), (0, 1))
        self.assertEqual(c["curve"][-1]["coverage"], 0)

    def test_absent_or_invalid_forecasts_cannot_remove_failures(self):
        r = altered("mixed", index=1, forecast=None)
        self.assertEqual(r["choice"]["forecast_count"], 3)
        self.assertIsNone(r["choice"]["ece"])
        self.assertIsNone(r["choice"]["brier"])
        self.assertEqual(r["choice"]["coverage"], 1)
        for bad in ((1, 1, 0, 0), (True, 0, 0, 0), (1, 0), 1):
            r = altered("mixed", index=1, forecast=bad)
            self.assertIsNone(r["choice"])
            self.assertTrue(r["choice_unavailable"])
            self.assertEqual(r["goodput"], F(30, 173))

    def test_null_is_declared_per_opportunity(self):
        a = Opportunity(0, 0, 2, F(3, 4), None)
        self.assertEqual(diagnostics([a, a, a, replace(a, truth=1)])["excess"], 0)
        for bad in (replace(a, answer=True), replace(a, truth=None), replace(a, null=1),
                    replace(a, truth=2), replace(a, options=1)):
            with self.assertRaises(ValueError):
                diagnostics([bad])


class ComparisonTests(unittest.TestCase):
    def test_no_identity_bonus_and_no_cross_workflow_order(self):
        observations = list(simulate("handoff", "direct"))
        arms = {name: evaluate("handoff", observations) for name in ("control", "Nyx")}
        self.assertEqual(arms["Nyx"], arms["control"])
        self.assertEqual(compare(*arms.values()), "tie")
        arms["Nyx"] = measured("redundant", "handoff")
        self.assertEqual(compare(*arms.values()), "left")
        with self.assertRaises(ValueError):
            compare(arms["Nyx"], measured("direct", "software"))

    def test_incompatible_designs_cannot_be_pooled_by_baseline_comparison(self):
        base = measured()
        incompatible = measured()
        incompatible["slots"][0]["spec"] = "different"
        for other in (incompatible, dict(base, budget_ms=1000)):
            with self.assertRaises(ValueError):
                compare(base, other)
            with self.assertRaises(ValueError):
                dict(disagreements({"a": base, "b": other}))
        incomplete = altered(artifact=None)
        counts = dict(disagreements({"a": base, "b": incomplete}))
        self.assertTrue(all(c["unavailable"] == 1 for c in counts.values()))

    def test_retrieval_can_help_or_hurt(self):
        direct, redundant, retrieval, lost = (measured(p) for p in ("direct", "redundant", "retrieval", "defer"))
        self.assertEqual(compare(direct, redundant), "left")
        self.assertGreater(retrieval["goodput"], lost["goodput"])
        self.assertLess(retrieval["totals"]["human_ms"], lost["totals"]["human_ms"])
        self.assertEqual(compare(retrieval, lost), "tradeoff")
        fault = measured("fast-fault")
        self.assertGreater(fault["TPS"], direct["TPS"])
        self.assertLess(fault["goodput"], direct["goodput"])
        self.assertEqual(compare(direct, fault), "tradeoff")

    def test_full_sweep_and_machine_readable_results(self):
        data = study()
        for workflow, arms in data.items():
            self.assertEqual(tuple(arms), POLICIES)
            for r in arms.values():
                self.assertEqual((r["workflow"], r["planned"], r["valid"]), (workflow, 4, 4))
                self.assertFalse(r["goodput_unavailable"])
            counts = dict(disagreements(arms))
            self.assertTrue(all(sum(c.values()) == 66 for c in counts.values()))
            self.assertEqual(counts["TPS"]["reverse"], 9)
        raw = json.loads(json.dumps(data, default=exact, allow_nan=False))
        self.assertEqual(raw["software"]["direct"]["goodput"], {"numerator": 1, "denominator": 3})

    def test_checked_in_report(self):
        path = Path(__file__).resolve().parents[1] / "docs/frameworks/RESULTS.md"
        self.assertEqual(path.read_text(encoding="utf-8"), "\n\n".join(report()) + "\n")
