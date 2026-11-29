# Reproduce step 2076

Use the step 2070 lane 3 storage, Apple Clang and the Python 3.12 research environment. Run in a fresh copy of the step-owned output directory or preserve the recorded JSON checkpoints. Start from the repository root. Record the UTC and macOS `CLOCK_UPTIME_RAW` start together in `START.json` with `hard_awake_s` set to 14400. The controller reserves three minutes for closeout.

```sh
~/eyeloop/venv/bin/python -B scripts/rr2076_run.py stage0
~/eyeloop/venv/bin/python -B scripts/rr2076_run.py stage1
~/eyeloop/venv/bin/python -B scripts/rr2076_panel.py freeze
```

Stage 1 gives each start up to 600 CPU seconds with the archived exact move. The diagnostic compares selection and exact replay after all eight outputs are sealed. Its choice controls the move-withheld protocol. The freeze pins the code, copied builds, models, historical pilot input packets and fresh drawing sources. The four book and framing files and three newer fragment pools come from the exact paths in the freeze. Source and key seeds use the frozen namespace and case labels in `rr2076_panel.py`. Pilot seeds use the original 2070 values.

Commit and push the freeze before Stage 2. Each case may use up to 1,500 CPU seconds and at most two native workers are active. The first scout is unchanged. Every repair restarts on the eight-wrong input. Re-scouting uses the supplied-site short ladder derived from co2012-v1. The final candidate uses exact S with a first-in tie break and independently replays before naming.

```sh
~/eyeloop/venv/bin/python -B scripts/rr2076_panel.py stage2
# Proceed only on a Stage 2 pass.
~/eyeloop/venv/bin/python -B scripts/rr2076_panel.py stage3
# Proceed only on a P20 pass with time for a report-only extension.
~/eyeloop/venv/bin/python -B scripts/rr2076_panel.py extension
```

The evaluator stores new sheets and answers separately from the solver folder. Only the solver packets are given to the solver controller, whose final outputs are sealed before grading. Software separation is by inputs and process, without a filesystem permission boundary. CPU-based native phases can change search trajectories across repeats. The original run's exact outputs are identified by their hashes in the seal and retention receipts.

The post-seal candidate audit compares each move in the retained re-scout stdout with the evaluator move using the transposition distance in `md2062_model.py`. It leaves the frozen selection and grades in place.
