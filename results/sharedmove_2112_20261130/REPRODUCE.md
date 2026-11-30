# Replay step 2112

Use a disposable checkout with Python 3.12, python-sat and CaDiCaL 1.9.5. Keep the pinned 2109 library, lexicon and named synthetic power sheets in their original paths. The round trip uses the step 2034 layout and ties metadata and the public source pins in the step 2000 protocol. The opened panel reads only the one-mover and paired shuffles named P01 through P10 in the pinned 2109 input seal. Step 2112 owns only this results directory, its six scripts and its two notes.

Run from the repository root. Substitute the current UTC instant for the start when starting a new replay. The replay writes only results for step 2112. Use the solver checkpoint and `scripts/sc2112_seal.py` after stopping the owned worker when at least three completed cases in either ten-sheet cohort fail to qualify. That bound is sufficient to stop the opened calibration.

```sh
py="$HOME/eyeloop/venv/bin/python"
"$py" -B scripts/sc2112_run.py stage0 --start "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
"$py" -B scripts/sc2112_run.py build
PYTHONPATH=scripts "$py" -B results/sharedmove_2112_20261130/generated/build/sc2112-v1.pyz stage1
"$py" -B scripts/sc2112_run.py closeout
```

Stages 2 and 3 are conditional. Stage 2 requires a recorded Stage 1 pass and four fresh public Project Gutenberg books, supplied in alternating EN and FI order as `--book ID:EN` or `--book ID:FI`. The driver pins the books, search build, settings, budget and outcome labels before generating packets. Stage 3 requires a recorded Stage 2 pass and permits one access to the pinned public transcription. The runner has no letter-naming stage.

The initial depth-first pass uses the pinned 2109 proposal ordering, word rules and native refuter for up to two CPU seconds per sheet. Prefixes ending at a space also face shared SAT propagation. The symbolic continuation quantifies over the whole pattern class. It adds physically necessary transport clauses on demand and replays every complete witness against the glyphs independently. A partial replay or a time cap provides no exclusion.
