"""Recovery is an offline operation, including for rejected outputs and interrupted exports."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from experiments.applications import bundle, provenance
from experiments.applications import harness as h


def rewrite(records):
    previous = raw = b""
    for entry in records:
        previous, line = bundle.frame(previous, entry)
        raw += line
    return raw


class RecoveryTests(TestCase):
    @classmethod
    def setUpClass(cls):
        with TemporaryDirectory() as temp:
            dest = Path(temp) / "trial"
            bundle.create(dest)
            cls.files = {p.name: p.read_bytes() for p in dest.iterdir()}
            cls.raw = cls.files[bundle.JOURNAL]
            cls.records = [json.loads(line[65:]) for line in cls.raw.splitlines()]
            cls.receipt = bundle.check(dest)

    def test_producer_identity_is_diagnostic_and_never_rewritten(self):
        records = deepcopy(self.records)
        runtime = records[0]["context"]["runtime"]
        runtime["python"] = "previous"
        files = runtime["module_sha256"]
        files["experiments/applications/harness.py"] = "0"*64
        with self.assertRaisesRegex(ValueError, "source identity"):
            bundle.replay(rewrite(records))
        runtime["source_sha256"] = provenance.fingerprint(files)
        messages = []
        replayed, _, _ = bundle.replay(rewrite(records), notify=messages.append)
        self.assertEqual(replayed["runtime"], runtime)
        self.assertIn("different (1 changed)", messages[0])
        self.assertIn("python", messages[0])
        del runtime["source_sha256"], runtime["module_sha256"]
        older, _, _ = bundle.replay(rewrite(records), notify=messages.append)
        self.assertIn("unavailable", messages[-1])
        self.assertNotIn("source_sha256", older["runtime"])

    def test_inventory_line_endings_and_source_change(self):
        with TemporaryDirectory() as tmp, patch.object(provenance, "ROOT", Path(tmp).resolve()), \
                patch.object(provenance, "MODULES", {"lib": "fixture"}):
            path = provenance.ROOT / "lib/fixture.py"
            path.parent.mkdir()
            path.write_bytes(b"x = 1\r\n")
            windows = provenance.runtime()["source_sha256"]
            path.write_bytes(b"x = 1\n")
            self.assertEqual(provenance.runtime()["source_sha256"], windows)
            path.write_bytes(b"x = 2\n")
            self.assertNotEqual(provenance.runtime()["source_sha256"], windows)

    def test_replay_never_launches_and_recovers_rejected_outputs(self):
        with TemporaryDirectory() as temp, patch("subprocess.Popen", side_effect=AssertionError):
            src, target = Path(temp) / "source", Path(temp) / "target"
            src.mkdir()
            (src / bundle.JOURNAL).write_bytes(self.raw)
            bundle.create(target, src)
            self.assertEqual(bundle.check(target), self.receipt)
            self.assertEqual({p.name: p.read_bytes() for p in target.iterdir()}, self.files)
            self.assertNotIn("wrong.txt", self.files)
            self.assertNotIn(b"output_b64", self.files["index.html"])
            with self.assertRaises(FileExistsError):
                bundle.create(target, src)
            with self.assertRaises(ValueError):
                bundle.create(src / "nested", src)

    def test_interrupted_record_withholds_elapsed_even_when_last_task_present(self):
        for n in (2, 5, len(self.records)-1):
            raw = rewrite(self.records[:n])+b"half-written"
            data, _, _ = bundle.replay(raw)
            app = data["applications"]
            self.assertTrue(app["interrupted"])
            self.assertIsNone(app["goodput"])
            self.assertIsNone(app["elapsed_ns"])
            self.assertEqual(len(app["tasks"]), n-2)
            self.assertIn(b"Interrupted run", dict(bundle.outputs(raw))["index.html"])

    def test_complete_frame_corruption_and_selection_fail(self):
        records = self.records
        for bad in (self.raw+b"data", self.raw.replace(b"software", b"softwAre", 1),
                    rewrite(records[:3]+records[4:]), rewrite(records[:3]+records[2:-2]+records[-1:]),
                    rewrite([*records[:2], records[2], records[2]])):
            with self.assertRaises(ValueError):
                bundle.replay(bad)

    def test_rechained_contradictions_and_counterfeit_success(self):
        for task, edit in (
                ("interrupt", lambda r: r.update(state="verified", units=1, mode="unattended script")),
                ("software", lambda r: r["attempts"][0]["calls"][1].update(code=9)),
                ("software", lambda r: r["attempts"][0]["calls"][0].update(start_ns=True)),
                ("software", lambda r: r["attempts"][0].update(proof={})),
                ("external", lambda r: r["attempts"][0].update(retrieval_ns=[0]*3)),
                ("interrupt", lambda r: r["attempts"][0].update(artifact_base64="AA==")),
                ("wrong", lambda r: r["attempts"][0]["calls"][0].update(output_b64="AA==")),
                ("extract", lambda r: r.update(retries=4))):
            records = deepcopy(self.records)
            row = next(o["row"] for o in records if o.get("row", {}).get("task") == task)
            edit(row)
            if task == "interrupt":
                row["attempts"][0]["state"] = "verified"
            with self.subTest(task=task), self.assertRaises((KeyError, ValueError)):
                bundle.replay(rewrite(records))

    def test_digest_agreement_alone_cannot_validate_a_wrong_answer(self):
        records = deepcopy(self.records)
        row = next(o["row"] for o in records if o.get("row", {}).get("task") == "extract")
        attempt = row["attempts"][0]
        digest = sha256(b"[]").hexdigest()
        attempt.update(sha256=digest, bytes=2, artifact_base64="W10=")
        attempt["calls"][0]["sha256"] = digest
        with self.assertRaisesRegex(ValueError, "artifact predicate"):
            bundle.replay(rewrite(records))

    def test_html_failure_preserves_json_and_journal(self):
        with TemporaryDirectory() as temp, patch.object(bundle, "html", side_effect=OSError):
            src, dest = Path(temp) / "source", Path(temp) / "dest"
            src.mkdir()
            (src / bundle.JOURNAL).write_bytes(self.raw)
            with self.assertRaises(OSError):
                bundle.create(dest, src)
            self.assertEqual((dest / "report.json").read_bytes(), self.files["report.json"])
            self.assertEqual((dest / bundle.JOURNAL).read_bytes(), self.raw)
            self.assertFalse((dest / "receipt.txt").exists())

    def test_check_detects_modified_report_artifact_and_extra_file(self):
        with TemporaryDirectory() as temp:
            dest = Path(temp)
            for name, content in self.files.items():
                (dest / name).write_bytes(content)
            for name in ("software.txt", "index.html", "report.json", "receipt.txt", "unplanned"):
                (dest / name).write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    bundle.check(dest)
                if name in self.files:
                    (dest / name).write_bytes(self.files[name])

    def test_late_io_failure_keeps_started_work(self):
        launch = h._launch

        def fail_after_patch(folder, action, session, design):
            if action == "regression":
                raise OSError("disposable test")
            return launch(folder, action, session, design)

        with patch.object(h, "_launch", fail_after_patch):
            row = h.run_task("software")
        self.assertIsNone(row["units"])
        self.assertEqual(row["attempts"][0]["calls"][0]["action"], "patch")
        h.check_row(row, outputs=True)


    def test_cleanup_failure_after_delivery_does_not_break_replay(self):
        class BrokenCleanup(TemporaryDirectory):
            def __exit__(self, *args):
                super().__exit__(*args)
                raise OSError("cleanup")

        with patch.object(h, "TemporaryDirectory", BrokenCleanup):
            row = h.run_task("extract")
        self.assertEqual(row["state"], "incomplete")
        h.check_row(row, outputs=True)
        self.assertIn("output_b64", row["attempts"][0]["calls"][0])
