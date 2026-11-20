# Reproduce EPLUS38

Run from the repository root with the owner's Apple Silicon Python environment. Use a fresh task-local clock and output directory when reproducing the recorded run. Keep the published receipts and generated outputs intact.

Read the four original scripts and the five named receipts in `PINS.json` with `git show b06879a83:<path>` in the lane 3 clone. Save copies under this run's ignored `upstream/` directory using the `ep1490_*` script names. Compare their Git blob IDs and SHA-256 digests to `PINS.json`. The engine itself matches the original byte for byte. `PORT.patch` covers the changed runner, watchdog paths and control adapter. The packet supplies the card count and known prefix.

The input pins lead to the opened step 1477 practice cases, the step 1480 shuffles, the fixed selector and its scoring tables. The step 1488 root exporter uses the same C++ source as the upstream engine. Its original binary and source pins can be resolved from the named lane 2 archive. The evaluator regenerates the already-opened keys from the public step 1438 seeds or verifies the step 1436 development key files. The archived certificates can be located from `CONTROL_INPUTS.json`.

Run the stages in order. The count-only pass must finish before the full-size controls. Publish the freeze before running the pilot.

```sh
~/eyeloop/venv/bin/python -B scripts/ep1490_run.py start
~/eyeloop/venv/bin/python -B scripts/ep1490_run.py stage0
~/eyeloop/venv/bin/python -B scripts/ep1490_run.py freeze
~/eyeloop/venv/bin/python -B scripts/ep1490_run.py stage1
```

The initial pilot command sealed both outputs and C1 choices before the archived comparison raised a path-type error. Run `~/eyeloop/venv/bin/python -B scripts/ep1490_resume.py` on the sealed outputs to finish the comparison without relaunching either solver. The original freeze stays byte-identical.

The panel entry point is `ep1490_run.py stage2` and requires the frozen pilot admission rule. The report-only union uses `ep1490_union.py` after a completed panel. A fresh run requires a Stage 2 pass and published source metadata, puzzle givens, and solver-output commitments before grading. See `FREEZE.json` for the fixed budgets and thresholds. Timed search counts and memory peaks can vary with system load.
