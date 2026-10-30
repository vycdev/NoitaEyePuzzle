# Reproduction

Run from the repository root with fresh empty owned `results/r63_depth_confusion_redteam_20261030/generated/` storage. Read only the three exact authenticated 644 main input paths under `/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/`, and the exact 667 historical vector and replay-engine files named in its committed manifest under lane 9. Do not write to either clone. The 644 committed manifest is materialized in owned generated storage. The 667 committed FREEZE.json is reproduced in this directory. No Eye or placement input is needed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 UV_THREADPOOL_SIZE=1
export TMPDIR="$PWD/results/r63_depth_confusion_redteam_20261030/generated/tmp"
mkdir -p "$TMPDIR"
git show 5e91fa8c:results/r63_held_out_card_20261030/GENERATED_MANIFEST.json > results/r63_depth_confusion_redteam_20261030/generated/manifest644.json
P=/Users/vycdev/eyeloop/venv/bin/python
$P results/r63_depth_confusion_redteam_20261030/auth.py
$P results/r63_depth_confusion_redteam_20261030/run.py control
$P results/r63_depth_confusion_redteam_20261030/run.py harness
$P results/r63_depth_confusion_redteam_20261030/audit.py
$P results/r63_depth_confusion_redteam_20261030/replay.py
$P results/r63_depth_confusion_redteam_20261030/verify_pins.py
$P results/r63_depth_confusion_redteam_20261030/pipeline.py pilot
$P results/r63_depth_confusion_redteam_20261030/pipeline.py main
$P results/r63_depth_confusion_redteam_20261030/pipeline.py validate
$P results/r63_depth_confusion_redteam_20261030/rebuild.py
$P results/r63_depth_confusion_redteam_20261030/manifest.py
```

For a later run, replace only the hard UTC deadline constants in `replay.py` and `pipeline.py` with a new clock and three-hour cap; preserve all scientific settings. Before replay verify that the 644 factory closure matches `5e91fa8c` and authenticate each named replay input against the 667 manifest and nine books against the 644 manifest. `pilot.py` in historical receipts is not used. `replay.py` invokes the authenticated shared factory under Node single-threaded mode and writes to an empty owned engine. `audit.py` independently measures those same reproduced packets. The initial incorrect fixture expectation and timer receipt, fixes and reruns are documented in FIXES.json; the final commands reproduce corrected code. Timing fields naturally change. Compare 667's committed CONFUSION.json and authenticated saved vectors only after running the frozen pilot and census. A real-time deadline or an input authentication failure must stop dependent stages.
