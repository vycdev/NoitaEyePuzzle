# Reproduction

All inputs are synthetic. `AUTHENTICATION.json` pins the source closure, the step 616 archive and the book rotation; `COPIED_GENERATOR.json` identifies the unchanged generator copies. `PREPILOT_SEAL.json` freezes the scripts and jobs. `PREFLIGHT_PARTIAL.json` is an earlier checkpoint, not a pilot authorization; `PREFLIGHT.json` records the completed pre-pilot controls. The 16-block pilot is excluded. The 633 namespace and its uncredited pilot were not reused.

`GENERATED_MANIFEST.json` pins ignored bulk, including the complete packet streams, all raw lag arrays, per-packet rows and complete JSON tables. For the artifact budget, the original `ROWS.json` and `MAIN_REPORT.json` were moved unchanged to `generated/` after the completed validation; their hashes are in the manifest. The generated report is preserved as produced, including its over-wide missing-null bounds and an inappropriate subgroup verdict; see `CLOSEOUT_QC.json` and the narrative report. The measured run and its hard deadline are closed; do not restart its runner or reuse its seeds for a new study.

With the pinned public input closure and local bulk present, rebuild and compare the complete serialized report with:

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python -B results/dice24_corner_forward_replication_v2_20261030/closeout646.py
```

To reproduce eight main blocks, move aside the existing task-owned `generated/reproduce646/` directory, then run the following command. It regenerates exact packets with the frozen shared source/key factory and compares them, independently recounts physical outputs and lag arrays, and independently rediscovers complete passage sets. It makes no new sample or verdict. Its discovery output is written under task-owned generated storage.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 TMPDIR="$PWD/results/dice24_corner_forward_replication_v2_20261030/generated" /Users/vycdev/eyeloop/venv/bin/python -B results/dice24_corner_forward_replication_v2_20261030/reproduce646.py
```

The fixed-seed power stream is in `generated/power_cohorts.jsonl`; `power646.py` records the exact and 10,000-cohort calculations. The same paired reducer is used by the production report. The actual main runner requires the sealed checklist and power pass, checks the frozen file hashes, and uses exclusive packet output creation. Its time limit is intentionally fixed to the original run.

After the run, `graph646.py` had a whitespace-only closeout change to pass the staged whitespace check. The exact pre-pilot sealed bytes are retained as `generated/sealed_graph646.py`; `WHITESPACE_CLOSEOUT.json` records both hashes. The closed main runner deliberately rejects the changed byte hash.
