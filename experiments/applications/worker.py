"""Private child entry point. No shell, plugins, dynamic code or caller paths."""
import csv
import io
import json
from pathlib import Path
import sqlite3
import sys
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storage


def patch():
    path = Path("clamp.py")
    source = path.read_text(encoding="ascii")
    fixed = source.replace("return x", "return max(0, min(10, x))")
    path.write_bytes(fixed.encode("ascii"))
    return fixed.encode("ascii")


def regression():
    # Execute only this known source after an exact byte check.
    source = Path("clamp.py").read_bytes()
    if source != b"def clamp(x):\n    return max(0, min(10, x))\n":
        raise ValueError("unknown source")
    namespace = {}
    exec(compile(source, "clamp.py", "exec"), namespace)
    clamp = namespace["clamp"]

    class Bounds(unittest.TestCase):
        def test_lower(self):
            self.assertEqual(clamp(-1), 0)

        def test_inside(self):
            self.assertEqual(clamp(7), 7)

        def test_upper(self):
            self.assertEqual(clamp(11), 10)

    result = unittest.defaultTestLoader.loadTestsFromTestCase(Bounds).run(unittest.TestResult())
    if not result.wasSuccessful() or result.testsRun != 3:
        raise RuntimeError("regression")
    return source


def application(action, session):
    if action in storage.MODES:
        return storage.evaluate(action, session)
    if action.startswith("seed-") and action[5:] in storage.MODES:
        try:
            storage.seed(action[5:], session)
        except sqlite3.OperationalError as exc:
            if "no such module: fts5" in str(exc):
                raise SystemExit(78)
            raise
        return {"seeded": session}
    if action == "extract":
        rows = csv.DictReader(io.StringIO(Path("source.csv").read_text(encoding="utf-8")))
        return [[r["name"], int(r["count"])] for r in rows if r["active"] == "1"]
    if action == "pool":
        trials = json.loads(Path("papers.json").read_bytes())
        valid = {r["id"]: r for r in trials if not r["withdrawn"]}
        return dict(citations=sorted(valid), hits=sum(r["hits"] for r in valid.values()),
                    total=sum(r["total"] for r in valid.values()))
    if action == "hang":
        time.sleep(30)
    if action == "missing":
        return None
    if action == "wrong":
        return {"success": True}
    if action == "interrupt":
        raise SystemExit(9)
    raise ValueError("unknown action")


def main():
    action, session = sys.argv[1:]
    if action == "patch":
        data = patch()
    elif action == "regression":
        data = regression()
    else:
        result = application(action, session)
        if result is None:
            return
        data = json.dumps(result).encode()
    with Path("result").open("xb") as stream:
        stream.write(data)


if __name__ == "__main__":
    main()
