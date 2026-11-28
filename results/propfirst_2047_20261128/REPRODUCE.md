# Step 2047 replay

Use Apple Silicon macOS with Apple clang 21, Python 3.12 and the repository virtual environment. Replay in a separate checkout with the named synthetic archives available. Move the replay checkout’s preexisting step 2047 result directory out of the way before creating the replacement. Keep the original checkout and its receipts. Set `PYTHONDONTWRITEBYTECODE=1` and place temporary files in the replay checkout's ignored `results/propfirst_2047_20261128/generated/tmp`.

Create a replay `START.json` in `results/propfirst_2047_20261128/`. Use the current UTC for `utc`, the current Python `time.clock_gettime(time.CLOCK_UPTIME_RAW)` for `start_awake`, and `10800` for `awake_cap_s`. The runner records stage entry and completion. Use these commands from the repository root.

```sh
python -B scripts/pp2047_run.py stage0
python -B scripts/pp2047_run.py order
python -B scripts/pp2047_run.py stage1
```

Run `python -B scripts/pp2047_run.py stage2` only after a Gate P pass. Stage 1 uses the order selected on the two named archives. Timing can affect the deepest node reached under a cap and thus the selected order. The original order, recipe, versions, inputs, controls and limits are pinned in `FREEZE.json`. The replays use unit advance and space site zero. The native runner gets only ciphertext, framing, word clauses and the supplied move. The frozen reader, if reached, gets only ciphertext, the returned deck and unit advance.

The toy oracle enumerates 720 decks per seed over every legal two-site bank. The 1,262 archived-prefix checks exercise the propagator alone, including two archives whose inherited word-rule violations were excluded from order selection. The native search traces contiguous decided flags through each body. A tie can assign a later cell across an undecided gap. Its flag becomes visible to the chart when the gap closes, and a completed schedule passes every assigned flag into the full-body fitter. A capped leaf leaves uniqueness unresolved. Propagation-only diagnostics treat a horizon survivor as an unresolved continuation.

Input and output seals name the retained packets and transcripts. Evaluator answers sit under the stage's ignored `truth/` directory. Answer hashes are saved before search begins and solver transcripts are sealed before grading. The solver consumes only its staged data. These are file-level seals inside the same checkout.
