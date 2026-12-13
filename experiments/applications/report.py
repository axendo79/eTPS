"""Self-contained offline HTML. No scripts, remote fonts, embedded payloads or client storage."""
import base64
from fractions import Fraction
from html import escape
import sqlite3
import sys

from experiments.instrumentation.evidence import encode
from experiments.operations.controller import Controller, Window
from experiments.operations.demo import development, MS
from .harness import run
from .telemetry import ROUTES, mock_projections


def context():
    slots, submissions = development()
    example = Controller(slots, [Window("project", 0, 10000*MS)])
    for submission in submissions:
        example.submit(submission)
    return {
        "runtime": dict(python=sys.version.split()[0], platform=sys.platform, sqlite=sqlite3.sqlite_version),
        "scope": "public deterministic software only",
        "observed": ["child exit and monotonic timestamps", "wait4 counters when available",
                     "worker lookup intervals", "OpenSCAD rendering log when present"],
        "derived": ["durations", "digests", "acceptance", "mesh volume", "occupied time", "goodput"],
        "unavailable": ["human effort", "agent autonomy", "device energy", "GPU utilization",
                        "real model usage", "isolated STL serialization time"],
        "synthetic_workflow_only": example.report()["project"]["tasks"],
        "in_process_mocks_only": mock_projections(),
    }


def assemble(metadata, measured, artifacts=None):
    for row in measured["tasks"]:
        for attempt in row["attempts"]:
            for call in attempt["calls"]:
                call.pop("output_b64", None)
            if attempt["state"] == "verified" and "artifact_base64" in attempt:
                raw = base64.b64decode(attempt.pop("artifact_base64"), validate=True)
                if artifacts is not None:
                    artifacts[row["task"]] = raw
    return dict(metadata, applications=measured)


def collect(artifacts=None):
    return assemble(context(), run(), artifacts)


def show(value):
    return "—" if value is None else escape(str(value))


def number(value):
    if isinstance(value, dict):
        return Fraction(value["numerator"], value["denominator"])
    return value


def ms(value):
    return None if value is None else f"{float(number(value))/10**6:.3f}"


def table(headings, rows):
    header = "".join("<th>" + escape(x) + "</th>" for x in headings.split("|"))
    body = "".join("<tr>" + "".join("<td>" + show(v) + "</td>" for v in row) + "</tr>"
                   for row in rows)
    return ('<div class="scroll"><table><thead><tr>' + header + "</tr></thead><tbody>"
            + body + "</tbody></table></div>")


def html(data):
    app = data["applications"]
    rows = app["tasks"]
    rate = app["goodput"]
    output = ["""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>eTPS / Application observations</title>
<style>
body{margin:auto;max-width:1120px;padding:3vw;font:16px/1.5 system-ui;color:#18364b;background:#f5f7fa}
h1{font-size:clamp(1.8rem,4vw,3rem);margin:.3em 0}h2{margin:2rem 0 .4rem}
strong,summary{color:#00675d}summary{cursor:pointer;font-weight:bold}
.scroll{overflow:auto}table{background:white;border-collapse:collapse;width:100%;font-size:.9rem}
td,th{text-align:right;padding:.6rem;border-bottom:1px solid #dbe3ea;white-space:nowrap}
td:first-child,th:first-child{text-align:left}th{background:#18364b;color:white}
.cards{display:flex;gap:1rem;flex-wrap:wrap}.cards div{background:#d8f1ec;flex:auto;padding:1rem}
b{font-size:1.6rem;display:block}pre{white-space:pre-wrap;overflow-wrap:anywhere}
details{margin:1rem 0}p{max-width:88ch}tr:hover{background:#eef9f8}
</style><body><strong>eTPS / APPLICATION LAB &nbsp; · &nbsp; 005</strong>
<h1>What finished and what it cost</h1>
<p>One Cloud-compatible development run. Real child processes, public inputs and a fixed plan.
No live model, human productivity estimate or system ranking. A dash means unavailable or inapplicable.</p>"""]
    cards = [(str(app["verified_observed"]) + " / " + str(app.get("planned", len(rows))), "verified / planned"),
             (ms(app["elapsed_ns"]), "full window · ms"), (ms(app["occupied_ns"]), "occupied · ms"),
             (None if rate is None else f"{float(number(rate)):.3f}", "verified tasks/s")]
    output.append('<div class="cards">' + "".join(f"<div><b>{show(v)}</b>{label}</div>"
                                                    for v, label in cards) + "</div>")
    if app.get("interrupted"):
        output.append("<p><strong>Interrupted run.</strong> Only fully recorded slots are shown. "
                      "The full window and rate are unavailable.</p>")
    if app["unavailable"]:
        output.append("<p>Complete rate withheld for missing evidence from "
                      + show(", ".join(app["unavailable"])) + ".</p>")
    output += ["<h2>01 &nbsp; Measured applications</h2>",
               table("Task|Outcome|Verified units|Execution|Retries|Task ms|Lookups ms|Reply bytes",
                     ((r["task"], r["state"], r["units"], r["mode"], r["retries"], ms(r["elapsed_ns"]),
                       ms(sum(a["retrieval_ns"])) if a.get("retrieval_ns") else None,
                       sum(a["response_bytes"]) if a.get("response_bytes") else None)
                      for r in rows for a in r["attempts"][-1:])),
               """<p>The window includes worker launch, overlap, failures, verification and cleanup.
One slot earns at most one unit. The chronological control sees only two entries.
Wrong and interrupt are deliberate negative controls. No input channel was open to operators.
Unattended scripts cannot establish autonomous AI completion or actual human effort.</p>"""]
    calls = [(r["task"], i, a, c) for r in rows for i, a in enumerate(r["attempts"], 1)
             for c in a["calls"]]
    output += ["<h2>02 &nbsp; Processes and rework</h2>",
               table("Task|Try|Program|Exit|Attempt|Wall ms|CPU ms|Peak RSS bytes",
                     ((name, i, c["action"], c.get("code"), a["state"], ms(c.get("elapsed_ns")),
                       ms(c.get("cpu_ns")), c.get("peak_rss_bytes")) for name, i, a, c in calls)),
               """<p>Resource observations use per-child wait4 counters where supported.
Peaks cannot be added. CPU includes child startup. GPU and energy were unavailable.</p>""",
               "<h2>03 &nbsp; Modular CAD</h2>",
               table("Task|Try|Result|Render ms|Render + STL process ms|File copy ms|Input gap mm|Required mm|Volume mm³",
                     ((name, i, a["state"], c.get("render_ms"), ms(c.get("elapsed_ns")),
                       ms(a.get("export_ns")), c.get("parameters_mm", {}).get("gap"),
                       a["target_mm"]["gap"], proof.get("volume_mm3"))
                      for name, i, a, c in calls if c["action"] == "render" for proof in [a.get("proof") or {}])),
               """<p>OpenSCAD reports render time inside the measured export process.
The separate copy excludes durability guarantees. No isolated serializer timing or strength claim.</p>
<h2>04 &nbsp; Evidence boundaries</h2>"""]
    for category in ("observed", "derived", "unavailable"):
        output.append("<p><strong>" + category.title() + "</strong> · " + show(", ".join(data[category])) + "</p>")
    output += ["""<details open><summary>Separate synthetic intervention examples</summary>
<p>Assignment 004 scripted journals illustrate assistance classification. No values enter the application window.</p>""",
               table("Example|Verified mode|Approval ms|Human ms|Corrections|Rework ms|Prompt tokens",
                     ((r["task"], r["mode"]["value"], ms(v["approval_wait_ns"]["value"]),
                       ms(v["human_ns"]["value"]), v["correction_count"]["value"],
                       ms(v["rework_ns"]["value"]), v["context_tokens"]["value"])
                      for r in data["synthetic_workflow_only"] for v in [r["V"]])),
               "</details><details open><summary>Separate mock inference responses</summary>",
               table("Mock|Prompt tokens|Output tokens|Prompt ms|Generation ms|Derived tok/s|Reported tok/s",
                     ([name, r["prompt_tokens"]["value"], r["output_tokens"]["value"],
                       ms(r["prompt_ns"]["value"]), ms(r["generation_ns"]["value"]),
                       number(r["generation_tps"]["value"]), r["reported_tps"]["value"]]
                      for name in ROUTES for r in [data["in_process_mocks_only"][name]])),
               """<p>Illustrative response fields only. No provider speed comparison is possible.</p></details>
<details><summary>Session IDs, evidence and exact values</summary><pre>""",
               escape(encode(data)), """</pre></details><p>The eTPS author also develops Nyx.
Interoperability is assessed separately. Public development fixtures provide no held-out evidence.</p>
</body></html>"""]
    return "\n".join(output) + "\n"
