Run from repository root with the nine pinned public book paths present in /Users/vycdev/code/NoitaEyePuzzle as recorded in BOOKS.json. Only this task's generated directory is written. Use a single worker and one numerical thread:

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
node results/k0_word_phrase_edit_screen_20261030/run606.cjs controls
/Users/vycdev/eyeloop/venv/bin/python results/k0_word_phrase_edit_screen_20261030/analyze606.py controls
node results/k0_word_phrase_edit_screen_20261030/run606.cjs pilot
/Users/vycdev/eyeloop/venv/bin/python results/k0_word_phrase_edit_screen_20261030/analyze606.py pilot
node results/k0_word_phrase_edit_screen_20261030/run606.cjs main
/Users/vycdev/eyeloop/venv/bin/python results/k0_word_phrase_edit_screen_20261030/analyze606.py main
mkdir -p results/k0_word_phrase_edit_screen_20261030/generated/replay
rm -f results/k0_word_phrase_edit_screen_20261030/generated/replay/rows.json
node results/k0_word_phrase_edit_screen_20261030/run606.cjs replay
node results/k0_word_phrase_edit_screen_20261030/validate606.cjs
/Users/vycdev/eyeloop/venv/bin/python results/k0_word_phrase_edit_screen_20261030/differences606.py
```

`CLOCK.jsonl` is append-only and is not byte-reproducible. Main rows and tables are deterministic. Rebuilding `MAIN_TABLES.json` and `MAIN_PRIMARY.json` from main rows was compared byte-for-byte to the originally written tables; the saved comparison copies and all bulk sizes/hashes are in GENERATED_MANIFEST.json. Pilot seeds 606003000+ and main seeds 606100000+ are separate. Replays are the first eight groups in each language/law (32 groups); their keys and both bodies are physically checked and all packet/row fields compared canonically. Clearing the one replay row file above makes its destination empty before regeneration.
