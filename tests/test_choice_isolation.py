"""An optional forecast cannot erase an observed failure or create task credit."""
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from unittest import TestCase

from experiments.frameworks.calibration import Opportunity, diagnostics
from experiments.instrumentation.journal import Recorder, measure, validate
from experiments.operations.controller import Controller, Slot, Submission, Window

POLICY = dict(task="trial", opportunities=[dict(options=2, truth=0, null_per_mille=500)],
              deadline_ms=10, kind="sha256", expected_sha256=sha256(b"ok").hexdigest())


def journal(payload, delivered=None):
    terminal = (dict(type="failed") if delivered is None else
                dict(type="completed", accepted=True, delivered_sha256=sha256(delivered).hexdigest()))
    return [dict(seq=0, at_ns=0, task="trial", type="started"),
            dict(seq=1, at_ns=1, task="trial", type="choice", **payload),
            dict(seq=2, at_ns=2, task="trial", **terminal)]


class IsolationTests(TestCase):
    def test_invalid_optional_payload_never_changes_v_or_g(self):
        malformed = [{}, dict(answer=True), dict(answer=2), dict(answer=-1)]
        malformed.extend(dict(answer=0, forecast=f) for f in
                         ([-1, 1001], [800, 800], [True, 999], "secret", [1.0, 999], [1000], {}))
        for artifact, units in ((None, 0), (b"ok", 1), (b"wrong", 0)):
            good = measure(journal(dict(answer=0, forecast=[500, 500]), artifact),
                           policy=POLICY, artifact=artifact)
            for fields in malformed:
                with self.subTest(artifact=artifact, fields=fields):
                    result = measure(journal(fields, artifact), policy=POLICY, artifact=artifact)
                    self.assertEqual(result["V"], good["V"])
                    self.assertEqual(result["G"], good["G"])
                    self.assertEqual(result["G"]["units"]["value"], units)
                    self.assertEqual(result["C"]["reason"], "invalid_choice_evidence")

    def test_failure_still_occupies_controller_window(self):
        slot = Slot("trial", "a", "clock", ("s",), 5, lambda raw: raw == b"ok", choices=((0, 2, 500),))
        c = Controller([slot], [Window("clock", 0, 10)])
        c.submit(Submission("trial", "a", "clock", ("s",), tuple(journal(dict(answer=0, forecast=[-1, 1001])))))
        result = c.report()["clock"]
        self.assertEqual(result["issues"], {})
        self.assertEqual(result["occupied_ns"]["value"], 2)
        self.assertEqual(result["goodput"]["value"], 0)
        self.assertIsNone(result["tasks"][0]["C"]["value"])

    def test_strict_capture_and_structural_validation(self):
        stream = StringIO()
        recorder = Recorder("trial", stream, clock=lambda: 1)
        for fields in ({}, dict(answer=True), dict(answer=0, forecast=[-1, 1001])):
            with self.assertRaises(ValueError):
                recorder.emit("choice", **fields)
            with self.assertRaises(ValueError):
                validate(journal(fields))
        self.assertEqual(len(stream.getvalue().splitlines()), 1)
        rows = journal(dict(answer=True))
        for mutation in (dict(seq=3), dict(at_ns=3), dict(task="wrong"), dict(text="unknown")):
            bad = deepcopy(rows)
            bad[1].update(mutation)
            with self.assertRaises(ValueError):
                measure(bad, policy=POLICY)
        deferral = measure(journal(dict(answer=None)), policy=POLICY)
        self.assertEqual(deferral["C"]["value"]["coverage"], 0)

    def test_pooled_calibration_can_hide_label_conditional_error(self):
        high, low = F(3, 4), F(1, 4)
        hits = [Opportunity(0, 0, 2, F(1, 2), (high, low))]*3
        miss = [Opportunity(0, 1, 2, F(1, 2), (low, high))]
        self.assertEqual(diagnostics(hits+miss)["ece"], 0)
        self.assertEqual(diagnostics(hits)["ece"], low)
        self.assertEqual(diagnostics(miss)["ece"], high)
