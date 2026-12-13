"""Source identity for the bounded application plan. Only known distribution files are read."""
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import sys

from experiments.instrumentation.evidence import digest, require

ROOT = Path(__file__).resolve().parents[2]
# Include just the runtime dependency closure for the public application plan.
MODULES = {
    "etps_v02": "__init__ scorer limits answer_tolerance set_answers dimension_accuracy boundary_delivery timing",
    "experiments": "__init__ candidates",
    "experiments/frameworks": "__init__ measurement calibration workflows",
    "experiments/operations": "__init__ controller demo artifacts memory resources",
    "experiments/instrumentation": "__init__ adapters evidence journal verification",
    "experiments/applications": "__init__ __main__ bundle geometry harness provenance report storage telemetry worker",
}


def source(name):
    path = ROOT / name
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(ROOT):
        raise ValueError("Missing or redirected kit input")
    return path.read_bytes().replace(b"\r\n", b"\n")


def modules():
    return {f"{folder}/{module}.py": source(f"{folder}/{module}.py")
            for folder, names in MODULES.items() for module in names.split()}


def fingerprint(files):
    return sha256(json.dumps(files, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def runtime():
    files = {name: sha256(data).hexdigest() for name, data in modules().items()}
    return dict(python=sys.version.split()[0], platform=sys.platform, sqlite=sqlite3.sqlite_version,
                source_sha256=fingerprint(files), module_sha256=files)


def compare(producer):
    """Compare recorded evidence without changing the report or requiring source equality."""
    current = runtime()
    if "source_sha256" not in producer and "module_sha256" not in producer:
        status = "unavailable (earlier journal)"
    else:
        files = producer.get("module_sha256")
        require(type(files) is dict and files and all(digest(h) for h in files.values())
                and producer.get("source_sha256") == fingerprint(files), "invalid source identity")
        changed = sum(files.get(name) != current["module_sha256"].get(name)
                      for name in files.keys() | current["module_sha256"].keys())
        status = f"different ({changed} changed)" if changed else "matching"
    differences = [key for key in ("python", "platform", "sqlite") if producer.get(key) != current[key]]
    return "Application source " + status + ". Runtime differences " + (", ".join(differences) or "none") + "."
