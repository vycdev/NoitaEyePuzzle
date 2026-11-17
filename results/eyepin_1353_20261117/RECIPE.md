# EYEPIN1353 receipts

`FREEZE.json` was committed before any fresh census. Its code pins include the
predictor, generator, pull enumerator and independent push enumerator. Ten
primary L1249/W4 cells and two supplementary W8/free cells have four prefix
fractions each. A cell scores only if all four predictions match distinct-text
counts. The finite source has eight toy texts, so uniqueness is conditional on
that source. No natural readability or Eye recovery is claimed.

Stage 0 copied the 1352 recipe to task-owned scripts. `REBUILD.json` checks exact
row/gauge tables and language costs; `RECORD_CHECK.json` distinguishes
alternative keys with the same text from alternative plaintexts or nulls.
`LM_SOURCE_PINS.json` contains the six exact public-source pins. Existing source
books are read locally, or read-only in lane 1 when absent locally.

One four-letter W4 call reached its internal 285-second bound without a count.
`CALL_CAP_CORRECTION.json` preserves that event. `ep1353_resume.py` runs the
unchanged binary on a disjoint partition of the eight already-fixed source
texts. `PARTITION.json` records all parts. Supporting key counts add; distinct
text IDs are united. Predictor, model, source, seed, enumerator and pass rule
stay fixed. Completed earlier cells are reused, not recomputed or replaced.
All numerical calls have a 299-second outer cap and one worker.

`CENSUS.json` and `CENSUS_SUMMARY.csv` contain exact distinct-text counts and
their frozen predictions. `AUDIT.json` compares full-key push decoding with
symbolic-name pull counting on a predeclared subset. Every emitted witness is
independently push-decoded in `FIBER_DIAGNOSIS.json`; this post-result diagnosis
does not regrade the predictor. `OLD_CELLS.json` re-scores the 1352 cells and is
explicitly not held out. `STAGE2.json` controls release of later stages.

Verify the compact receipts, all bulk hashes and independent counts:

```
/Users/vycdev/eyeloop/venv/bin/python -B scripts/ep1353_reproduce.py
```

Full deterministic regeneration uses a fresh timestamped directory below
ignored `generated/ep1353`, preserving these receipts:

```
/Users/vycdev/eyeloop/venv/bin/python -B scripts/ep1353_reproduce.py --full
```

Dependencies: existing Python 3.12, NumPy for the Stage 0 LM recipe, clang++
C++17. No installation or shared-environment edit. The prior 1352 tiny fixtures
used for its separate re-score are the existing local `generated/eb1352`
fixtures; their pins are in its committed `CENSUS.json`. All new packets,
binaries, books, language tables, partition outputs, temp and cache files are
task-local and listed in `BULK_MANIFEST.json`. Counts/predictions reproduce;
timings, executable build IDs and clock receipts are not claimed byte-identical.
