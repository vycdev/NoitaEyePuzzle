# Step489 reproduction

Run from the repository root with `/Users/vycdev/eyeloop/venv/bin/python` (the initial shell did not have `python` on PATH). No installation or network fetch is needed. NumPy/SciPy are not required.

The original reached stages, in order, were:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_plaintext_skeleton_20261030/study489.py rehearse
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_plaintext_skeleton_20261030/study489.py calibrate
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_plaintext_skeleton_20261030/study489.py pilot 1
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_plaintext_skeleton_20261030/study489.py pilot 2
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/forced_plaintext_skeleton_20261030/audit489.py
```

Do not rerun these original-output commands casually: they own the original clock and compact receipts; stage generated directories refuse overwrites. The frozen start intentionally expires after3.5hours. No later research stages are authorized by this failed gate.

For a deterministic packet-only replay without touching historical receipts, use the original `worker489.cjs`, a fresh destination inside this task's ignored `generated/replay/` directory, and the original jobs file for calibration/pilot1/pilot2. The exact invocation pattern is:

```
NOITA_DATA_ROOT="$PWD" EDIT_NAMESPACE=489000000 UV_THREADPOOL_SIZE=1 \
TMPDIR="$PWD/results/forced_plaintext_skeleton_20261030/generated/tmp" \
XDG_CACHE_HOME="$PWD/results/forced_plaintext_skeleton_20261030/generated/cache" \
node --single-threaded --v8-pool-size=1 \
results/forced_plaintext_skeleton_20261030/worker489.cjs \
results/forced_plaintext_skeleton_20261030/generated/calibration/jobs.json \
results/forced_plaintext_skeleton_20261030/generated/replay/calibration.jsonl \
FUTURE_UTC_UNIX_DEADLINE_SECONDS
```

Create the fresh replay directory first and substitute a concrete future Unix deadline; run one worker at a time. Saved packet hashes and jobs are pinned in each stage SEAL and the generated manifest. If ignored jobs are missing, reconstruct them from the following fully specified rule: calibration trials489000000+i,i=0..1998,mode=calibration; for pilot1/2 start j=489010000/489020000, choose the first four successive j with j%9<3, then the first four subsequent j with j%9>=3, incrementing j through every candidate; for level index k=0..4 use each selected trial+1008*k, mode=pilot, levels0/5/10/20/40. These eight trials are fresh at each level and EN4/FI4. Packet bytes must match the sealed originals; a replay reuses plants and supplies no new statistical observations.

The source, core, K0, TC and detector files are task-local copies of475, with all scientific routines unchanged. `worker489.cjs` adds the explicit repeat erasure, planting, independent physical replay and canonical measurement. `study489.py` owns threshold selection, the frozen repair and real aggregator/finalizer; `audit489.py` and `audit489.cjs` audit saved synthetic outputs only. Code seals pin the pre-pilot files; later audit scripts are additional checks and do not modify frozen code.

The inherited nine public books are in INPUT_CLOSURE.json, with runtime closure in ACTUAL_INPUT_PINS.json. If a book is absent, use its exact named public-source path and pinned hash; never substitute a different edition silently. This run found all nine locally. All temporary files and outputs belong inside this clone. Do not open the private fixture, Eye inputs, other pending files or the two excluded running-step directories.
