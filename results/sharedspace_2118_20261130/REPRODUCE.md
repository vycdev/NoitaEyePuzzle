# Replay step 2118

Use a separate checkout with Python 3.12, python-sat and CaDiCaL 1.9.5. The
[freeze](FREEZE.json) pins this solver, every source used directly by it, the
archived sc2112-v1 build, the shared geometry and the synthetic input index.
The [Stage 0 receipt](STAGE0.json) lists the exact ten archived plant files and
the supplied-key sheet. The [Stage 1 receipt](STAGE1.json) lists the exact
four opened inputs, read by label from the step 2109 index. The old native
refuter and the step 2107 lexicon are unnecessary for this check.

From the checkout root with no step 2118 outputs, run these commands with
`python` on the puzzle environment's PATH.

```sh
export PYTHONPATH=scripts
mkdir -p results/sharedspace_2118_20261130/generated
python -B scripts/ss2118_run.py freeze --start "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
archive=results/sharedspace_2118_20261130/generated/ss2118-v1.pyz
python -B "$archive" stage0
python -B "$archive" stage1
python -B "$archive" closeout
```

The solver runs one case at a time. It tries each surviving space placement
for one CPU second on the first sweep. If the sweep finishes with CPU time
left, it revisits deferred placements in their original order at the frozen
larger slices. A deferred placement is never counted as refuted. CPU-timed
placement counts can vary between replays. The per-placement timing files
and archive hash are recorded in [closeout](CLOSEOUT.json).

Stage 2 requires a durable Stage 1 pass before any fresh draw. It freezes the
plant labels and shuffle seeds up front, uses the four pinned public corpora,
and keeps solver input separate from the generated true state. Its shuffle
exchanges glyphs within the same sets of bodies while preserving both every
body's opening histogram and the full body histogram. Stage 3 requires a
durable Stage 2 pass before the single read of the pinned public transcription.
The solver checks possible space placements and never assigns names to letters.
