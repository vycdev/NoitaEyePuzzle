# Reproduce the practice-deck calibration

Use the pushed revision that first adds `FREEZE.json`, with Python 3.12
and NumPy in the loop virtual environment. The stage receipts give the
source edition and code digests, clock deadlines and exact control rules.
The original run start uses macOS `CLOCK_UPTIME_RAW`. For a separate
replay, copy the original receipts aside and rebase the start clock to the
new session. Remove only the replay's Stage 2 results, then run:

```sh
mkdir -p generated/panelfit_1835/tmp
export TMPDIR="$PWD/generated/panelfit_1835/tmp"
export PYTHONDONTWRITEBYTECODE=1
python -B scripts/pf1835_run.py reference
```

The runner restores four public Gutenberg editions by the step 1810 source
manifest and checks both the raw and normalized hashes. No other clone is
needed. Source, whole-key, reference and holdout seed namespaces are in
`pf1835_decks.py` and `pf1835_run.py`. The four generated reference JSONL
streams can be compared byte-for-byte against the size and SHA-256 pins
in `STAGE2.json`. They contain ciphertext hashes, draw counts and
statistics only. The records for the 80 control decks are committed in
that stage receipt.

The one-read Eye command is gated on the pushed freeze and both control
bars. Replaying practice calibration alone needs no Eye input. The audit
used no sealed material or saved game data.
