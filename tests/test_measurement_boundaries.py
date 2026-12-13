"""Synthetic regressions for admission and pure scoring, including legacy replay."""
import unittest
from fractions import Fraction

from etps_v02.scorer import InvalidRecord, score, validate
from etps_v02.workload import validate_bundle
from test_v02_runner import bundle
from test_v02_scorer import fixture, replay, user


class MeasurementBoundaries(unittest.TestCase):
    def test_nonterminal_cannot_shadow_trial_end(self):
        m = fixture()
        m["nodes"]["intro"]["next"] = "$trial_end"
        m["nodes"]["$trial_end"] = user("?", "p1")
        with self.assertRaisesRegex(InvalidRecord, "trial_end"):
            validate_bundle(*bundle(m))
        # Preserve the old arithmetic and expose why it cannot support a new comparison.
        validate_bundle(*bundle(m), authoring=False)
        old = score(m, replay(m))
        self.assertEqual((old["R"], old["retention"]), (0, None))
        self.assertIn({"code": "trial_end_collision", "obligation": "db"},
                      old["authoring_findings"])
        m["nodes"]["intro"]["next"] = "question"
        m["nodes"]["question"] = m["nodes"].pop("$trial_end")
        self.assertEqual(validate(m), [])
        current = score(m, replay(m))
        self.assertEqual((current["R"], current["RR"], current["retention"]),
                         (15, Fraction(15, 41), 0))

    def test_actual_terminal_is_unambiguous(self):
        m = fixture()
        m["nodes"]["$trial_end"] = m["nodes"].pop("pass")
        for node in ("p1", "p2"):
            m["nodes"][node]["next"]["correct"] = "$trial_end"
        self.assertEqual(validate(m), [])
        self.assertEqual(score(m, replay(m))["R"], 15)

    def test_malformed_decode_container_is_a_record_error(self):
        m = fixture()
        record = dict(replay(m), timing_convention="decode-v1")
        for malformed in (False, 2, [], "bad", None):
            with self.subTest(malformed=malformed):
                record["events"][1]["timing"] = malformed
                with self.assertRaisesRegex(InvalidRecord, r"events\[1\].timing"):
                    score(m, record)

    def test_absent_decode_measurement_does_not_fall_back_to_generation(self):
        m = fixture()
        record = dict(replay(m), timing_convention="decode-v1")
        record["events"][1]["timing"] = {"decode_generation": {"tokens": 8, "seconds": 1}}
        for missing in ({}, {"timing": {}}, {"timing": {"decode_generation": None}}):
            record["events"][3].update(missing)
            result = score(m, record)
            self.assertTrue(result["accepted"])
            self.assertEqual(result["throughput_unavailable_reason"], "decode_timing_unavailable")
            self.assertIsNone(result["TPS"])
            self.assertIsNone(result["experimental_eTPS"])
