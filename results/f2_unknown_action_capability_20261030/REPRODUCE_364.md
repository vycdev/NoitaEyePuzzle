# Reproduction

Use Python 3.12 with PySAT/CaDiCaL195 from `/Users/vycdev/eyeloop/venv/bin/python`, macOS libproc, a single background worker, and 8 GiB worker memory. All paths below are from the repository root. Preserve the original sealed receipts: run a full experiment only in a separate copy of this task directory, with its start time reset, and do not overwrite the recorded outputs. The task uses synthetic data only.

The 20 tiny input files are copies of the files pinned in `INPUT_PROVENANCE.json`; obtain them from the explicitly named step 344 `generated/tiny_*` files in lane 3 and verify their sizes and hashes. Those files originate from step 187's physical-oracle sets. No other lane-3 work is read.

For a clean copy with a newly recorded start time and empty generated output directory (after restoring the 20 authenticated tiny files), execute sequentially:

```sh
mkdir -p results/f2_unknown_action_capability_20261030/generated/tmp results/f2_unknown_action_capability_20261030/generated/cache
/Users/vycdev/eyeloop/venv/bin/python -B results/f2_unknown_action_capability_20261030/run364.py
/Users/vycdev/eyeloop/venv/bin/python -B results/f2_unknown_action_capability_20261030/extra_controls.py
/Users/vycdev/eyeloop/venv/bin/python -B results/f2_unknown_action_capability_20261030/curve.py
/Users/vycdev/eyeloop/venv/bin/python -B results/f2_unknown_action_capability_20261030/distance_toy.py
/Users/vycdev/eyeloop/venv/bin/python -B results/f2_unknown_action_capability_20261030/validate364.py
/Users/vycdev/eyeloop/venv/bin/python -B results/f2_unknown_action_capability_20261030/report364.py
```

The sequence faithfully reproduces the original ordering deviation: the supplemental distance toy ran after the main draws. For a new compliant experiment, run that control before any pilot or main draw and freeze a new protocol; do not silently reclassify this experiment. `curve.py` generates seeds 364010000 and 364100000–002, seals each worker output, verifies the pilot and then automatically runs nine main cases only if the frozen advance rule passes. Never rerun the pilot as a retry or change its information/cap to force advancement. `validate364.py` requires that `generated/rebuild_empty` not already exist. With the original generated files present, rebuilding the report alone requires `report364.py` with a new empty destination argument; its output matches `report.md`. Environment/cache paths are repository-local. `GENERATED_MANIFEST.json` records the original ignored generated files; solver timings vary on reproduction.
