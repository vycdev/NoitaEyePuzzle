# Reproduction

The task uses the exact 616 main input files at the lane 10 paths in `redteam.py`, the committed dependency closure and the 643 comparison artifacts at the lane 12 paths. The original inputs and generated comparison files are authenticated against the committed manifests; no Eye input is needed. The canonical detector and the source/key/null generator are shared. The copied `.cjs` and JSON generator dependencies are byte-identical to the 643 copies; hashes are in `SHARED_INPUTS.json`. The graph reducers, literal discovery, summaries and consumer are task-owned. Bootstrap seed is 6582026 and the exposed fixture seed is 6312026.

Preserve the original `generated/` and receipts first. For a new run create an empty owned generated directory and its temp/cache subdirectories, then run the sequential commands below. Set a fresh UTC start and preserve the original failure receipt separately; the corrected code is replayed, not the deliberate initial path-guard failure. The generated storage must be empty because seed replay uses exclusive output creation. Times and bootstrap-independent timestamps will differ.

```sh
mkdir -p results/dice24_repeat_map_redteam_20261030/generated/tmp results/dice24_repeat_map_redteam_20261030/generated/cache
REDTEAM_START=$(date -u +%s) /Users/vycdev/eyeloop/venv/bin/python -B results/dice24_repeat_map_redteam_20261030/redteam.py
REDTEAM_START=$(date -u +%s) /Users/vycdev/eyeloop/venv/bin/python -B results/dice24_repeat_map_redteam_20261030/consumer658.py
```

The second command uses a fresh start only for its clock guard; it does not rerun the census. `CLOCK.jsonl` and the receipts preserve original chronology. The initial path-guard error was fixed once, then authentication and all controls were rerun. The script forces one numerical thread and invokes only one Node worker at a time.

The final independent physical/null recheck can be repeated after both seed replay directories exist:

```sh
REDTEAM_START=$(date -u +%s) /Users/vycdev/eyeloop/venv/bin/python -B results/dice24_repeat_map_redteam_20261030/physical_recheck658.py
```
