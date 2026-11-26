# Reproduce the stage 1821 pilot

Use the step 1819 archive in an isolated checkout with the five named practice packets, their opened evaluator keys, the archived proposal files and the decoder build assets listed in PINS.json. Provide the cached National Library of Finland VRT archive listed in MODELS.json. The model builder can restore the two recorded English files from their original public mirror and verifies their archived hashes.

Move the published receipts out of the new checkout's output directory before initializing a new clock. Run these commands from that checkout's root with the repository's Python 3.12 research environment active.

```sh
python -B scripts/lr1821_run.py init
python -B scripts/lr1821_run.py pin
python -B scripts/lr1821_run.py models
python -B scripts/lr1821_run.py check
python -B scripts/lr1821_run.py pilot
python -B scripts/lr1821_replay.py
```

Compare the per-row gains and ranks in the five RANK files and the medians and gate verdict in STAGE1.json. The source audit records its origin revision and may cover additional public records when run from a later revision. The scorer uses archived packets, starting guesses, row menus and unrestricted root masks. Scoring reads no opened evaluator key. The grading routine compares the frozen score files to the archived keys.
