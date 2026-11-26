# Practice reproduction

Use macOS on Apple Silicon, Python 3.12, NumPy, python-sat and clang++. The
[frozen protocol](FREEZE.json) pins the source, solver, cohorts, framing and
cutoffs. The [source audit](SOURCES_FINAL.json) pins the public text bytes and
ranges. The data adapter restores missing books from the recorded public
Project Gutenberg URLs.

In a separate checkout, initialize `generated/driftrule_1810/` with a local
`.gitignore` containing `*`. Save a copy of this step's tracked receipts
before regenerating any. Keep the previous steps' inputs and receipts at
their pinned paths. Set a new UTC and `CLOCK_UPTIME_RAW` baseline in a local
copy of `START.json`. Each receipt and its start checkpoint use exclusive
names. Move only the replayed output receipts aside before calling a stage.

```sh
python -B -c 'import sys; sys.path.insert(0, "scripts"); from dr1810_drift import build; build()'
python -B scripts/dr1810_run.py 3
```

Stages `0`, `1`, `2` and `core-audit` regenerate practice prerequisites.
Stage 3 checks that the freeze and prerequisite bytes match origin/main
before reproducing the closed power panel. The replay above uses synthetic
practice decks. The published Stage 4 receipt records the authorized input
checks. Local guard files prevent duplicate input reads.
