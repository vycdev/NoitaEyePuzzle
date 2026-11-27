# Step 1959 reproduction

Use the macOS Python 3.12 environment in `~/eyeloop/venv`, the `python-sat` version recorded in the protocol, and Apple Clang. The controller keeps two single-threaded solver workers at most. Its launcher sets hard private address-space and CPU limits before exec. The worker CPU cap includes construction and search. The wall deadline uses macOS `CLOCK_UPTIME_RAW`.

The intake verifies the four synthetic answers and all 16 plant/control packets against the immutable step-1956 manifest. It rebuilds the native guard and replays the archived Python model from `2dbc73090` on EN1 and FI1. Use the exact named generated files in that manifest. The predecessor's reproduction instructions regenerate those files if needed. The fresh generator uses the four pinned Gutenberg editions, the lengths and opening tree from the framing metadata, and the `FRESH_SEEDS.json` draw. The solver receives each packet's glyphs, labelled sites and opening prefix. The rest of the planted answer stays in evaluator storage, and fresh witness hashes are recorded before character scoring.

In a separate run workspace, pair the start timestamp in `cm1959_intake.py` with the new UTC start for its intake. Run the archived validation and the ladder with the recorded source, crib and seed pins. The original execution sequence was

```sh
~/eyeloop/venv/bin/python -B scripts/cm1959_intake.py
~/eyeloop/venv/bin/python -B scripts/cm1959_run.py validate
~/eyeloop/venv/bin/python -B scripts/cm1959_run.py freeze
# Commit and push the protocol and validated source.
~/eyeloop/venv/bin/python -B scripts/cm1959_run.py draw
# Commit and push the single post-freeze seed draw.
~/eyeloop/venv/bin/python -B scripts/cm1959_run.py experiment
```

For a replay, retain the original committed seeds and regenerate the practice inputs from the pinned predecessor packets using `make_case`. Identify the selected rung from `LADDER_DECISION.json` to regenerate the fresh packets using `cm1959_fresh.generate`. The tracked stage and result receipts contain the input and witness hashes. A separate replay-class search blocks the named plaintext of the first witness. Its exhaustion proves one named replay class even if two legal keys in that class were possible.
