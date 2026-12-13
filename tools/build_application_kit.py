"""Build an offline application development ZIP. No discovery, dependencies or installation."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
# Include just the runtime dependency closure for the public application plan.
MODULES = {
    "etps_v02": "__init__ scorer limits answer_tolerance set_answers dimension_accuracy boundary_delivery timing",
    "experiments": "__init__ candidates",
    "experiments/frameworks": "__init__ measurement calibration workflows",
    "experiments/operations": "__init__ controller demo artifacts memory resources",
    "experiments/instrumentation": "__init__ adapters evidence journal verification",
    "experiments/applications": "__init__ __main__ bundle geometry harness report storage telemetry worker",
}


def source(name):
    path = ROOT / name
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(ROOT):
        raise ValueError("Missing or redirected kit input")
    return path.read_bytes().replace(b"\r\n", b"\n")


def build(path):
    contents = {f"{folder}/{module}.py": source(f"{folder}/{module}.py")
                for folder, modules in MODULES.items() for module in modules.split()}
    contents.update({"LICENSE": source("LICENSE"), "README.md": source("docs/applications/KIT.md")})
    files = {name: {"sha256": sha256(data).hexdigest(), "bytes": len(data)}
             for name, data in contents.items()}
    manifest = (json.dumps(files, indent=2, sort_keys=True) + "\n").encode()
    contents["manifest.json"] = manifest
    contents["run.py"] = source("tools/application_launcher.py").replace(
        b"REPLACED_BY_KIT_BUILDER", sha256(manifest).hexdigest().encode())
    # Stored entries have stable metadata and no platform-specific compression differences.
    with ZipFile(path, "x") as archive:
        for name, data in sorted(contents.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="new ZIP filename")
    dest = parser.parse_args().archive
    print(build(dest), dest.name)
