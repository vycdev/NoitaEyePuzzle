# Reproduce step106

Use the owner's repository and Python3.12 venv with NumPy/SciPy, plus Node.
No package installation was needed. All other-clone access is read-only.
The nine public books and imported historical modules are pinned in
PROTOCOL.json and IMPLEMENTATION_COMMITMENT.json; consumed saved packet files
must match their original manifests. Missing/bad saved cohorts are skipped,
never regenerated. No step104/105 research directory may be accessed.

Original stage commands (already-existing receipts/packets must be preserved):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/freeze.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/load_eye.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/stage0.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/compare.py
UV_THREADPOOL_SIZE=1 NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle node --single-threaded --v8-pool-size=1 results/return_onset_20261029/worker.cjs preflight unused results/return_onset_20261029/generated/preflight.json 9999999999
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/run.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/run.py screen
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/run.py confirm
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/validate.py
```

The original sole-read adapter was executed inline with schema-only diagnostics;
load_eye.py preserves that same read/cache operation for reproduction. The fresh
onset code was written from the written definition, and all counts/ranks were
sealed before any step103 reference output/code access. Do not open references
early in an independent replication. Saved reference cohorts are92m8/m16,
94m12/m16/m20,98m8/m12/m16/m20 and96m8A0/A2,2688 packets total.

For a fresh checkout with compact receipts present but ignored new packets
absent, this command regenerates all832 synthetic packets in a separate ignored
subdirectory and checks their original packet-file hashes without overwriting
the original receipts or accessing Eye arrays:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/return_onset_20261029/reproduce.py
```

Run within the same10800-second clock window, or establish a separately
authorized new clock window before a later replication. Preserve CLOCK.jsonl.
The checked-in reproduce.py was not used to rerun the whole study after passing
validation;16 exact seed replays are in VALIDATION.json.

Pilot m8,L4:base106000000,n64. Screen m8L3,m8L6,m12L3,m12L6,m16L3,m16L6:
bases106100000+10000*i,n128 each. Trial allocation collects the first n/2 trials
with trial%9<3 (EN) and n/2 with trial%9>=3 (FI), then interleaves them. All9books
occur in each cell. The wrapper RNG is106000000+trial*197 and changes only the
source, retaining the exact historical A0 source/key baseline. Validation RNG
is106300000. Confirmation at106200000 was not run: no promotion threshold met.

All numerical/UV pools are1; Node uses --single-threaded --v8-pool-size=1.
One controller awaits one child. TMPDIR/XDG_CACHE_HOME point into this task's
ignored generated/tmp and generated/cache. Worker packet output uses exclusive
creation; remove no historical receipt to make a command succeed.

PROVENANCE.json lists explicit research/code/source/documentation read hashes;
GENERATED_MANIFEST.json lists packet/job/log/cache bulk SHA-256 and sizes.
The report and ledger scripts perform documentation-only delivery work.
