# Reproduce the step 2067 practice-sheet oracle

Use macOS arm64 and the loop's Python 3.12 environment with NumPy. In a separate worktree with a new start receipt, make the pinned local step-2050 public-source and language files and the four retained step-2063 dev sheets available. The runner rebuilds the pinned reader in its own ignored build directory and copies only the two verified step-2059 source files from the read-only lane 2 archive. The Eyes and lane 3 are outside the inputs.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/sy2067_run.py oracle
python -B scripts/sy2067_audit.py
```

The historical start receipt anchors the awake deadline. For a separate repeat, use a fresh UTC and `time.clock_gettime(time.CLOCK_UPTIME_RAW)` anchor in the same receipt schema. The fixed oracle parameters and all eight dev draws are pinned in the receipts. The audit clarifies the historical `glyphs_observed` field and checks the alternate pooled-500 interpretation with the same votes. The empirical gate failed under both interpretations.
