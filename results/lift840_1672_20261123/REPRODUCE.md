# Reproducing step 1672

Use the Python 3.12 environment and pinned packages, models and native libraries in the freeze. The run directory is `generated/lift840_1672/`. Keep its `tmp`, `cache`, `sources`, `packets` and `keys` directories ignored. `START.json` records the original macOS uptime anchor.

- `python -B scripts/lf1672_run.py precheck` verifies the prior protocol, replays a known-key toy and recomputes calibration lift values.
- `python -B scripts/lf1672_run.py calibration` runs the four retained full shuffle packets through the pinned prefix and one-row pool.
- `python -B scripts/lf1672_panel.py freeze` applies the stop rules and writes the selector commitment when the calibration qualifies. Publish it before the input stage.
- `python -B scripts/lf1672_panel.py inputs` draws fresh packets after verifying the published freeze. Publish the input seal before searching. It commits 4 plants, 4 full shuffles and 72 possible one-body null packets. The prefix recovery specifies which 8 nulls apply. Private seeds and source offsets are in the committed local answers. On regeneration, preserve the draw order of the seeded window selection and the key.
- `python -B scripts/lf1672_panel.py solve` runs the sealed order. Publish `DECISIONS.json` and `OUTPUT_SEAL.json` before running `python -B scripts/lf1672_grade.py`. The evaluator adapter restores the sealed request and worker metadata around the raw pool JSON. It runs the frozen grading logic and records its hash in `GRADE_REPLAY.json`.

A fresh execution needs a new uptime anchor, output directory, and commitments. The retained packets and keys are the reference for this draw and later crop experiments. The input seal, decision seal and raw stream pins let the evaluator verify their original bytes.
