# Reproduction

Requires the authenticated lane 10 step 616 main jobs and packet files and the lane 12 step 655 archived rows and summary, as well as the pinned 616 task-worker closure and public books at the repository paths in `PIPELINE_INPUT_CLOSURE.json`. This is an exposed replay, not a blind or fresh experiment. The original generator is shared. Worker copies are adapted only for the owned generated path and repository root; their original and archive pins are in `AUTHENTICATION.json`.

Preserve the entire existing ignored `generated/` directory and the committed receipts before a replay. Start with a fresh empty generated directory. With the current working directory at the repository root:

```sh
mkdir -p results/dice24_first_event_h_redteam_20261030/generated/tmp results/dice24_first_event_h_redteam_20261030/generated/cache
START659=$(date -u +%s) /Users/vycdev/eyeloop/venv/bin/python -B results/dice24_first_event_h_redteam_20261030/redteam659.py
/Users/vycdev/eyeloop/venv/bin/python -B results/dice24_first_event_h_redteam_20261030/compare659.py
```

The clock and timings differ on replay. The saved `generated/indices.json` specifies exact index ordering and permits the independent reconstruction to reproduce this run's own bootstrap. See `GENERATED_MANIFEST.json` for size and SHA-256 pins of ignored bulk and retained preliminary attempts. Inputs are read from their named source clones, never written there. The complete dependency closure is checked before control execution; the task worker and generated output are task-owned.
