"""Launcher template for the portable application kit. Build with build_application_kit.py."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import stat
import sys

ROOT = Path(__file__).resolve().parent
MANIFEST_SHA256 = "REPLACED_BY_KIT_BUILDER"


def redirected(path):
    attributes = getattr(path.lstat(), "st_file_attributes", 0)
    return path.is_symlink() or bool(attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def validate_tree():
    """Check before importing packaged modules. Trust the independently checked archive."""
    manifest = ROOT / "manifest.json"
    if not manifest.is_file() or redirected(manifest) or manifest.stat().st_size > 65536:
        raise ValueError
    raw = manifest.read_bytes()
    if sha256(raw).hexdigest() != MANIFEST_SHA256:
        raise ValueError
    files = json.loads(raw)
    expected = set(files) | {"manifest.json", "run.py"}
    directories = {str(parent).replace(os.sep, "/") for name in expected
                   for parent in Path(name).parents if parent != Path(".")}
    for directory in [ROOT, *(ROOT / name for name in sorted(directories))]:
        if redirected(directory) or not directory.is_dir():
            raise ValueError
        for item in directory.iterdir():
            name = item.relative_to(ROOT).as_posix()
            if redirected(item) or name not in expected | directories:
                raise ValueError
    for name, proof in files.items():
        path = ROOT / name
        if (not path.is_file() or path.stat().st_size != proof["bytes"]
                or sha256(path.read_bytes()).hexdigest() != proof["sha256"]):
            raise ValueError


def doctor():
    """Offline capability checks without starting any application or reading sessions."""
    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE VIRTUAL TABLE probe USING fts5(body)")
        fts = True
    except sqlite3.OperationalError as exc:
        if "no such module: fts5" not in str(exc):
            raise
        fts = False
    finally:
        db.close()
    from experiments.applications.harness import cad_available
    from experiments.applications.provenance import runtime
    print(json.dumps(dict(manifest_sha256=MANIFEST_SHA256, source_sha256=runtime()["source_sha256"],
                          python=sys.version.split()[0],
                          sqlite=sqlite3.sqlite_version, fts5=fts, wait4=hasattr(os, "wait4"),
                          openscad_executable_present=cad_available()),
                     sort_keys=True, indent=2))


def launch():
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise SystemExit("Run with python -IBS run.py")
    if sys.version_info < (3, 11):
        raise SystemExit("Use Python 3.11 or newer with SQLite")
    try:
        validate_tree()
    except (OSError, ValueError, KeyError, TypeError):
        raise SystemExit("Kit contents differ. Extract the verified ZIP into a fresh directory.") from None
    sys.path.insert(0, str(ROOT))
    if sys.argv[1:] == ["--doctor"]:
        doctor()
        return
    from experiments.applications.__main__ import main
    main(protected_root=ROOT)


if __name__ == "__main__":
    launch()
