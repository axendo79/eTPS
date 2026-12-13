"""Optional public ProjectNyx 003 smoke test, outside measured workloads."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns

from experiments.instrumentation.evidence import digest, encode, natural, parse, read, require
from .harness import child_env

PIN = "d43d73401fc1fe7291953dbeb5400a6447e495d3"
BUNDLE = "d49846e720a2853630352e6b33f4bd294fc70629e93e2503aa6006e82ebba17c"


def stage(source, root):
    paths = ["schema.sql", "scripts/agent_memory.py", "scripts/verify_store.py"]
    paths.extend("src/nyx/" + p.name for p in sorted((source / "src/nyx").iterdir())
                 if p.suffix in (".py", ".sql"))
    require(len(paths) == 38, "wrong candidate")
    digest = sha256()
    for name in paths:
        raw = read(source / name)
        digest.update(name.encode() + b"\0" + sha256(raw).digest())
        dest = root / name
        dest.parent.mkdir(exist_ok=True, parents=True)
        with dest.open("xb") as stream:
            stream.write(raw)
    require(digest.hexdigest() == BUNDLE, "wrong candidate")


def check(writes, reads):
    sessions, reply = reads
    require(all(row.get("status") == "ok" for row in writes + reads), "client error")
    require(all(r["complete"] is True and r["stale"] is False for r in reads), "unavailable")
    require(sessions["sessions"] == {"ingest": ["label", "reading"]}, "lost session")
    require(reply["truncated"] is False and natural(reply["returned"]) and reply["returned"] == 1,
            "incomplete answer")
    require(natural(reply["utf8_bytes"]) and reply["utf8_bytes"] == len(reply["context"].encode()) <= 2000,
            "bad context size")
    digest(writes[1]["committed"]["event_hash"])
    item = parse(reply["context"].encode())
    evidence, = item["support"]
    require((item["subject_id"], item["property_id"], item["value"]) == ("sample", "length-mm", "27")
            and evidence["event_id"] == "reading"
            and evidence["event_hash"] == writes[1]["committed"]["event_hash"], "wrong answer or provenance")
    return reply["utf8_bytes"]


def smoke(source):
    require(sys.version_info[:2] == (3, 14), "use Python 3.14")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        stage(source, root)
        timings = []

        def call(args, data=()):
            cmd = [sys.executable, "-IBS", "scripts/agent_memory.py", "--store", "state", "--agent",
                   "observer", "--projector-version", "3", *args]
            lines = b"".join(json.dumps(r).encode() + b"\n" for r in data)
            start = monotonic_ns()
            result = subprocess.run(cmd, input=lines, cwd=root, env=child_env(root),
                                    capture_output=True, timeout=30, check=True)
            timings.append(monotonic_ns() - start)
            rows = [parse(line) for line in result.stdout.splitlines()]
            require(len(rows) == (len(data) or 1) and all(r.get("status") == "ok" for r in rows),
                    "client error")
            return rows

        call(["init"])
        common = dict(op="submit", entity_refs=["sample"])
        label = dict(common, event_id="label", event_type="entity_mention_recorded", reference="trial/name",
                     occurred_at="2026-10-10T12:00:00Z", payload=dict(mention_id="gauge",
                     subject_id="sample", text="Lab sample", link_state="constitutive"))
        claim = dict(subject_id="sample", mention_id="gauge", property_id="length-mm", belief_id="length",
                     claim_candidate_id="first", value="27", verifiability="externally_checkable")
        measurement = dict(common, event_id="reading", event_type="observation_recorded",
                           reference="trial/1", occurred_at="2026-10-10T12:01:00Z", payload=dict(claims=[claim]))
        writes = call(["serve", "--session", "ingest", "--write"], [label, measurement])
        recall = dict(op="recall", text="Lab sample", mode="exact", property_id="length-mm",
                      scope="live", max_items=2, max_bytes=2000)
        reads = call(["serve", "--session", "review"], [dict(op="sessions"), recall])
        size = check(writes, reads)
        return dict(scope="interoperability only", commit=PIN, bundle_sha256=BUNDLE,
                    python=sys.version.split()[0], projector=3, context_bytes=size,
                    process_ns=dict(zip(("init", "ingest", "review"), timings)),
                    session_reopened=True, value_and_provenance_verified=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    print(encode(smoke(parser.parse_args().export)))
