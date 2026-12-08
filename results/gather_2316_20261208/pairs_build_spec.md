# The 246 pairs: build specification, nothing built

Step 2316, 2026-12-08. Record only. This file states why the pair table is **not**
materialised here and what an authorized later step must do to build it. No match,
no relabelling and no pair count is computed or printed in this step beyond the two
numbers already printed on the record (246 in each receipt), which the pack quotes.

## Why not here

The pair table is the set of window-implied glyph pairs that survive injectivity
(2303 L3/L7, docket tests I2240-12 and I2242-7 and I2237-4). Producing it means
re-running the 18-window alignment of `results/fixsize_2041_20261128/STAGE0.json`
and the collision removals of `results/windowimply_2013_20261128/STAGE0.json`
against the nine eye bodies. That run reads the eyes and produces a count; under
this record's gathering mode it is a measurement, and measurements are barred.
The 1,027 stream in this directory was transcription from an already-committed
derived file; the pair table would be a new computation on the eyes. Step 2316
therefore pins the receipts that carry the pair count and writes this recipe.

## Frozen inputs (hash-pinned in `manifest.tsv`)

| file | blob at pack commit `00eb5d9f9` | role |
|---|---|---|
| `results/fixsize_2041_20261128/STAGE0.json` | `1597835cf11a871529c051a2a0312296f3e5f140` | 18 window entries: `window` 1–18, each with `bodies`, `fork`, `width`, `starts`, `clocks_since_fork`, `clock_offset`; prints `unique_pairs`: 246; `status`: `STOP_NO_EQUAL_CLOCK_WINDOWS`, `gate_p`: `NOT_RUN` |
| `results/windowimply_2013_20261128/STAGE0.json` | `a522dcd9e9dcb27edc3b27e5998dc03c4b69a235` | `layout.windows` (18 entries), `extra_removals` (30 entries, kinds `same-alignment injectivity` and `composed chart injectivity`), prints `unique_aligned_pairs`: 246 |
| `data/raw/ngraham_trigrams.csv` | `be416cbdbbb67979930a78492bac25fbe2903cab` | the Pos rows East 1–East 5, West 1–West 4 the alignment reads |

## What an authorized later step must do

1. Load the 18 `windows` entries of `results/fixsize_2041_20261128/STAGE0.json`
   (keys listed above). Each entry fixes two bodies, a fork position, a width, two
   start positions, two clocks-since-fork values and a clock offset.
2. Re-run the alignment on the nine bodies from `data/raw/ngraham_trigrams.csv`
   (Pos rows East 1–East 5, West 1–West 4), applying the 30 removal entries of
   `results/windowimply_2013_20261128/STAGE0.json` in the order and grouping they
   record (`lost_unique_pairs`, `removed_occurrences`, `window`, `kind`).
3. Collect the surviving aligned pairs and compare the resulting count with the
   record's printed 246 twice: `unique_pairs` in the fixsize receipt and
   `unique_aligned_pairs` in the windowimply receipt. Both must reproduce 246.
4. If either printed number does not reproduce, stop and report — do not adjust a
   receipt cell, a protocol or the stream to match. Any repair is a new step with
   its own disclosure.

## Status

- Pairs built here: **0**.
- Pair count computed here: **none**.
- Alignment re-run here: **no**.
- This is a specification, not a result, and it earns no gate credit.
