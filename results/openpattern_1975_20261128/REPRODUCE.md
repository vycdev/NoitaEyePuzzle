# Reproduce the frozen opening-pattern census

Inputs are the pinned public Kalevala texts and step 1967 framing, canonical openings and word hazards. See [RULE.json](RULE.json) for source hashes, seeds, exact prior weights and limits. The raw Eye file was read only after the rule was on origin and the fresh plant gate passed. To rebuild a handoff, the step 1967 canonical labels suffice and avoid another raw read.

From the repo root on macOS, with the loop Python and clang++ available:

```sh
STEP=results/openpattern_1975_20261128
BIN="$HOME/eyeloop/venv/bin/python"
mkdir -p "$STEP/generated"
export TMPDIR="$PWD/$STEP/generated" XDG_CACHE_HOME="$PWD/$STEP/generated"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
```

The [intake](STAGE0.json) recorded the comparison before source changes. The `intake` subcommand in `op1975_run.py` reproduces it with a fresh measured start and builds the unrepaired program in this step's generated directory. Use a separate checkout for a historical replay that needs a fresh START receipt with the current macOS `CLOCK_UPTIME_RAW` value as `awake_anchor`. Preserve the committed receipts. The final toy battery used seed base `19750300` with `op1975_toys.py`.

The original `eye` subcommand matched the raw blob and geometry, then stopped on a numeric-label comparison. Twelve-cell labels and truncated 24-cell labels can assign different numbers to the same glyph. The [intake amendment](RULE_AMENDMENT.json) records the stop and the pinned canonical source. The resumed stage used `op1975_eye_resume.py` after the amendment reached origin. Its handoff regeneration uses the same per-depth relabeling.

The bulk handoff manifest names each retained pack, its hashes and its exact regeneration command. To stream a contiguous rank range from one pack:

```sh
PYTHONPATH=scripts "$BIN" -B -c 'from op1975_model import build; build()'
"$BIN" -B scripts/op1975_handoff.py "$STEP/generated/eyes-k9" FI12 \
  --start 1 --limit 10 --awake-seconds 120
```

The stream emits one JSON object per pattern. Ranks start at one. The nine body rows use zero-based coordinates after the frame and `-1` for space. Nonnegative identifiers are unnamed classes in first-occurrence order across distinct prefix nodes. The output gives all cross-body classes in the guess and the subset of cross-body pairs forced by the space schedule and shared glyph histories. For a later solver, repeated classes are equality constraints and distinct classes are disequalities. Emit only the portfolio-sized range the solver will consume.
