# Assignment 005 — practical application evaluation

The [harness](../../experiments/applications/harness.py) runs real deterministic
programs on public development inputs. It measures process and controller time
and checks output bytes. No model participates. The exercises and validators
were authored by Codex and are exposed. Reserve future held-out work for
independent authors and custodians. Joshua Holliday authors eTPS and develops
Nyx. The interoperability experiment is separate from the application plan.
No replacement score or change to an accepted measurement contract is proposed.

## Run offline

Use a trusted checkout and Python 3.11–3.14 with SQLite. Run from the repository
root with a new output path, preferably outside the checkout.

```sh
python -B -m experiments.applications ../etps-trial-01
python -B -m unittest discover -s tests -p test_applications.py -v
python -B -m unittest discover -s tests -v
```

Open `../etps-trial-01/index.html` locally. It contains the full report with
no network or script requirements. `report.json` preserves exact fractions,
per-attempt calls, monotonic intervals, session IDs and field availability.
The same directory contains accepted deliveries as text or ASCII STL. Only
verified artifacts are exported as standalone files. Use `sha256` on the terminal attempt to
check each file. A completed CLI invocation means a report was written.
Check task states and missing evidence before interpreting it.

SQLite FTS5 and the approved OpenSCAD installation at `/usr/bin/openscad`
are optional capabilities. Missing either leaves affected slots unavailable
and withholds the complete rate. The [saved pair](pair.stl) lets the suite
check a measured delivery even without the engine. A missing binary cannot
establish new rendering performance.

## Producing source and environment

Use a trusted checkout when running the builder. It imports the application
inventory from that checkout. [The inventory](../../experiments/applications/provenance.py)
is shared by local runs and the portable kit. Each normalized module hash
is SHA-256 of file bytes with CRLF converted to LF. The source hash is
SHA-256 of the UTF-8 compact sorted JSON mapping from relative module names
to those hashes. Documentation, launcher and license are outside this
module identity. The entire ZIP has a separate digest.

From Assignment 011, reports record this information before starting the
task window. Check and recovery print differences in source, Python,
platform and SQLite separately from evidence verification. Earlier journals
without these fields show source as unavailable. A mismatch is a diagnostic.
Recovery preserves the recorded producer identity. Different predicates or
report rendering can prevent exact replay, so retain the original kit.
The identity covers files on disk at capture time. It cannot attest loaded
bytecode, the renderer binary, device configuration or post-capture changes.

## Check and recover new runs

Assignment 006 writes `tasks.jsonl` exclusively in a new directory. Each
LF-terminated frame extends a SHA-256 chain over the preceding digest and
canonical JSON bytes. The controller writes the fixed plan, context and
start, then flushes each completed task with fsync before recording the
window end. The window therefore includes checkpoint overhead. Earlier
Assignment 005 observations have no journal and cannot be fully recovered.
They remain unchanged. Do not pool timings across versions.

```sh
python -B -m experiments.applications --check ../etps-trial-01
python -B -m experiments.applications --recover ../etps-trial-01 ../recovered-01
python -B -m experiments.applications --check ../recovered-01
```

Use the producing code revision. Neither offline operation starts workers,
models, mock requests or OpenSCAD. Check replays the receipts, compares
every file byte for byte and rejects unexpected entries. Recovery writes
a fresh directory. It can replace missing rendered files, never the source.
It requires a valid header and start frame. It ignores an unterminated
last frame on an interrupted run. Damaged complete frames fail validation.
Only fully recorded tasks survive. A crash during a task cannot be resumed.
A missing end leaves elapsed time, occupancy and goodput unavailable.
The receipt says `partial` or `closed` and gives the final frame digest.
Closed describes recording completion, even when a capability was absent.

The journal retains bounded development outputs, including rejected and
intermediate bytes, to recheck digest, task predicate, retry sequence and
clock consistency. Only verified artifacts become standalone files.
Keep this mechanism limited to disposable development evidence. A local
digest detects inconsistency. A party able to replace the entire directory
can write a new chain. Keep independent evidence for any future claims.

## One measured Cloud run

[Observed run and derived checks](observations.json) from Linux, Python
3.12.14, SQLite 3.53.1 and OpenSCAD 2021.01. The file retains the real
application section of the report and records the observed tool version.
Session IDs, durations, resource counters and some artifact digests vary on
rerun. The table describes one observation of each slot on a shared host.

| Slot | Elapsed ms | Fixed criterion and observed outcome |
| --- | ---: | --- |
| Software | 412.03 | Modified an identity function. A fresh child ran three unittest cases against the exact approved patch. Parent independently checked 201 integer inputs with the restricted AST interpreter. Passed. |
| Extraction | 164.52 | Extracted active CSV rows with a quoted comma and integer zero in order. Passed. |
| Research | 173.61 | Pooled eligible public fixture records to 9/30 and cited both sources. Excluded withdrawn evidence. Passed. |
| Direct SQLite | 424.42 | Reopened a durable log and verified all three historical cuts. Passed. |
| FTS5 | 300.52 | Matched text, filtered the distractor and applied the recording cutoff. Passed. |
| Chronological | 301.89 | A two-record window missed the reinstated value. Rejected. |
| Transition dictionary | 380.10 | Reopened a JSON version index including a deletion. Passed. |
| External protocol | 378.84 | A local SQLite service answered three correlated JSON Lines requests. Passed. |
| CAD | 220.19 | First export had the wrong clearance. Second export verified. One unit. |
| CAD wide | 120.12 | Verified a second parameter set and 15,616 mm³ of material. Passed. |
| Wrong | 148.79 | A process exited successfully with a success claim and no accepted answer. Rejected. |
| Interrupt | 122.88 | A deliberate exit with code 9 consumed time and earned zero. |

**Nine of twelve** verified in 812.076 ms, giving **11.083 verified tasks/s**
for this exact mix, including the two deliberate negative controls. Task
intervals occupied 809.295 ms after taking their union. Four workers run
concurrently. Never add task durations as wall time. Different work mixes,
worker limits, caches or host loads invalidate direct comparisons. These
results cannot estimate agent productivity or rank storage systems.

## Evidence and execution boundaries

- The fixed plan, predicates and retry schedule are code in the trusted
  checkout. A task owns a random session ID across process launches and
  retries. The report persists the ID. Stores are disposable. A stopped controller
  can recover recorded tasks without resuming execution.
- Each attempt has a fresh temporary working directory and minimal child
  environment. Commands are the running interpreter in isolated mode with
  the fixed [worker](../../experiments/applications/worker.py), or the
  fixed OpenSCAD binary with generated input. No user commands, shell,
  arbitrary source plugins or inherited model credentials are needed.
  The worker executes a patch only after exact byte comparison. Trust the
  checkout, interpreter and engine. This is no sandbox for hostile programs.
- The controller waits up to 15 seconds per approved child and kills and
  reaps a timed-out process. A dedicated test uses a shorter timeout.
  Programs do not spawn additional jobs. The limit is for the direct child.
  Timeouts, missing required output after a successful exit, rejected
  deliveries and nonzero exits earn zero. An unavailable capability or an
  incomplete observation prevents a complete rate. The report still shows
  verified units observed. A corrected attempt never adds a second unit.
- Elapsed time brackets scheduling through verification and cleanup.
  HTML generation and final user copies fall outside that window. Child
  process timing includes startup and wait overhead. Where available,
  `wait4` supplies per-child CPU and peak RSS. These omit controller costs.
  Peaks must stay separate. On unsupported systems, timed-out calls or
  absent measurements, counters remain null. No GPU or energy estimates.
- Autonomous/assisted labels require the [prior controller's independent
  evidence](../operations/README.md). A closed stdin only establishes an
  unattended script in this plan. The viewer keeps example human interventions,
  rework and compaction from Assignment 004 in a separate synthetic section.
  No human-effort estimate enters the measured window.
- The [tests](../../tests/test_applications.py) cover omission, inflated units,
  invalid clocks, fabricated answers, missing files, timeout, forged source
  receipts, bad counters, malformed meshes and adapter framing. Replaying a
  summary checks internal consistency. It cannot authenticate a forged run.

## Storage and external interoperability

The [storage controls](../../experiments/applications/storage.py) write six
events in a seed process. A fresh reader must recover finish at cuts 2, 3 and
6 as revision 2 blue, revision 3 deleted and revision 4 green. A miss is
different from evidence of deletion. All five arms use the same predicate.
Read intervals include opening and closing storage. The external variant
also includes service processing and reply serialization in its call interval.
Response bytes are recorded separately. No timing is inferred from payload size.

For a trusted external service implement `MemoryService.exchange(request)`
over an isolated fixture provisioned with the exact ordered `EVENTS` and
session ID. Call `evaluate("external", session, service)` and check the JSON
delivery with `harness.verify("external", raw, session)`. An empty proof
dictionary is successful. A rejected delivery returns `None`. Use a bounded
transport and a fresh namespace for each evaluation. No endpoint is discovered.
One input line and one complete reply look like this.

```json
{"session":"example","key":"finish","through":3}
{"session":"example","key":"finish","through":3,"complete":true,"value":[3,null]}
```

A missing record has `"value":null`. The included service runs in the
reader process with real persistent SQLite. This does not measure network
latency or a vendor service. Its transport contract is distinct from Nyx.

### ProjectNyx Assignment 003 smoke test

The [separate receipt](nyx-smoke.json) records a successful run with the
[public candidate](https://github.com/axendo79/ProjectNyx/tree/d43d73401fc1fe7291953dbeb5400a6447e495d3)
using Python 3.14.2 and projector 3. The [adapter](../../experiments/applications/nyx_smoke.py)
checks a SHA-256 digest over the 38 selected paths and their bytes before
launching any candidate code. A disposable store receives a label and a
length observation. A new process must recover the ingest session, value
27, subject, property and event hash linked to the original receipt. It
returned 424 context bytes. This is one protocol check. Failure is possible.
The process durations include initialization or verification work and
never enter application goodput. No candidate source is modified or vendored.

With a fresh temporary path, Git access to the public commit and Python
3.14 available, reproduce the smoke test separately.

```sh
set -eu
lab=$(mktemp -d)
pin=d43d73401fc1fe7291953dbeb5400a6447e495d3
git init -q --bare "$lab/repo"
git --git-dir="$lab/repo" fetch --depth=1 --filter=blob:none https://github.com/axendo79/ProjectNyx.git "$pin"
mkdir "$lab/export"
git --git-dir="$lab/repo" archive "$pin" src/nyx schema.sql scripts/agent_memory.py scripts/verify_store.py > "$lab/client.tar"
tar -xf "$lab/client.tar" -C "$lab/export"
python3.14 -B -m experiments.applications.nyx_smoke "$lab/export"
```

## CAD acceptance

[OpenSCAD input and verifier](../../experiments/applications/geometry.py)
use integer millimetres. A square plug carries a centered square pin. A
separate socket has a through-hole equal to pin width plus twice the
per-side clearance. Width ranges from 12 to 80, thickness from 2 to 20,
clearance from 1 to 4 and the wall must be at least 2. Both pin and base
height equal the thickness. Target sets (width, thickness, pin, clearance)
are (24, 6, 8, 1) and (32, 8, 10, 2). The first intentionally unsuccessful
iteration uses clearance 2 for the first target.

The checker reads the exported STL and verifies the 32 expected corners,
60 nondegenerate triangles, coordinate planes, oriented areas, opposing
edge pairs and signed volume. With width w, thickness t, pin p and hole h,
material volume is t × (2w² + p² − h²). The smaller pair verified at 6,696 mm³.
This is a narrow ASCII STL profile for these shapes. Alternate tessellations
may be rejected. Geometry checks establish neither load capacity nor fit
after manufacturing.

For the corrected smaller pair, OpenSCAD logged 41 ms of rendering. The
combined render and STL process took 84.52 ms. A separate export copy took
0.149 ms before readback. File copy is buffered and excludes fsync. Do not
subtract nested clocks to estimate pure serialization time.

## Inference and future evaluation

See [shared final-response checks](../instrumentation/README.md#final-response-checks)
for availability and compatibility details.
The [offline telemetry projections](../../experiments/applications/telemetry.py)
exercise four **in-process mock endpoints**. No HTTP client is present.
The separate client interval measures only the mock call. Server fields
are illustrative. Do not compare them with measured applications.

| Source | Supported final observation |
| --- | --- |
| Ollama `/api/generate` | Prompt/evaluation counts and durations in ns, total server time |
| llama.cpp `/completion` | Prompt and predicted counts and millisecond timings |
| LM Studio `/api/v0/chat/completions` | Usage, optional generation and first-token seconds, reported rate |
| OpenAI-compatible `/v1/chat/completions` | Final usage counts when present |
| Explicitly authorized Codex JSONL | Prior content-minimizing session projection, observed turns, compactions and latest cumulative usage snapshot |

Use `project(provider, request_id, final_response, client_ns=..., sample=...)`
with an explicit matched observer record. Supported sample keys are
`provider`, `request_id`, `placement` (cpu, gpu or mixed), `vram_bytes`,
`allocated_bytes`, `context_limit`, `retrieval_ns` and `task_ns`.
Counters must share the declared request scope. Prompt evaluation may exclude
cached context. It cannot establish resident context or capacity. Model
allocation, device placement, retrieval and full task latency require
separate measurements. Unsupported fields remain unavailable. A stream
chunk, inconsistent duration or mismatched request must be investigated.
`codex_export(path, authorized=True)` requires prior permission and a
specific regular file. Only disposable synthetic exports were tested.

### Later authorized runs only

1. Freeze revision, workload, tool and server builds, model digest, quantization,
   seed, context limits, cache policy, thread count, offload, resource scope,
   worker count, repetition count and order. Record all planned slots and
   failures. Keep warmups separate and reserve fresh evaluation material.
2. On **Steam Deck**, record SteamOS version, power limit, power source,
   thermals and shared APU memory. Avoid summing shared CPU and GPU memory.
   On the **Legion workstation**, record OS, driver, graphics mode, actual
   GPU offload and power profile. On **Cloud**, record image and quotas,
   shared tenancy and which process counters are accessible. Never attribute
   host-wide energy to a task without a defensible measurement boundary.
3. Reproduce the offline commands first. Where OpenSCAD is absent, retain
   missing slots. Review any new platform-specific executable allowlist
   separately. No installation on personal devices is implied.
4. After independent authorization, use a separate approved transport with
   one request ID per final response, explicit timeouts and a monotonic
   client bracket. Preserve prompt and decode counters in native units,
   observer scopes and any incomplete requests. Feed records to the offline
   projection. Use the operational controller to verify the delivered task
   and intervention witnesses. Keep model, application and device clocks
   separate. No live inference endpoint was contacted in this assignment.

## Consolidated maintainer review

- Decide the future unseen task mix, resource budgets, retries, cold/warm
  design, repetitions and treatment of unavailable capabilities before
  comparing systems.
- Approve independent artifact and human-intervention evidence custody,
  including how to classify assistance across sessions and what to retain.
- Decide external-service provisioning and isolation, supported CAD profiles,
  platform executable allowlists and which device and model telemetry can
  be attributed reliably. Authorize any future live evaluation separately.
