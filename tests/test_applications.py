"""Offline application execution, independent acceptance and manipulation tests."""
import base64
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from experiments.applications import harness as h
from experiments.applications.geometry import Design, inspect_mesh
from experiments.applications.nyx_smoke import check, stage
from experiments.applications.report import html
from experiments.applications.storage import evaluate, query, retrieve, seed
from experiments.applications.telemetry import codex_export, mock_projections, project


class Execution(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_data = h.run()
        cls.tasks = {r["task"]: r for r in cls.run_data["tasks"]}

    def test_real_processes_and_plan(self):
        self.assertEqual(tuple(self.tasks), h.PLAN)
        for name in ("sqlite", "transitions", "external", "software", "extract", "pool"):
            t = self.tasks[name]
            self.assertEqual(t["state"], "verified", t)
            a = t["attempts"][0]
            self.assertEqual(sha256(base64.b64decode(a["artifact_base64"])).hexdigest(), a["sha256"])
            for c in a["calls"]:
                self.assertEqual(c["code"], 0)
                self.assertTrue(t["start_ns"] <= c["start_ns"] < c["end_ns"] <= t["end_ns"])
                if sys.platform == "linux":
                    self.assertGreater(c["peak_rss_bytes"], 0)
                    self.assertGreaterEqual(c["cpu_ns"], 0)
        self.assertIn(self.tasks["fts5"]["state"], ("verified", "unavailable"))
        self.assertEqual(self.tasks["chronological"]["state"], "rejected")
        self.assertEqual(self.tasks["wrong"]["state"], "rejected")
        self.assertEqual(self.tasks["interrupt"]["attempts"][0]["calls"][0]["code"], 9)
        self.assertEqual(len(self.tasks["software"]["attempts"][0]["calls"]), 2)
        for name in ("sqlite", "external", "transitions"):
            a = self.tasks[name]["attempts"][0]
            self.assertEqual(len(a["calls"]), 2)
            self.assertEqual(len(a["retrieval_ns"]), 3)
        self.assertTrue(all(n > 0 for n in self.tasks["external"]["attempts"][0]["response_bytes"]))

    def test_concurrent_failure_denominator(self):
        report = self.run_data
        self.assertLessEqual(report["occupied_ns"], report["elapsed_ns"])
        if report["unavailable"]:
            self.assertIsNone(report["goodput"])
        else:
            self.assertEqual(report["goodput"] * report["elapsed_ns"], 9*10**9)
        self.assertEqual(self.tasks["interrupt"]["units"], 0)

    def test_cannot_omit_or_inflate(self):
        r = self.run_data
        rows = r["tasks"]
        for attack in (rows[:-1], rows[::-1], [*rows[:-1], dict(rows[-1], units=9)],
                       [dict(rows[0], session=rows[1]["session"]), *rows[1:]],
                       [dict(rows[0], units=True), *rows[1:]],
                       [dict(rows[0], elapsed_ns=0), *rows[1:]]):
            with self.assertRaises(ValueError):
                h.summarize(attack, r["start_ns"], r["end_ns"])

    def test_interrupted_collection_suppresses_rate(self):
        r = self.run_data
        rows = deepcopy(r["tasks"])
        rows[0].update(state="incomplete", units=None, mode=None, attempts=[{"state": "incomplete", "calls": []}])
        self.assertIsNone(h.summarize(rows, r["start_ns"], r["end_ns"])["goodput"])

    def test_timeout_and_missing_output(self):
        self.assertEqual(h.run_task("missing")["state"], "bad_delivery")
        row = h.run_task("hang")
        self.assertEqual(row["state"], "timeout")
        self.assertIsNotNone(row["attempts"][0]["calls"][0]["code"])
        self.assertEqual(row["units"], 0)

    def test_command_boundary(self):
        with patch("subprocess.Popen") as launch:
            for action in ("", "python", "pool --help", "../worker.py", "seed-unknown"):
                with self.assertRaises(ValueError):
                    h.run_task(action)
            launch.assert_not_called()
        self.assertNotIn("PYTHONPATH", h.child_env(Path(".")))

    def test_software_and_research_independent_checks(self):
        self.assertIsNone(h.verify("software", h.SOURCE, "id"))
        self.assertIsNone(h.verify("pool", b'{"hits":9,"total":30,"citations":["retracted"]}', "id"))
        self.assertIsNone(h.verify("extract", b'[["alpha, east",7],["zero",false]]', "id"))
        self.assertIsNone(h.verify("wrong", b'{"success":true}', "id"))

    def test_unexecutable_renderer_is_unavailable(self):
        with patch.object(h.os, "access", return_value=False):
            self.assertFalse(h.cad_available())

    def test_missing_cad_is_not_zero(self):
        with patch.object(h, "SCAD", Path("nonexistent-cad-tool")):
            self.assertIsNone(h.run_task("cad")["units"])

    @unittest.skipUnless(h.cad_available(), "no approved OpenSCAD installation")
    def test_real_geometry_retry_and_mutations(self):
        cad = self.tasks["cad"]
        self.assertEqual(cad["retries"], 1)
        self.assertEqual(cad["attempts"][0]["state"], "rejected")
        for name, volume in (("cad", 6696), ("cad-wide", 15616)):
            a = self.tasks[name]["attempts"][-1]
            self.assertEqual(a["proof"]["volume_mm3"], volume)
            raw = base64.b64decode(a["artifact_base64"])
            lines = raw.splitlines()
            for bad in (raw[:-60], raw.replace(b"vertex ", b"vertex nan ", 1),
                        raw.replace(b"facet normal", b"bad", 1),
                        b"\n".join(lines[:1]+lines[8:15]+lines[8:]),
                        raw.replace(b"\n", b"\v")):
                self.assertIsNone(inspect_mesh(bad, h.DESIGNS[name]))
            self.assertIsNone(inspect_mesh(raw, Design(gap=3)))

    def test_checked_in_evidence_replays_without_openscad(self):
        folder = Path(__file__).resolve().parents[1] / "docs/applications"
        sample = json.loads((folder/"observations.json").read_bytes())["applications"]
        r = h.summarize(sample["tasks"], sample["start_ns"], sample["end_ns"])
        self.assertEqual(r["goodput"] * sample["elapsed_ns"], 9*10**9)
        self.assertEqual(r["occupied_ns"], sample["occupied_ns"])
        cad = next(t for t in r["tasks"] if t["task"] == "cad")
        result = cad["attempts"][-1]
        raw = (folder/"pair.stl").read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(sha256(raw).hexdigest(), result["sha256"])
        self.assertEqual(inspect_mesh(raw, Design()), result["proof"])
        self.assertIsNone(inspect_mesh(raw, Design(gap=2)))
        self.assertIsNone(inspect_mesh(raw.replace(b"vertex ", b"vertex inf ", 1), Design()))

    def test_design_bounds(self):
        for d in (Design(gap=0), Design(width=True), Design(pin=24), Design(thickness=0),
                  Design(width=1000), Design(gap=1.0)):
            with self.assertRaises(ValueError):
                d.program()

    def test_export_fresh_directory_and_escape(self):
        with TemporaryDirectory() as parent:
            dest = Path(parent) / "run"
            cmd = [sys.executable, "-B", "-m", "experiments.applications", str(dest)]
            subprocess.run(cmd, check=True, capture_output=True)
            data = json.loads((dest/"report.json").read_bytes())
            page = (dest/"index.html").read_text(encoding="utf-8")
            self.assertEqual(html(data), page)
            self.assertNotIn("artifact_base64", page)
            self.assertNotIn("<script", page)
            self.assertIn("Content-Security-Policy", page)
            proof = data["applications"]["tasks"][0]["attempts"][0]
            self.assertEqual(sha256((dest/"software.txt").read_bytes()).hexdigest(), proof["sha256"])
            data["applications"]["tasks"][0]["task"] = "<script>alert(1)</script>"
            self.assertNotIn("<script>", html(data))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)


class StoreTests(unittest.TestCase):
    def test_unknown_mode_never_silently_falls_back(self):
        for fn, args in ((evaluate, ("typo", "s")), (seed, ("typo", "s")), (retrieve, ("typo", "s", 2))):
            with self.assertRaises(ValueError):
                fn(*args)

    def test_miss_is_not_deletion(self):
        for answers in ([[2, "blue"], None, [4, "green"]], [[2, "blue"], [3.0, None], [4, "green"]]):
            raw = json.dumps({"session": "s", "answers": answers}).encode()
            self.assertIsNone(h.verify("sqlite", raw, "s"))

    def test_external_adapter_and_binding(self):
        class Service:
            def exchange(self, request):
                d = json.loads(request)
                value = {2: [2, "blue"], 3: [3, None], 6: [4, "green"]}[d["through"]]
                return json.dumps(dict(d, complete=True, value=value)).encode()+b"\n"
        data = evaluate("external", "s", service=Service())
        self.assertIsNotNone(h.verify("external", json.dumps(data).encode(), "s"))
        self.assertIsNone(h.verify("external", json.dumps(data).encode(), "another"))
        for change in (lambda r: r.rstrip(), lambda r: r+r, lambda r: r.replace(b'"s"', b'"other"'),
                       lambda r: r.replace(b"true", b"1"), lambda r: r.replace(b"blue", b"fake"),
                       lambda r: r.replace(b"{", b'{"key":"finish",')):
            class Broken(Service):
                def exchange(self, request):
                    return change(super().exchange(request))
            with self.assertRaises(ValueError):
                query(Broken(), "s", 2)

    def test_malformed_delivery_retains_calls_and_bad_telemetry_withheld(self):
        for payload in (b'{', b'{"k":0,"k":1}', json.dumps(dict(
                session="s", answers=[[2, "blue"], [3, None], [4, "green"]],
                retrieval_ns=[-1, 10, 40], response_bytes=[True]*3)).encode()):
            def launch(folder, *args):
                (folder/"result").write_bytes(payload)
                return dict(state="exited", elapsed_ns=50)
            with TemporaryDirectory() as tmp, patch.object(h, "_launch", launch):
                a = h._attempt("external", [("external", None)], "s", Path(tmp))
            self.assertEqual(len(a["calls"]), 1)
            self.assertIsNone(a["retrieval_ns"])
            self.assertIsNone(a["response_bytes"])
            self.assertEqual(a["state"], "verified" if b"answers" in payload else "rejected")

    def test_unpinned_bundle_rejected(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"src/nyx").mkdir(parents=True)
            with self.assertRaises(ValueError):
                stage(root, root/"other")

    def test_smoke_requires_valid_provenance(self):
        for digest in ("a"*64, None):
            item = json.dumps(dict(subject_id="sample", property_id="length-mm", value="27",
                                   support=[dict(event_id="reading", event_hash=digest)]))
            writes = [dict(status="ok"), dict(status="ok", committed=dict(event_hash=digest))]
            meta = dict(status="ok", complete=True, stale=False)
            sessions = dict(meta, sessions={"ingest": ["label", "reading"]})
            reply = dict(meta, returned=1, truncated=False, context=item, utf8_bytes=len(item))
            if digest:
                self.assertEqual(check(writes, [sessions, reply]), len(item))
                for edit in (dict(returned=True), dict(utf8_bytes=-1), dict(stale=True), dict(truncated=True)):
                    with self.assertRaises(ValueError):
                        check(writes, [sessions, dict(reply, **edit)])
            else:
                with self.assertRaises(ValueError):
                    check(writes, [sessions, reply])


class TelemetryTests(unittest.TestCase):
    def test_mock_routes_and_absent_counters(self):
        rows = mock_projections()
        self.assertEqual(rows["llama.cpp"]["prompt_ns"]["value"], 75500000)
        self.assertEqual(rows["ollama"]["generation_tps"]["value"], 20)
        self.assertEqual(rows["lm-studio"]["reported_tps"]["value"], 20)
        self.assertIsNone(rows["openai-compatible"]["generation_ns"]["value"])
        for row in rows.values():
            for field in ("placement", "vram_bytes", "allocated_bytes", "task_ns", "context_limit"):
                self.assertEqual(row[field]["status"], "unavailable")

    def test_explicit_observer_match(self):
        sample = dict(provider="ollama", request_id="r", placement="mixed", context_limit=4096,
                      vram_bytes=512, allocated_bytes=1024, retrieval_ns=8, task_ns=76)
        row = project("ollama", "r", {"done": True}, sample=sample)
        for key in ("context_limit", "placement", "allocated_bytes", "retrieval_ns", "task_ns"):
            self.assertEqual(row[key]["value"], sample[key])
        with self.assertRaises(ValueError):
            project("ollama", "wrong", {"done": True}, sample=sample)

    def test_reject_chunks_malformed_and_bad_units(self):
        for provider, data in (("ollama", dict(done=False)), ("ollama", dict(done=True, eval_count=True)),
                               ("ollama", dict(done=True, eval_duration=4, total_duration=3)),
                               ("llama.cpp", dict(stop=True, timings=dict(prompt_ms=-1))),
                               ("lm-studio", {"choices": [{"message": None, "finish_reason": False}]}),
                               ("openai-compatible", {"choices": [{"delta": {}}]}),
                               ("openai-compatible", {"choices": [{"message": {}, "finish_reason": "stop"}],
                                                      "usage": []})):
            with self.assertRaises(ValueError):
                project(provider, "r", data)
        missing = project("ollama", "r", dict(done=True, eval_duration=0, eval_count=99))
        self.assertIsNone(missing["generation_tps"]["value"])

    def test_authorized_disposable_codex_only(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"mock.jsonl"
            with self.assertRaisesRegex(ValueError, "permission"):
                codex_export(path)
            data = dict(timestamp="2026-01-01T00:00:00Z", type="event_msg",
                        payload=dict(type="user_message", message="private-marker"))
            path.write_text(json.dumps(data)+"\n", encoding="utf-8")
            report = codex_export(path, authorized=True)
            self.assertEqual(report["user_messages"]["value"], 1)
            self.assertIsNone(report["autonomy"]["value"])
            self.assertNotIn("private-marker", str(report))
