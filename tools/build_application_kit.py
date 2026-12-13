"""Build an offline application development ZIP. No discovery, dependencies or installation."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo

# The checkout and extracted kit share a single explicit source inventory.
if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from experiments.applications import provenance


def build(path):
    if provenance.ROOT != Path(__file__).resolve().parents[1]:
        raise ValueError("application source belongs to another checkout")
    contents = provenance.modules()
    contents.update({"LICENSE": provenance.source("LICENSE"), "README.md": provenance.source("docs/applications/KIT.md")})
    files = {name: {"sha256": sha256(data).hexdigest(), "bytes": len(data)}
             for name, data in contents.items()}
    manifest = (json.dumps(files, indent=2, sort_keys=True) + "\n").encode()
    contents["manifest.json"] = manifest
    contents["run.py"] = provenance.source("tools/application_launcher.py").replace(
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
