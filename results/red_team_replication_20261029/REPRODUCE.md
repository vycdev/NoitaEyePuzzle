# Reproduction

Use the Python 3.12 venv, scipy/numpy, Node and clang++. No packages were installed. Keep all task storage within the repository. The nine public source paths and hashes remain pinned in `results/fingerprint_catalogue_20261029/PROTOCOL.json`; set `NOITA_DATA_ROOT` to the checkout containing them. No private inputs are used.

The committed receipts describe this historical run. **Use a fresh output directory for replay; do not overwrite them or claim a new independent experiment.** Example shell setup:

```sh
export NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle
export NOITA_REDTEAM_OUT="$PWD/results/red_team_replication_20261029/generated/replay"
export NOITA_REDTEAM_START_UTC="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$NOITA_REDTEAM_OUT/generated"
export TMPDIR="$NOITA_REDTEAM_OUT/generated"
clang++ -O3 -std=c++17 scripts/redteam_counter_20261029.cpp -o "$NOITA_REDTEAM_OUT/generated/counter"
clang++ -O3 -std=c++17 scripts/redteam_detector_native_20261029.cpp -o "$NOITA_REDTEAM_OUT/generated/detector"
```

The frozen public deterministic detector replay and controls:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_detector_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_run_counter_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_counter_controls_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_affine_20261029.py
```

Regenerate the historical completed pilot packets, then compare the bounded counter. Existing ignored historical rows are used when present; the committed 485-row baseline supplies identical case IDs and expected endpoints when those ignored files are absent. Seeds, source/key algorithms and cell definitions come unchanged from step63:

```sh
node --single-threaded --v8-pool-size=1 scripts/redteam_packets_20261029.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_compare_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_dense_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_scope9_20261029.py
node --single-threaded --v8-pool-size=1 scripts/redteam_original_compare_20261029.cjs
```

The last command computes the 96 small dense subgraphs and original nine-ring witness. The adapter `run` in `redteam_run_counter_20261029.py` can compare those saved expectations; the compact `STAGE2_SUBGRAPHS.json` already retains each measured vector. These are post-initial-output original-source comparisons, not first independent outputs.

Reduced null, with 4×2048 samples and the written 65536/256 proposal schedule:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_null_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_null_audit_20261029.py
```

The audit consults original diagnostic function definitions **after** output exists. The original graph receipt is optional; if absent that comparison is recorded unavailable. The 32-packet Python/native detector audit and diagnostics comparison remain reproducible. The older step59 sampler exposure in this actual run is disclosed in the main report; replay does not remove that limitation.

Dose plants and complete fast endpoints:

```sh
node --single-threaded --v8-pool-size=1 scripts/redteam_dose_packets_20261029.cjs
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_dose_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_dose_fast_20261029.py
/Users/vycdev/eyeloop/venv/bin/python -B scripts/redteam_dose_summary_20261029.py
```

The full dose command owns its 1800-second deadline and two serial child queues, with 600 seconds/2 billion nodes per native packet. It may return partial results; capped counts are never exact answers. Compile `scripts/redteam_counter_batch_20261029.cpp` to `$NOITA_REDTEAM_OUT/generated/counter_batch` for the same-code single-process batch adapter. The actual run additionally used one serial low-dose anchor queue (`redteam_dose_priority_20261029.py`) under the same deadline while both original queues were blocked by dense packets. That Python process prepares input, then exec-replaces itself with the batch binary, creating no child. Run that only after the protocol exists and without exceeding six total worker processes; duplicates are checked and not counted as extra plants. The independent fast endpoint pass supplies all96 passage/extras/offset/noncommutation coordinates even if closure enumeration caps. For a genuinely new catalogue, freeze one cycle-length convention and a runtime-feasible protocol first; this replay does not authorize a new Eye fit or lookup.

Tracked per-stage JSON, CSV baseline, README and note are compact. Public synthetic packets, binaries, traces, null packets and logs remain ignored with SHA-256/size commitments in `GENERATED_MANIFEST.json`. The final source hash inventory and delivery checks are in `CHECKS.json` and `SOURCE_AUDIT.json`.
