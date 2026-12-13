"""Build two portable previews. Exercise only trusted output under isolated Python."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from experiments.applications.provenance import runtime
from tools.build_application_kit import build


class KitTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.lab = Path(temp.name)
        self.archive = self.lab / "app.zip"
        self.kit = self.lab / "extracted kit"
        self.digest = build(self.archive)
        with ZipFile(self.archive) as trusted:
            trusted.extractall(self.kit)

    def cli(self, *args, check=True):
        return subprocess.run([sys.executable, "-IBS", str(self.kit / "run.py"), *args],
                              cwd=self.lab, capture_output=True, check=check, timeout=90)

    def test_foreign_checkout_cannot_supply_sources(self):
        other = self.lab / "other.zip"
        with patch("experiments.applications.provenance.ROOT", self.lab):
            with self.assertRaisesRegex(ValueError, "another checkout"):
                build(other)
        self.assertFalse(other.exists())

    def test_repeatable_exact_inventory(self):
        self.assertEqual(self.digest, build(self.lab / "other.zip"))
        with self.assertRaises(FileExistsError):
            build(self.archive)
        with ZipFile(self.archive) as archive:
            manifest = json.loads(archive.read("manifest.json"))
            self.assertEqual(set(archive.namelist()), set(manifest) | {"manifest.json", "run.py"})
            self.assertIn("LICENSE", manifest)
            for name, item in manifest.items():
                self.assertNotIn("..", Path(name).parts)
                self.assertTrue(name.endswith(".py") or name in ("LICENSE", "README.md"))
                self.assertTrue(all(token not in name for token in ("live_", "nyx", "intake/", "adapter_openai")))
                self.assertEqual(item["sha256"], sha256(archive.read(name)).hexdigest())

    def test_clean_relocation_run_and_recovery(self):
        # A package in the invocation directory must never be imported.
        (self.lab / "experiments.py").write_text("raise AssertionError", encoding="ascii")
        info = json.loads(self.cli("--doctor").stdout)
        self.assertIs(type(info["fts5"]), bool)
        self.assertEqual(info["manifest_sha256"], sha256((self.kit / "manifest.json").read_bytes()).hexdigest())
        self.assertEqual(info["source_sha256"], runtime()["source_sha256"])
        self.cli("run one")
        data = json.loads((self.lab / "run one/report.json").read_bytes())
        self.assertEqual(data["runtime"]["source_sha256"], info["source_sha256"])
        first = self.cli("--check", "run one").stdout
        self.assertIn(b"Application source matching", first)
        self.kit = self.kit.rename(self.lab / "moved")
        self.cli("--recover", "run one", "copy")
        self.assertEqual(first, self.cli("--check", "copy").stdout)
        self.assertEqual((self.lab / "run one/index.html").read_bytes(), (self.lab / "copy/index.html").read_bytes())
        self.assertFalse(list(self.kit.rglob("*.pyc")))

    def test_damage_extra_file_and_unsafe_destination(self):
        self.assertNotEqual(self.cli(str(self.kit / "bad"), check=False).returncode, 0)
        self.assertFalse((self.kit / "bad").exists())
        target = self.kit / "experiments/applications/worker.py"
        original = target.read_bytes()
        for path in (target, self.kit / "experiments/rogue.py", self.kit / "manifest.json"):
            path.write_bytes(b"changed")
            result = self.cli("--doctor", check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(b"contents differ", result.stderr)
            if path == target:
                path.write_bytes(original)
            elif path.name == "rogue.py":
                path.unlink()
