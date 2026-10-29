# Reproduce the stopped calibration

Use Python3.12+NumPy, Node and clang++ on macOS. No downloads or installs were required. Set NOITA_DATA_ROOT to a repository containing the exact nine public book paths/hashes in the step63 protocol; defaults to the owner repository. Outputs must be absent or use a fresh isolated checkout; historical receipts are never overwritten as cleanup.

From the isolated repository root, with its ignored result generated directory created and CLOCK_BASE.json initialized for the new measured four-hour attempt:

```sh
export PATH=/Users/vycdev/eyeloop/venv/bin:$PATH
export PYTHONDONTWRITEBYTECODE=1
export TMPDIR=$PWD/results/repetition_structure_catalogue_20261029/generated
python -B scripts/repetition_catalogue_20261029.py plan
python -B scripts/repetition_catalogue_20261029.py stage1
python -B scripts/repetition_catalogue_20261029.py stage2
```

Stage1 compiles two single-thread C++17 programs, runs generator controls and the fixed32step64bracket comparisons. Stage2 generates the1728specified source/key plans and uses at most two native workers to measure passages; all seeds and source pins are in PLAN.json. The expected stop is4/16calibrated,1432valid measurements and296UNPACKABLE. Do not execute power/main work after that stop. The stage3/stage4 entry guards were checked:both return before plant generation or Eye access. They remain unvalidated drafts for any successful future gate.

The closeout script writes this attempt's stopped-study report/ledger/map using existing receipts. It inventories only this task's own generated directory and the exact nine public source pins. Run research-map and artifact checks before committing. Generated packets, executables, logs, raw vectors and caches stay ignored; GENERATED_MANIFEST.json commits SHA-256 and sizes.
