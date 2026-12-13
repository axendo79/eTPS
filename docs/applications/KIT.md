# Offline application kit

Development preview for the public eTPS application plan. Use a trusted
Python 3.11–3.14 interpreter with SQLite. This kit runs deterministic
programs and in-process mocks. It includes no live model runner, model,
private data, Nyx code, Git client, network client or dependency installer.

## Before running

Obtain the ZIP from a trusted build. Compare its SHA-256 to an independently
trusted value before extraction. The included manifest only detects changes
after extraction. It cannot authenticate a replacement launcher or archive.
Extract into a new dedicated directory. Keep that directory unchanged.
No package installation, activation, administrator access or network is
needed. Use only the fixed plan and disposable inputs.

From the extracted directory run

```sh
python -IBS run.py --doctor
python -IBS run.py ../trial-01
python -IBS run.py --check ../trial-01
python -IBS run.py --recover ../trial-01 ../restored-01
python -IBS run.py --check ../restored-01
```

On Windows use `py -3.14 -IBS run.py` if that is the approved interpreter.
Use isolation flags exactly as shown. Pick new output paths outside the kit.
The launcher checks for missing, changed or additional files before loading
the application. If this fails, use a new extraction from a verified ZIP.
Keep the exact kit with its journal. Retain the doctor output separately.

The doctor shows two identities. The manifest digest covers packaged
content listed in the manifest, including the license and instructions.
The source digest covers the LF-normalized application modules. The same
source digest appears under `runtime` in new reports. Check and recovery
compare it with the current modules and report differences separately
from file consistency. Earlier journals have no source digest. Matching
source cannot attest the process, interpreter, OpenSCAD binary or host.
For repeatable recovery retain the original trusted ZIP and environment.

The doctor reports SQLite, an in-memory FTS5 probe, availability of
per-process wait accounting and the presence of an executable at the
approved OpenSCAD path `/usr/bin/openscad`. It makes no rendering claim.
A missing optional capability leaves measurements unavailable. The full
rate is withheld when any planned slot lacks an outcome. CPU and peak
memory accounting are platform dependent. No estimate replaces missing
counters.

## Results and recovery

Open `index.html` locally. JSON preserves exact values and intervals. Actual
process windows include checkpoints and failures. The chronological control,
a deliberately wrong answer and a failed child are expected negative cases.
The application CLI can succeed while some tasks fail. Rework does not add
units. The CAD pair is checked for geometry only. Approval and model examples
are separate synthetic observations. No productivity or strength claim follows.

`--check` rechecks a completed or recovered directory, including rejected
outputs, without launching workers. Keep the directory free of extra files.
`--recover` replays recorded work to a new destination using the same kit.
A valid start and journal header are required. Torn final frames can be
discarded. Missing end time means no complete rate. Recovery never resumes
or reruns a child. Damaged complete frames cannot be reconstructed. Preserve
the original directory for diagnosis. The journal contains task outputs,
including failed attempts. Do not use it for sensitive materials.

To retire a kit, preserve needed evidence under appropriate custody and
remove only the dedicated extracted copy through normal file management.
No service, environment variable, Python package or system configuration
is installed. Joshua Holliday authors eTPS and develops Nyx. These exposed
fixtures are unsuitable for independent benchmark claims.
