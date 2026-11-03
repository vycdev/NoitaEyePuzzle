# Step 974 reproduction and custody

Use `/Users/vycdev/eyeloop/venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1`. The shell's `python` command is absent. All numerical library thread counts are set to one by `m67_974_common.py`. No package installation was needed.

The start timestamp and 210 awake / 180 machine minute limits are specific to the original run. A synthetic replay should use a new, separately owned result root and its own clock; preserve the original files. All seeds and original hashes remain in the committed receipts.

The original sequence was:

1. `scripts/m67_974_setup.py start`, then `proposal`; the final proposal freeze was committed before compiling engines or generating any plant. The metadata preflight rejected non-Finnish source candidates and allowed fewer than 2,048 eligible English words before the freeze. The engine source draft already existed, but had not been compiled or run.
2. `scripts/m67_974_controls.py`, then `scripts/m67_974_depth.py`. The first compiles the legality, brute-force and null libraries; the second validates the independent report-only batch interface against brute force.
3. `scripts/m67_974_campaign.py pilot`. It freezes the pilot, generates 16 plants and 16 nulls, seals all 32 outputs, grades them, and records exact per-body null maxima.
4. `scripts/m67_974_audit.py`, `scripts/m67_974_recount.py buildcheck`, and `scripts/m67_974_depth_recount.py check` validate source freshness, the unchanged CL action table and the separate full-forward recount engines.
5. `scripts/m67_974_campaign.py gate_freeze`, followed by `gates`, freezes before generating each four-plant, four-null cohort and seals the eight outputs before grading.
6. `scripts/m67_974_eye.py freeze`. Commit and push `EYE_RUN974.md`, `EYE_FREEZE974.json`, all pinned scripts and gate receipts before executing `scripts/m67_974_eye.py run`. The original runner refuses a second packet access or parent call. **Do not rerun the Eye command.** A new actual-input campaign needs new owner direction and gates.
7. `scripts/m67_974_recount.py run`, `scripts/m67_974_depth_recount.py run`, and `scripts/m67_974_close.py verify`, `report`, `manifest` independently verify the saved outputs and prepare delivery. Reading the saved task outputs for recount is not a new Eye search.

The copies of 969's conditioned source construction, 959's independent block detector, and 968's native null builder live entirely in the owned `scripts/m67_974_*` files. Historical scripts were not imported or executed. The CL rank-permutation reference is read as one function from the pinned 968 source for exact formula comparison only.

Public books are fetched from the exact Gutenberg URLs in `SOURCES.json`. The 3,030-word list is committed, so its exact naming domain survives changes to source-host headers. `PRE_GATE_AUDIT.json` records the historical source ID and hash audit. Step 973's read-only lane 1 freeze explicitly reuses the step 972 plants; no private corpus, game data or historical Eye answer is involved.

Bulk books, inputs, evaluator answers, outputs, libraries and caches are ignored under this task's `generated/` directory. `GENERATED_MANIFEST.json` records exact sizes and SHA-256 values. Output and answer hashes are also sealed before grading. This is procedural separation within one executor, not OS-enforced or human blinding.
