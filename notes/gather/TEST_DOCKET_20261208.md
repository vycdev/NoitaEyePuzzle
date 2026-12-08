# Test docket: one merged, strike-audited list for the three property merges

Lane 2, step 2307. Clock read with `date -u` at 2026-12-08 09:57:14 UTC; the docket first closed at
10:45, the fourth continuation closed it at 11:05 and later continuations re-audited it, the last
recorded re-audit ending 11:31 UTC; a final pass read lane 3's step 2309 at 11:39–11:44 UTC. All
inside the two-hour limit. Consolidation only: no
test run, no formula evaluated, no count taken on the eyes,
no arithmetic at 83, 1,027, the window lengths or the panel counts, no network request, no code.
Read: `SYNTHESIS_opening` (lane 1, provisional, commit `85c9219b0`), `SYNTHESIS_windows_sets` plus
`AUDIT_2306_counts` and `ranking_delta.tsv`, `SYNTHESIS_norepeat_labels`, the three ranking
receipts, and (in the continuation) the `notes/IDEAS.md` fold tables for steps 2256, 2262, 2274,
2275, 2276, 2277, 2278 and 2279. Receipts: `results/gather_2307_20261208/`. Stage 1 also repaired
three stale cross-note citations, a reading-floor claim and a sitting count in
`SYNTHESIS_norepeat_labels` and its `COUNTS.txt` (and the two receipt cells that repeated the same
citations); no substantive claim, count or verdict in that note changed.

## Five-line summary

1. **What was done:** merged the named tests of the no-repeat/label merge (32), the window/set merge
   (72) and the opening merge (138) into one deduplicated, strike-audited, costed docket, and repaired
   the three cross-note citations the 2304 review flagged.
2. **The result:** the three merges' ranked tallies total 242 entries (32 + 72 + 138); adding the 26
   tests printed only in their notes gives 255 distinct test ids, of which 43 rows are docketed:
   39 live tests (35 priced, two with a cost unknown, 2 blocked by the image rule), 2 ledger facts
   and 2 struck rows kept for numbering;
   seven sitting rows cover the top twenty and the seventh sitting's six tests, though sitting 6
   carries no test once `F2229-17` is read as a fact; nothing was run.
3. **The strikes:** 14 ids are struck and 3 merged in the window merge's `acceptance.tsv` (the audit's
   screened-row tally is 13 struck plus the stage-7 `I2280-6`), 37 correction rows covering 36 ids are
   non-live in the opening's own status files, and 4 are struck or restated in the no-repeat merge. A
   continuation strike audit of the journal's own lists (the `notes/IDEAS.md` fold tables) found two
   docketed ids struck at the 2278 fold, `I2274-8` and `I2274-12`; both are replaced by live rows
   (`F2288-26`, `I2274-19`), and twenty-eight further non-live below-cut ids are now marked dropped or
   merged. Two docketed ids are struck in the journal itself, `I2237-10` at 2237 and `I2244-17` at
   2244; both stay in place for numbering, marked do not run, so the docket holds two struck ids.
4. **What cannot be settled:** seventeen accepted contradictions or limits have no live test, including
   the label count (C5), the orientation enum (C6), provenance (C9), the 0–84 order (C11), ban versus
   filter (C12), flatness (C16) and the window merge's lost two-class test (M15/L6).
5. **What comes next:** nothing in this docket may be run in gathering mode; the owner's choice of
   sitting is the next decision. The entry point the earlier draft named, I2294-2 at 10 minutes, no
   longer carries a sourced price (2324 marks it cost unresolved), so the cheapest priced rows are
   `I2258-1` (~15 min) and `I2237-11` (15–20 min).

## Answer

The three merges' ranked tallies total **242 entries (32 + 72 + 138), which resolve to 229 distinct
ids in the ranking receipts; 26 further tests are printed only in the notes, so 255 distinct test ids
are recoverable by name** (all 138 of the opening's tests are named in its receipts; only twelve are
printed in its top table). After the strikes **43 rows are docketed: 39 live tests (35 priced, two
with a cost unknown, 2 image-blocked), 2 ledger facts that are not tests, and 2 struck rows kept for
numbering**; the full map has 256 rows — 169 kept (40 docketed as the
2307 table stood, 129 live but below the cut), 11 merged and 76 dropped — covering the 255 named test
ids plus the one struck `I2280-6`, which is named only in the stage-7 log. Rows 41–43 come from two
2304 idea rows, `I2304-4` and `I2304-7`, which that map does not list and whose counts it therefore
does not move; the map is unchanged by this step. The continuation audit moved twenty-eight below-cut
ids from kept to dropped or merged because `notes/IDEAS.md` records them as struck, removed, absorbed
or answered; the opening merge still ranks them, but the strike wins.
The duplicates are of two kinds: six ids are ranked in two of the three merges' lists
(`I2256-15`, `I2267-12`, `I2281-10`, `I2294-5`, `I2291-6`, `I2301-20`), two more (`I2267-3`, `I2295-2`)
are ranked on one side and cited on the other, and one family is split across four
ids — the lag profile appears as `I2237-9`, `I2237-17`, `I2237-1` and `I2304-8`, where `I2237-1` is
struck and the other three are one pass. The most consequential single status is `I2301-20`: the split
equality count appears in all three merges, lane 1 ranks it fourth at 6.0/h, the 2301 fold struck it,
and the no-repeat merge's `C17` records that the strike's equivalence argument is itself contested. It
is **not live**, and the docket replaces it with `I2298-6`, the per-line anchor test the strikers merge
it into.

Four cross-note conflicts survive the merge and are recorded rather than smoothed. `I2267-3` is ranked
32nd in the window merge but is struck/merged into `I2270-4` by lane 1's status corrections. `I2278-3`
is third in the opening note at 7/h and struck at the 2281 fold. Both are dropped. The same test
catches two opening rows the first pass had docketed: `I2274-8` and `I2274-12` are struck in the 2278
fold's own list (`~~I2274-8~~ ... see the recorded split at 2`; `~~I2274-12~~ ... see I2274-19`), so
they are docket numbers 27 and 36 no longer. `I2274-8`'s point is carried by `I2294-2` and `I2301-9`;
`I2274-12`'s live form is `I2274-19` itself, which takes its slot. The docket's order
is a round-robin by each note's printed order (one row from 2304, one from 2303, one from 2305, repeat),
skipping struck and merged ids, with merged ids listed in the `other_ids` column. No new rate is
computed: each cost is the row's own figure or is labelled an estimate by the note that ranked it.

## Live status after 2324 (supersedes every dated count below)

Step 2324 applied lane 2's alignment receipt (`results/gather_2320_20261208/docket_align.tsv`) to this
table and changed no row number, question, statistic or settle code. The docket is closed on
completion at **43 rows = 39 live tests (35 priced, 2 cost-unknown, 2 image-blocked) + 2 ledger facts
(`F2229-17`, `F2288-26`, not tests and in no sitting) + 2 struck rows (`I2237-10` struck at 2237,
`I2244-17` struck at 2244, both kept for numbering, do not run)**. Row numbers are not reused and no
later step may renumber the table. Eleven cost cells now quote the figure their own gather row prints,
with `(2320's receipt, applied at 2324)`; two carry `cost unresolved` because no note prints a figure.
The dated 2307 continuation logs below that still say "40 docketed (38 runnable, 2 image-blocked)"
are history and are kept as printed.

## The docket (top 40, ordered by the round-robin rule)

| # | id(s) | question | cost | settles | status |
|---|---|---|---|---|---|
| 1 | I2237-9 (+I2237-17, I2304-8) | equal labels at lag two against the memory-1 chain; the signed profile is the same pass | 20–30 min plus a shuffled-label null (2320's receipt, applied at 2324) | C4, C13, L18 | live |
| 2 | I2240-12 | panel density against published duplicated-code density | 20 min | 2303 C2 | live |
| 3 | I2294-2 | are positions 2–3 a header field | 10 min (ledger only); cost unresolved: its own note prints no figure | opening C6, C11 | live |
| 4 | I2237-11 | plug-in histogram null for the adjacent-equal count | 15–20 min | 2304 C1, C8, C15 | live |
| 5 | I2242-7 | 23 injectivity drops against expected false ties | 0.5 h | 246-pair premise (L3, L7) | live |
| 6 | I2278-5 | is the post-head cell the most variable | 25 min | relation-slot reading | live |
| 7 | I2258-1 | L-L and D-D trigrams in the 83-value support | ~15 min | 2304 C6 | live |
| 8 | I2251-4 | East 5 at the two disjoint full-coverage cells | ~20 min (2320's receipt, applied at 2324) | East/West pairing (L5) | live |
| 9 | I2278-1 | eight different divergence lengths | 30 min | split geometry (M6, L4) | live |
| 10 | I2295-4 | equal-label distance profile above adjacency | about 1 h | C4 | live |
| 11 | I2288-7 | raw 130 and East 3's band order | 30 min | L13 | live |
| 12 | I2277-10 | recurring value in the discriminator slot | 30 min (docket only); cost unresolved: its own note prints no figure | head/slot reading | live |
| 13 | I2237-10 | pooled or per-body published counts | 30–45 min | C3, C14 | struck at 2237: a pooling audit of our own record, not a test of the eyes; kept for numbering, do not run |
| 14 | I2237-4 | union of forced pairs against an unconstrained sheet | 20–30 min, bookkeeping (2320's receipt, applied at 2324) | 2303 C3 | live |
| 15 | I2274-20 | is the seam after the head a layout seam | 45 min | M7 | blocked (image rule) |
| 16 | I2298-6 | repeats on row starts, two line re-casts | about 1 h | C3, C14 | live |
| 17 | I2281-1 | shared 24-glyph opening as devise | 45 min, published positions and counts only (2320's receipt, applied at 2324) | C2, C13 | live |
| 18 | I2290-10 | one subset with a changed convention | 1 h (2320's receipt, applied at 2324) | head convention | live |
| 19 | F2229-17 | lag-2/3 shortfall under a deck-cipher null | 2–3 h | C10 | ledger fact, not an idea; pointer GATHER_2229.md:289 |
| 20 | I2251-2 | random 5/4 re-split of the Jaccard | ~30 min (2320's receipt, applied at 2324) | L9 | live |
| 21 | I2270-4 | trace at a block boundary | 60 min | M7; absorbed I2267-3 | blocked (image rule) |
| 22 | I2295-3 | small label class at the doubled-letter rate | about 1 h | C1, C8 | live |
| 23 | I2288-9 | Waite sentence on one further unused wall | 45 min | L15 | live |
| 24 | I2256-6 | head as initial or monogram channel | 60 min | L14 | live |
| 25 | I2244-17 | no-double rule as a scoring filter | about 1 h | M8, M9, L18 | struck at 2244: an audit of how the record states fact 11, predicting a wording correction rather than anything about the glyphs; kept for numbering, do not run |
| 26 | I2248-1 | Korean ASCII string against East 1 | ~20–30 min, no key fitting, published text only (2320's receipt, applied at 2324) | L15 | live |
| 27 | F2288-26 | is raw 2 the second body cell, so the shared 5 is a body cell | 15 min | 2305 C6, C11; I2294-2's base | ledger fact, not an idea; pointer GATHER_2288.md:271 (fact table) |
| 28 | I2237-18 | Abelian squares at half-length 2–8 | 20–30 min | M28, C2 | live |
| 29 | I2281-5 | differences in the window's end-block | 30 min | L16, L17 | live |
| 30 | I2301-9 | successor dependence of label 66 | 60 min | 2305 C1 | live |
| 31 | I2234-1 | adjacent-equal count in a binomial band | 30 min | 2304 C1 | live (calibration half struck) |
| 32 | I2281-11 | one label-pair correspondence across pairs | 45 min | L17 | live |
| 33 | I2240-16 | period match above 2 | 30 min, linear (2320's receipt, applied at 2324) | periodic structure | live |
| 34 | I2247-8 | Finnish doubled-letter rate as an alias budget | 30 min, no naming (2320's receipt, applied at 2324) | C8 | live |
| 35 | I2281-13 | few distinct correspondences among differences | 45 min | L17 | live |
| 36 | I2274-19 | can the shared run be quoted alone, as a tag | 45 min, positions only, deferred (2320's receipt, applied at 2324) | M14, L8 | live |
| 37 | I2237-15 | body starts with 83 distinct glyphs | 30 min | M8 | live |
| 38 | I2288-8 | reciprocal raw pairs traversed oppositely | 45 min | L10 | live |
| 39 | I2274-18 | tail-to-head continuation of messages | 45 min, positions only (2320's receipt, applied at 2324) | L8 | live |
| 40 | I2244-5 | pair-distance distribution against a state-machine null | about 1 h | M29 | live |
| 41 | I2304-7 (sitting 7, T1) | Simpson flatness of the nine bodies' label counts against independent label draws at the same length | 15 min (2317's estimate; the idea row gives no time) | C16 | live |
| 42 | I2304-4 (sitting 7, T3) | distinct-value count and gap-freeness of the 1,036-group cover under the two tied charts | 20 min printed; the pass rebuilds the chart menu, which gathering mode bars, so the real cost is unknown | C5 | live, cost unknown |
| 43 | I2304-4 (sitting 7, T4) | value counts and gap-freeness over the 36 published orders, including the 0-84 order | 40 min shared with T3, through the same barred build | C11 | live, cost unknown |

**Absorbed, not numbered.** Three of the seventh sitting's six tests are kept rows that already exist
below the cut, so they get no docket number and are pointed at rather than duplicated. **T2** is kept
rows `I2292-1` (2305 rank 7, 60 min) and `I2292-6` (2305 rank 8, 60 min), which 2305 says to run
together, about 1 h; 2317 spells the first `I2292-1a` and the ledger row is `I2292-1`, so the pointer
is recorded and no row is invented for the spelling. **T5** is `I2289-7` (2303 rank 23, 60 min by
2303's estimate), its endpoint-on-cut restriction, run inside that straddle pass. **T6** is
`I2298-5` (2303 rank 53, 1–2 h as its own row states; 90 min in 2303's cost column).

The full field-by-field docket, including the statistic, its null and the exact inputs, is
`docket.tsv` for rows 1–40; rows 41–43 are in this note's table, in that file's own columns, in
`results/gather_2322_20261208/docket_after.tsv`, and the two blocked rows are kept because the owner
may read images where this lane may not.
Every cost in that table names its owner in the `cost_owner` column; rows 33 and 39 are unpriced in
their source and carry "estimate by 2305". The order follows the notes' printed orders, not a fresh
rate sort. `F2288-26` sits at 27 only because it replaces the struck `I2274-8` in the same note's
round-robin slot; that is a repair, not a rate promotion. The two high-rate rows the earlier draft
named here, `I2277-13` and `I2279-1`, are themselves struck or answered at their own folds and are
marked dropped in the map, as are the other twenty-eight non-live below-cut ids the continuation audit
found.

## The sittings (the top twenty, plus the seventh sitting)

| sitting | inputs | tests | total cost | stopping rule |
|---|---|---|---|---|
| 1 | the nine bodies' label stream, the observed histogram, the distance table already in the record, the published no-double and window counts and two line widths | 1, 4, 10, 13, 16, 31 | about 4.5 h | one pass; stop if the two line re-casts do not flip the sign |
| 2 | the 246-pair table, the eighteen-window panel, the density figures, the shared-opening positions and the published binned table | 2, 5, 14, 17, 20 | about 2.8 h | stop when the pair unit and the panel density are both priced |
| 3 | the published first, post-head and full-coverage cells, the raw 130 table and its candidate traversals | 3, 6, 8, 9, 11, 12 | about 2.6 h | stop when each cell question has a yes/no and no image is needed |
| 4 | the 83-value trigram support and the 42 excluded shapes | 7 | 15 min | one membership pass |
| 5 | published cells and images of the panels (test 18's base form needs only the cells) | 15, 18 | about 1.4 h | blocked in this clone by the image rule |
| 6 | English and Finnish corpora plus simulated deck-cipher plants | none: 19 is a ledger fact, not a test (2324) | — (no test) | not runnable: its only row is a fact, not a test |
| 7 | the nine bodies' label stream and the recorded percentiles, the published cells, the rowlayout receipts and, for two tests, a quoted census and quoted order definitions; one margin is not held | 41, 42, 43 (T1, T3, T4), plus T2, T5, T6 run as kept rows at `I2292-1`/`I2292-6`, `I2289-7` and `I2298-5` | 245 min printed (4 h 5 min); a 95-minute first slice | run in 2313's rank order; stop when T1's flat-draw placement and the T3/T4 count verdict are recorded, and do not start T6's margin half |

**Flag on sitting 7's two prices.** Both figures include T3/T4's chart-menu rebuild, which gathering
mode bars, so the sitting is not 4 h 5 min of lawful work here and its 95-minute first slice is not
either: the lawful part is T1, T5 and T2 at their printed 15, 20 and 60 minutes, with T3 and T4
costed as unknown until the menu can be rebuilt or the 4,320 charts are read elsewhere.

Every test 1–20 sits in exactly one sitting, except 19: `F2229-17` is rowed as a ledger fact at 2324,
so sitting 6 now carries no test; sitting 1 is not a new test but the shared stream the six counting
tests all read. Row 13 (`I2237-10`) is struck at 2237 and is not to be run, so sitting 1's "about
4.5 h" over-counts by that row's 30–45 min as printed. The seventh sitting's six tests sit in no earlier sitting: three were
written by 2313 after this docket closed (rows 41–43) and three are kept rows below the cut, pointed
at above rather than numbered again. Nothing was evaluated to join them: the joins are the rows' own
stated inputs. (Step 2316: the sitting section lists 21 tests, including `I2234-1` — docket test 31 —
in sitting 1; the per-sitting protocols and materials are in `notes/gather/SITTING_PACK_2314.md`.)

## What the tests cannot settle

The full table is `unsettled.tsv`. Seventeen entries:

- **2304's six:** `C5` (fixed 83 against 82-or-86 and 432 numberings), `C6` (five orientations against a
  six-member enum), `C9` (provenance), `C11` (the 0–82 order against a second 0–84), `C12` (ban against
  filter, unobservable at this length), `C16` (flatness against an independent label draw). Each is
  carried by rows and none has a ranked test; the proposals (`I2304-4`, `I2304-7`) are idea rows.
- **The window merge's lost test:** the East/West two-class split (`L6`, claim `M15`) had two supporting
  rows, `I2228-3` and `I2230-2`; the 2306 audit struck both, so the split now has no live test. The
  docket keeps `I2251-4` and `I2251-2`, which price the pairing and the binned split, not the colouring.
  Post-close refinement (lane 3's step 2309, commit `3ae7c04ee`): the strike *reason* for `I2228-3` is
  void, because the row 2306 called the same test ran on the within-record adjacency graph while this
  row asks about the cross-window aligned-pair graph. The two supporting ids are still non-live as ranked
  rows, and no live ranked test inside the three merges performs the two-colouring, so the entry stands;
  the question itself is open and unrun, and 2309's specification carries new ids outside this docket.
- **2303's other limits:** `L2` (whether the passages are equal hidden text), `L3` (the space convention
  under the 246 premise), `L5` (which East body pairs with which West), `L9` (whether our panel is the
  maker's), `L10` (reading direction) and `L18` (18 windows or the 12/16 subsets).
- **The opening merge's limits:** `L4` (what a split is an edge between — its two cheap tests, `I2301-20`
  and `I2278-3`, are struck), `L6` (head one population or two), `L19` (the terminal census, `I2302-1`
  struck) and `L21` (the head's null reading needs content; two of its three rows, `I2275-6` and
  `I2275-13`, are struck at the 2275 fold, and only the quotability half survives). This list is a
  result, not a to-do: no new test is proposed for it.

## Limits

Nothing was run, fetched or evaluated; no Eye input was read or hashed, no network request was made,
and no number here was taken on the eyes — every figure is a row's own. The opening merge is
provisional (lane 1 may still be writing), so its ranks are read at commit `85c9219b0`; the file has
since advanced to `af6af2dfe`, whose ninth sitting changed only bookkeeping tallies (claims, limits,
clock lines) and left `ranking.tsv` and the 138-test ranking unchanged. The 2306 audit was written
before the journal reached it; its result entry now exists (`notes/IDEAS.md`, "2306's result entry
now exists in the journal", added 2026-12-08 11:02 UTC) and `RESEARCH_STATE.md` records the review
at 11:03 UTC with 0 sources, 0 information items and 0 ideas. The review adds no cipher result and
regrades none of the audit's strikes, so those strikes are used as the task directs; step 2308's
ledger repair (`notes/gather/LEDGER_2308.md`, first commit 10:25 UTC) touched only idea rows,
`I2304-2/-3/-6/-9` struck and `I2304-10` merged, none of which is a docket id. The opening
note prints only twelve of its 138 ids in its top table; all 138 are named in its `ranking_pass*.tsv`
receipts and are mapped, and its live ids outside the top table are kept below the cut. The docket's
order is a round-robin by each note's printed order, not a re-ranking: the notes' own orders are by
consequence in places and by rate in others (the opening's rank 22 `I2262-1` states 2/h, below its
rank 33 `I2256-10` at 3/h), so this is a reading list, not a rate table. One rank-row label, `M42`,
is a claim id rather than a test id and is left out of the map. Two tests (`I2274-20`, `I2270-4`)
need images and cannot run in this clone. The strike lists are taken from the two audits, the
opening's own status corrections and, in this continuation, the journal's own fold tables; where a
sibling note still ranks a struck id, the strike wins and the conflict is recorded above. Zero
sources and zero information items were credited; no idea survived the two-row test.

### Continuation audit (started 10:41 UTC)

A fifth continuation (11:04-11:12 UTC) re-ran the four Stage-5 checks mechanically against the
committed receipts: 40/40 docket ids appear in the note their `source` field names; the four current
cross-note phrases grow exactly one hit each and the one vanished phrase zero (recorded in `C17`);
40/40 costs name an owner; and no docket id, canonical or alternate, appears in 2306's fourteen
struck rows, the opening's thirty-seven correction rows (thirty-six distinct ids; `status_corrections_pass4.tsv`
has no header row) or the four the 2304 review lists. The one qualified status is `I2234-1`, marked
live with its calibration half struck by 2304; the id itself is on no strike list. Nothing was changed
by this pass and no test was run.

A seventh continuation (11:10–11:18 UTC) opened no new source and found one residual defect: the two
receipts 2304 calls its "full table" still carried the pre-repair line citations and the stale
"second of 61". `merged_claims.tsv` (`M31`, `M32`) and `contradictions.tsv` (`C17`) now carry the row
id, the verbatim phrase and commit `85c9219b0`, and "fourth at 6.0/h"; a grep for `line 179`,
`second of 61` or `SYNTHESIS_opening.md 48` returns 0 in both receipts and in the note, and both
receipts keep their field counts. Recorded in `citation_audit.tsv` and in 2304's `COUNTS.txt`.

The continuation read only the strike and status entries already in the clone: the `notes/IDEAS.md`
fold tables for steps 2262, 2274, 2277, 2278 and 2279, and `~/eyeloop/RESEARCH_STATE.md`'s "Not yet
visited" section, which still records no unread lane-2 territory (next delta sweep not before
2026-12-11 05:30 UTC). It found eighteen ids the map still called kept although the journal records
them as struck, removed, absorbed or answered: the two docketed ones (`I2274-8`, `I2274-12`) were
replaced in their same-note slots by `F2288-26` and `I2274-19`, and the twenty-eight below-cut ones
are now marked dropped (twenty-six) or merged (two, `I2256-14` and `I2256-16`). This adds no source
and no information item: every finding is a status already on record,
and no test, count or formula was run. No idea follows from it.

An eighth continuation (`date -u` 11:16-11:22 UTC) opened the two ledger entries that landed while
the docket was being finished: 2306's own result entry and review (`notes/IDEAS.md`, added 11:02 UTC;
`RESEARCH_STATE.md`, 11:03 UTC, 0/0/0) and lane 1's step 2308 repair (`notes/gather/LEDGER_2308.md`,
first commit 10:25 UTC).
Both are bookkeeping only, so they add no source and no information item. Two checks followed from
them. First, the docket's only stale status sentence said 2306 had no result entry yet; it now names
the entry, the review and the fact that the review regrades none of the strikes. Second, every id the
ledger marks struck or merged was collected mechanically (awk over the five-column status field of
every `I`/`F` table row, 23 ids) and compared with the docket's 42 canonical and alternate ids: the
intersection is empty, so no docket row rides on a ledger-struck id, and 2308's eight status changes
(`I2304-2/-3/-6/-9` struck, `I2304-10` merged, `I2305-3/-4` struck, `I2306-SYN` void) name no docket
row. No test, count or formula was run, and nothing readable appeared because nothing was run.

A ninth continuation (`date -u` 11:21–11:24 UTC) opened no source and changed no row. It re-ran the
four Stage-5 checks from the committed receipts as an independent closing pass, and they pass: all
40 docket ids appear in at least one of the three sibling notes; the four current cross-note phrases
grow exactly one hit each and the one vanished phrase zero (as `C17` records); all 40 cost cells name
an owner; and the 2306 struck list (fourteen ids) and the opening's corrections union (37 rows, 36
distinct ids across `status_corrections.tsv`, `_pass3.tsv` and `_pass4.tsv`) intersect the docket's
40 ids in zero places. The docket and the 2304 repair are therefore closed as they stand: 242 ranked
entries, 255 named ids, 40 docketed, six sittings for the top twenty, seventeen unsettled
contradictions or limits, zero sources, zero information items and no live idea.

A tenth continuation (`date -u` 11:24-11:27 UTC) opened no source and changed no row. It checked the
one thing that can still drift under a finished docket — the sibling note being written by another
lane — and found it stable: `SYNTHESIS_opening`'s tip is still `af6af2dfe`, the commit this note
already names, and the four cited cross-note phrases re-grep to exactly one hit each and zero for the
one phrase `C17` records as vanished. `~/eyeloop/RESEARCH_STATE.md`'s "Not yet visited" section names
no unread lane-2 territory (next delta sweep not before 2026-12-11 05:30 UTC), so this lane cannot
add a source without inventing one. The continuation therefore ends the step here rather than reading
further: the task's own rule is that no reading floor applies to a consolidation step and that it
ends when the docket and the repair are complete, which they are. Zero sources, zero information
items, zero ideas; no test, count or formula was run and nothing readable appeared.

A twelfth continuation (`date -u` 11:29-11:31 UTC) opened no new source and changed no verdict, but
it closed one gap the earlier strike audit had left: the task's Stage 2 names "the journal's result
and strike entries from 2288 to 2306", and the earlier audit had compared only the status column of
`notes/IDEAS.md`'s row tables, not the prose of those result entries. Every docket id in that range
was grepped by `grep -F` and its hits filtered for `~~`, "struck", "merged into" or "removed" (the
receipt row is `citation_audit.tsv`, `strike-audit` / "journal prose 2288-2306 range"). Fourteen ids
were checked. Two are struck exactly as the docket already records — `I2301-20` at the 2301 fold and
`I2302-1` at the 2302 entry — and neither is docketed live (`I2301-20` is replaced by `I2298-6`,
`I2302-1` is the struck terminal census behind `L19`). Four more hit the filter on wording, not on a
strike: `I2288-9`'s "spaces removed", `I2294-2`'s "all five kept", `I2295-2`'s "kept", and the
2308 daily summary's list of other rows. No live docket row is struck in that prose, so the docket's
statuses stand as committed. Two further notes for the record: `notes/gather/GATHER_2307.md` does
not exist in this clone — this note is the step's state file, and the continuation that looked for
`GATHER_2307.md` found `TEST_DOCKET_20261208.md` instead; and 2304's `cross_synthesis.tsv` and
`spotcheck_top_tests.tsv` still quote the pre-repair phrasing ("line 179", "second of 61") because
they are the review's own record of the defect; the corrected tables are `merged_claims.tsv`,
`contradictions.tsv` and the note, so those two were deliberately not rewritten. No test, count or
formula was run; zero sources, zero information items, zero ideas.

A fourteenth continuation (`date -u` 11:34–11:36 UTC) opened no new source and changed no verdict.
`notes/gather/GATHER_2307.md` does not exist and `~/eyeloop/RESEARCH_STATE.md` still records no
unread lane-2 territory, so there was nothing to read that the step had not already read. Instead it
recomputed the four Stage-5 checks itself from the committed receipts rather than re-reading the
earlier audit's verdicts: all 40 docket ids grew at least one `grep -F` hit in the note their `source`
field names; the four current cross-note phrases grew exactly one hit each and the vanished fifth
zero; all 40 `cost_owner` cells are filled; and a `sort`/`comm` of the 40 docket ids against 2306's 18
non-kept acceptance rows and the 36 distinct opening-correction ids gave an empty intersection in
both cases. The check is written to `citation_audit.tsv` as a `reverify` row. The note is unchanged
otherwise and the docket stays closed: 40 tests, six sittings for the top twenty, seventeen
unsettled entries, zero sources and zero information items. No test, count or formula was run and
nothing readable appeared because nothing was run. The short id lists this pass compared lived in
`/tmp` and were deleted; the receipts are the only output.

A sixteenth continuation (`date -u` 11:38–11:44 UTC) read one genuinely new file: lane 3's step 2309
(`notes/gather/SPEC_2309_twoclass.md`, commits `3ae7c04ee` and `597e82d61`), which landed after this
docket closed and edits `SYNTHESIS_windows_sets.md`. It changes no docket id, cost or verdict, and it
corroborates the dedupe map: 2309's ranked-table repair drops ten ranks (`I2234-8`, `I2291-5`,
`I2291-1`, `I2228-3`, `I2237-1`, `I2228-5`, `I2291-3`, `I2291-6`, `I2255-6`, `I2291-7`) and redirects
three (`I2240-3`→`I2240-21`, `I2301-10`→`I2301-3`, `I2234-3`→`I2234-7`); a `sort`/`comm` of those
thirteen ids against the docket's 42 canonical and alternate ids (40 canonical plus `I2237-17` and `I2304-8`) is empty, and every one of the
thirteen already carries the same status and, where merged, the same carrier in `dedupe_map.tsv`. The
one substantive addition is a qualifier on the `L6`/`M15` unsettled entry, written above: 2309 shows the
2228 strike's *reason* is void (adjacency graph against aligned-pair graph), so the panel two-colouring
is open and unrun, while its two supporting rows remain non-live as ranked ids and no live ranked test
inside the three merges performs the check. The unsettled count stays seventeen and no docket row moved.
Two of the five Stage-1 checks were re-run after the edit: the repaired cross-note phrases still grow one
hit each, and `grep` for "reading floor" still returns only the honest sentence in the 2304 note. Zero
sources, zero information items, zero ideas; no test, count or formula was run.

A seventeenth continuation (`date -u` 11:44–11:46 UTC) opened no new source: `git fetch` then
`git log HEAD..origin/main` returns nothing, `notes/gather/GATHER_2307.md` still does not exist, and
`~/eyeloop/RESEARCH_STATE.md` records no unread lane-2 territory (its lane-2 sweep is not due before
2026-12-11 05:30 UTC). The working tree was clean and HEAD equalled origin/main, so the docket stays
closed on completion: 40 docketed tests (38 runnable, 2 image-blocked), six sittings for the top
twenty, seventeen unsettled entries, zero sources, zero information items, zero ideas. No test, count
or formula was run — including none at 83, 1,027, the window lengths or the panel counts — and nothing
readable appeared because nothing was run. The task forbids inventing work to fill the remaining
minutes, so none was invented.

A nineteenth continuation (`date -u` 11:46–11:47 UTC, the wall-clock close of the 110 minutes begun
09:57) opened no new source. It re-checked the three Stage-1 repairs in place: the `M31`, `M32` and
`C17` cells in `SYNTHESIS_norepeat_labels.md` and in `results/gather_2304_20261208/merged_claims.tsv`
and `contradictions.tsv` each cite a sibling row id plus a verbatim phrase read at commit `85c9219b0`,
and a single `grep` for "line 179", "second of 61" or "SYNTHESIS_opening.md 48" over those three files
returns no hit; the note's only statement about the screen's end is the honest one (no minimum reading
time applies to a synthesis, the screen stood exhausted); and the header's "Seven sittings" now agrees
with `COUNTS.txt`'s `sessions: seven` and with the closing section. `git status` was clean, so the
docket and its receipts are closed as committed: 255 named test ids, 40 docketed (38 runnable, 2
image-blocked), six sittings for the top twenty, seventeen unsettled entries, zero sources, zero
information items, zero ideas. Nothing was run, fetched or evaluated, including no arithmetic at 83,
1,027, the window lengths or the panel counts, so nothing readable appeared. `notes/gather/GATHER_2307.md`
does not exist in this clone; this note is the step's state file, as the twelfth continuation recorded.

## Changelog

**2026-12-08, step 2322:** rows 41–43 and the seventh sitting added (40 → 43 tests, six → seven
sittings, the sitting section no longer says it holds the top twenty only, and T3/T4's barred build
is priced as unknown); nothing else changed, and `results/gather_2307_20261208/docket.tsv` and the
40 rows it holds are untouched.

**2026-12-08, step 2324:** `docket_align.tsv` applied in place — 11 cost cells re-quoted from their own
gather rows, 2 struck statuses (`I2237-10`, `I2244-17`) and 2 ledger-fact statuses (`F2229-17`,
`F2288-26`) written, 2 costs marked unresolved, four live count sentences (the summary's two, the
Answer's parenthetical and a new closed-on-completion status block) plus the sitting-6 cell and the
sittings paragraph re-derived to 43 = 39 live tests (35 priced, 2 cost-unknown, 2 image-blocked) +
2 facts + 2 struck; no docket number, question, statistic or settle code changed.
