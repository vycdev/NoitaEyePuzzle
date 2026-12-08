# Test docket: one merged, strike-audited list for the three property merges

Lane 2, step 2307. Clock read with `date -u` at 2026-12-08 09:57:14 UTC; note closed inside the
two-hour limit. Consolidation only: no test run, no formula evaluated, no count taken on the eyes,
no arithmetic at 83, 1,027, the window lengths or the panel counts, no network request, no code.
Read: `SYNTHESIS_opening` (lane 1, provisional, commit `85c9219b0`), `SYNTHESIS_windows_sets` plus
`AUDIT_2306_counts` and `ranking_delta.tsv`, `SYNTHESIS_norepeat_labels`, and the three ranking
receipts. Receipts: `results/gather_2307_20261208/`. Stage 1 also repaired three stale cross-note
citations, a reading-floor claim and a sitting count in `SYNTHESIS_norepeat_labels` and its
`COUNTS.txt`; no substantive claim, count or verdict in that note changed.

## Five-line summary

1. **What was done:** merged the named tests of the no-repeat/label merge (32), the window/set merge
   (72) and the opening merge (138) into one deduplicated, strike-audited, costed docket, and repaired
   the three cross-note citations the 2304 review flagged.
2. **The result:** the three merges' ranked tallies total 242 entries (32 + 72 + 138); adding the 26
   tests printed only in their notes gives 255 distinct test ids, of which 40 are docketed live
   tests; six sittings cover the top twenty; nothing was run.
3. **The strikes:** 14 ids are struck and 3 merged in the window merge's `acceptance.tsv` (the audit's
   screened-row tally is 13 struck plus the stage-7 `I2280-6`), 37 correction rows covering 36 ids are
   non-live in the opening's own status files, and 4 are struck or restated in the no-repeat merge; the docket
   contains none of them.
4. **What cannot be settled:** seventeen accepted contradictions or limits have no live test, including
   the label count (C5), the orientation enum (C6), provenance (C9), the 0–84 order (C11), ban versus
   filter (C12), flatness (C16) and the window merge's lost two-class test (M15/L6).
5. **What comes next:** nothing in this docket may be run in gathering mode; the owner's choice of
   sitting is the next decision, and the cheapest entry point is I2294-2 at 10 minutes.

## Answer

The three merges' ranked tallies total **242 entries (32 + 72 + 138), which resolve to 229 distinct
ids in the ranking receipts; 26 further tests are printed only in the notes, so 255 distinct test ids
are recoverable by name** (all 138 of the opening's tests are named in its receipts; only twelve are
printed in its top table). After the strikes **40 tests are live and worth docketing**; the full map has 256 rows — 199
kept (40 docketed, 159 live but below the cut), 9 merged and 48 dropped — covering the 255 named
test ids plus the one struck `I2280-6`, which is named only in the stage-7 log.
The duplicates are of two kinds: six ids are ranked in two of the three merges' lists
(`I2256-15`, `I2267-12`, `I2281-10`, `I2294-5`, `I2291-6`, `I2301-20`), two more (`I2267-3`, `I2295-2`)
are ranked on one side and cited on the other, and one family is split across four
ids — the lag profile appears as `I2237-9`, `I2237-17`, `I2237-1` and `I2304-8`, where `I2237-1` is
struck and the other three are one pass. The most consequential single status is `I2301-20`: the split
equality count appears in all three merges, lane 1 ranks it fourth at 6.0/h, the 2301 fold struck it,
and the no-repeat merge's `C17` records that the strike's equivalence argument is itself contested. It
is **not live**, and the docket replaces it with `I2298-6`, the per-line anchor test the strikers merge
it into.

Two cross-note conflicts survive the merge and are recorded rather than smoothed. `I2267-3` is ranked
32nd in the window merge but is struck/merged into `I2270-4` by lane 1's status corrections. `I2278-3`
is third in the opening note at 7/h and struck at the 2281 fold. Both are dropped. The docket's order
is a round-robin by each note's printed order (one row from 2304, one from 2303, one from 2305, repeat),
skipping struck and merged ids, with merged ids listed in the `other_ids` column. No new rate is
computed: each cost is the row's own figure or is labelled an estimate by the note that ranked it.

## The docket (top 40, ordered by the round-robin rule)

| # | id(s) | question | cost | settles | status |
|---|---|---|---|---|---|
| 1 | I2237-9 (+I2237-17, I2304-8) | equal labels at lag two against the memory-1 chain; the signed profile is the same pass | about 1 h | C4, C13, L18 | live |
| 2 | I2240-12 | panel density against published duplicated-code density | 20 min | 2303 C2 | live |
| 3 | I2294-2 | are positions 2–3 a header field | 10 min | opening C6, C11 | live |
| 4 | I2237-11 | plug-in histogram null for the adjacent-equal count | 15–20 min | 2304 C1, C8, C15 | live |
| 5 | I2242-7 | 23 injectivity drops against expected false ties | 0.5 h | 246-pair premise (L3, L7) | live |
| 6 | I2278-5 | is the post-head cell the most variable | 25 min | relation-slot reading | live |
| 7 | I2258-1 | L-L and D-D trigrams in the 83-value support | ~15 min | 2304 C6 | live |
| 8 | I2251-4 | East 5 at the two disjoint full-coverage cells | 30 min | East/West pairing (L5) | live |
| 9 | I2278-1 | eight different divergence lengths | 30 min | split geometry (M6, L4) | live |
| 10 | I2295-4 | equal-label distance profile above adjacency | about 1 h | C4 | live |
| 11 | I2288-7 | raw 130 and East 3's band order | 30 min | L13 | live |
| 12 | I2277-10 | recurring value in the discriminator slot | 30 min | head/slot reading | live |
| 13 | I2237-10 | pooled or per-body published counts | 30–45 min | C3, C14 | live |
| 14 | I2237-4 | union of forced pairs against an unconstrained sheet | 30 min | 2303 C3 | live |
| 15 | I2274-20 | is the seam after the head a layout seam | 45 min | M7 | blocked (image rule) |
| 16 | I2298-6 | repeats on row starts, two line re-casts | about 1 h | C3, C14 | live |
| 17 | I2281-1 | shared 24-glyph opening as devise | 25 min | C2, C13 | live |
| 18 | I2290-10 | one subset with a changed convention | 40 min | head convention | live |
| 19 | F2229-17 | lag-2/3 shortfall under a deck-cipher null | 2–3 h | C10 | live |
| 20 | I2251-2 | random 5/4 re-split of the Jaccard | 1 h | L9 | live |
| 21 | I2270-4 | trace at a block boundary | 60 min | M7; absorbed I2267-3 | blocked (image rule) |
| 22 | I2295-3 | small label class at the doubled-letter rate | about 1 h | C1, C8 | live |
| 23 | I2288-9 | Waite sentence on one further unused wall | 45 min | L15 | live |
| 24 | I2256-6 | head as initial or monogram channel | 60 min | L14 | live |
| 25 | I2244-17 | no-double rule as a scoring filter | about 1 h | M8, M9, L18 | live |
| 26 | I2248-1 | Korean ASCII string against East 1 | 45 min | L15 | live |
| 27 | I2274-8 | every copy-level difference positional | 15 min | M35 | live |
| 28 | I2237-18 | Abelian squares at half-length 2–8 | 20–30 min | M28, C2 | live |
| 29 | I2281-5 | differences in the window's end-block | 30 min | L16, L17 | live |
| 30 | I2301-9 | successor dependence of label 66 | 60 min | 2305 C1 | live |
| 31 | I2234-1 | adjacent-equal count in a binomial band | 30 min | 2304 C1 | live (calibration half struck) |
| 32 | I2281-11 | one label-pair correspondence across pairs | 45 min | L17 | live |
| 33 | I2240-16 | period match above 2 | not stated | periodic structure | live |
| 34 | I2247-8 | Finnish doubled-letter rate as an alias budget | bookkeeping | C8 | live |
| 35 | I2281-13 | few distinct correspondences among differences | 45 min | L17 | live |
| 36 | I2274-12 | second label-like element at each close | not stated | L8 | live |
| 37 | I2237-15 | body starts with 83 distinct glyphs | 30 min | M8 | live |
| 38 | I2288-8 | reciprocal raw pairs traversed oppositely | 45 min | L10 | live |
| 39 | I2274-18 | tail-to-head continuation of messages | not stated | L8 | live |
| 40 | I2244-5 | pair-distance distribution against a state-machine null | about 1 h | M29 | live |

The full field-by-field docket, including the statistic, its null and the exact inputs, is
`docket.tsv`; the two blocked rows are kept because the owner may read images where this lane may not.
Every cost in that table names its owner in the `cost_owner` column; rows 33, 36 and 39 are unpriced in
their source and carry "estimate by 2305". The order follows the notes' printed orders, not a fresh
rate sort: a reader sorting by the rows' own rates would put the opening's `F2288-26` (16/h, pass-6
rank 13) and `I2277-13`/`I2279-1` (6/h each) above several rows here. They sit below the opening's
curated twelve-row top table, so they are kept in the map and not promoted; promoting them would be a
re-sort this step may not do.

## The sittings (top 20 only)

| sitting | inputs | tests | total cost | stopping rule |
|---|---|---|---|---|
| 1 | the nine bodies' label stream, the observed histogram, the distance table already in the record, the published no-double and window counts and two line widths | 1, 4, 10, 13, 16, 31 | about 4.5 h | one pass; stop if the two line re-casts do not flip the sign |
| 2 | the 246-pair table, the eighteen-window panel, the density figures, the shared-opening positions and the published binned table | 2, 5, 14, 17, 20 | about 2.8 h | stop when the pair unit and the panel density are both priced |
| 3 | the published first, post-head and full-coverage cells, the raw 130 table and its candidate traversals | 3, 6, 8, 9, 11, 12 | about 2.6 h | stop when each cell question has a yes/no and no image is needed |
| 4 | the 83-value trigram support and the 42 excluded shapes | 7 | 15 min | one membership pass |
| 5 | published cells and images of the panels (test 18's base form needs only the cells) | 15, 18 | about 1.4 h | blocked in this clone by the image rule |
| 6 | English and Finnish corpora plus simulated deck-cipher plants | 19 | 2–3 h | stop when the shortfall is inside or outside the retraction's bands |

Every test 1–20 sits in exactly one sitting; sitting 1 is not a new test but the shared stream the
six counting tests all read. Nothing was evaluated to join them: the joins are the rows' own stated
inputs.

## What the tests cannot settle

The full table is `unsettled.tsv`. Seventeen entries:

- **2304's six:** `C5` (fixed 83 against 82-or-86 and 432 numberings), `C6` (five orientations against a
  six-member enum), `C9` (provenance), `C11` (the 0–82 order against a second 0–84), `C12` (ban against
  filter, unobservable at this length), `C16` (flatness against an independent label draw). Each is
  carried by rows and none has a ranked test; the proposals (`I2304-4`, `I2304-7`) are idea rows.
- **The window merge's lost test:** the East/West two-class split (`L6`, claim `M15`) had two supporting
  rows, `I2228-3` and `I2230-2`; the 2306 audit struck both, so the split now has no live test. The
  docket keeps `I2251-4` and `I2251-2`, which price the pairing and the binned split, not the colouring.
- **2303's other limits:** `L2` (whether the passages are equal hidden text), `L3` (the space convention
  under the 246 premise), `L5` (which East body pairs with which West), `L9` (whether our panel is the
  maker's), `L10` (reading direction) and `L18` (18 windows or the 12/16 subsets).
- **The opening merge's limits:** `L4` (what a split is an edge between — its two cheap tests, `I2301-20`
  and `I2278-3`, are struck), `L6` (head one population or two), `L19` (the terminal census, `I2302-1`
  struck) and `L21` (the head's null reading needs content). This list is a result, not a to-do: no new
  test is proposed for it.

## Limits

Nothing was run, fetched or evaluated; no Eye input was read or hashed, no network request was made,
and no number here was taken on the eyes — every figure is a row's own. The opening merge is
provisional (lane 1 may still be writing), so its ranks are read at commit `85c9219b0`; the file has
since advanced to `af6af2dfe`, whose ninth sitting changed only bookkeeping tallies (claims, limits,
clock lines) and left `ranking.tsv` and the 138-test ranking unchanged. The opening
note prints only twelve of its 138 ids in its top table; all 138 are named in its `ranking_pass*.tsv`
receipts and are mapped, and the 75 live ids that appear in those receipts but outside the top table
are kept below the cut. The docket's order is a round-robin by each note's printed order, not a
re-ranking: the notes' own orders are by consequence in places and by rate in others (the opening's
rank 26 `I2277-13` states 6/h, above its rank 11 `I2274-8` at 1.6/h), so this is a reading list, not a
rate table. One rank-row label, `M42`, is a claim id rather than a test id and is left out of the map.
Two tests (`I2274-20`, `I2270-4`) need images and cannot run in this
clone. The strike lists are taken from the two audits and the opening's own status corrections; where
a sibling note still ranks a struck id, the strike wins and the conflict is recorded above. Zero
sources and zero information items were credited; no idea survived the two-row test.
