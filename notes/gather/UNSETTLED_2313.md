# What would test the seventeen unsettled items

Lane 3, step 2313. Clock read with `date -u` at 2026-12-08 13:10:52 UTC; stages checkpointed at
13:24 and 13:27 UTC, with this sheet committed at 13:32 UTC (corrected in continuation; the first
draft named 13:41, which was later than the commit). **Record-only.** Transcribed, classified and costed; ran no research
code, evaluated no statistic and no formula, recomputed no count, and did no arithmetic at 83, 1,027,
the window lengths or the panel counts. Read: `results/gather_2307_20261208/unsettled.tsv` and
`docket.tsv` and `dedupe_map.tsv`, the three syntheses and their receipts, `AUDIT_2306_counts.md`,
`SPEC_2309_twoclass.md` (pointer only), `notes/EYE_FACTS.md`, the named rows at their own gather
notes and ranking receipts, and the journal's 2302, 2303, 2304, 2305, 2306 and 2309 result
entries (2303–2305 added in the fourth session, the 2312 result entry in the seventh, the 2315 plan
entry in the eighth, the run log `~/eyeloop/STATUS.md` in the ninth; see the continuation reading
log). Did not read or
cite `READINESS_2311.md`, lane 1's 2312 note or receipts, or `LEDGER_2312.md`; those steps have no
result entry. No network, no new body, no image, no Eye input. Receipts:
`results/gather_2313_20261208/` (`unsettled_audit.tsv`, `proposed_tests.tsv`, `docket_overlap.tsv`).
Counts: **0 sources, 0 information items, 0 idea rows** (two candidate pairs examined and not
admitted, greps recorded in `notes/pending/step2313_IDEAS_ROWS.md`). Proposed tests are designs and
are not counted as ideas or information.

## Five-line summary

1. **What was done:** transcribed the seventeen accepted contradictions and limits from the 2307
   docket verbatim (`unsettled_audit.tsv`, 17 rows, both `L6` spellings kept apart), classified each
   against the rows that decided it, wrote the smallest test for every entry that can be tested now,
   ranked them by plausibility per hour, and audited the sheet against its own quotes. Counts: 0
   sources, 0 information items, 0 idea rows; 40 docket rows and 169 kept map rows screened for
   overlap.
2. **The split:** six of the seventeen are testable from data committed here, two wait on data or a
   decision we do not hold, five are not tests at all, and four are already covered. The retired
   entry is `L6 / M15` (2303's two-class limit and the 2306 lost claim), now category (d) with a
   pointer to `notes/gather/SPEC_2309_twoclass.md`, whose own cost is 2–4 h on one worker if the
   owner ever runs it.
3. **The cheapest three:** the flat-draw null for C16 at 15 minutes, the split-to-endpoint count for
   L4 at 20 minutes, and the chart/order tabulation that settles C5 and C11 together at 40 minutes.
   None of the six proposed tests duplicates a docket row; four overlap a docket or kept row and are
   recorded with pointers, and two turn out to be rows the record already keeps below the cut.
4. **What cannot be settled with this data:** L2 and L21 need a hidden text and a declared text start;
   C12 is a resolution limit at this length; C6 and C9 are documentary; L9 is provenance and L18 is
   a unit choice. That is seven of the seventeen, and no pass over the same 1,027 cells can move any
   of them.
5. **What it means:** the unsettled list was thinner than it looked — four entries were already
   answered somewhere in the record and two more had written tests below the docket cut — and the
   real residue is five questions that need either a plaintext or an owner decision. Nothing was
   tested, nothing was decoded, and no readable text appeared.

## Stage 1 — the seventeen, transcribed

One row per entry, verbatim from `unsettled.tsv`, in its own order. Entry, kind and source rows are
copied unchanged; the two `L6` entries are labelled by their source note and never merged.
`unsettled_audit.tsv` carries the same rows with the full `why_no_live_test` cell; `diff` against
the 2307 receipt's own entry, source-row and why columns (`cut -f1,3,4`) is clean for all seventeen.
(A first draft of this line named `cut -f3,4,6`; the 2307 sheet has four columns, so the corrected
command is the one above and the comparison was re-run under it.)

| # | entry | kind | source row(s) | why there is no live test (abridged; full text in the receipt) |
|---|---|---|---|---|
| 1 | C5 | contradiction (2304) | F2291-21, F2291-22 | the fixed 83 against 82-or-86 and 432 numberings is a count question; the only proposal (I2304-4) is an idea row |
| 2 | C6 | contradiction (2304) | F2258-1, F2219-30 | five orientations against a six-member enum and the neutral naming is descriptive |
| 3 | C9 | contradiction (2304) | F2245-19, fact2 | provenance is documentary, not a test |
| 4 | C11 | contradiction (2304) | F2205-37, F2245-38, F2226-6 | the unique 0-82 order against a second 0-84 order needs the 36-order tabulation |
| 5 | C12 | contradiction (2304) | F2289-10 | a residual below one repeat in 1,027 is unobservable |
| 6 | C16 | contradiction (2304) | FACT3, FACT66 | flatness against an independent label draw has only a practice-deck control (I2304-7 is an idea) |
| 7 | L6 / M15 | limit (2303) and lost claim (2306) | I2228-3, I2230-2 | both supporting rows were struck by the 2306 audit and no other ranked test performs the 2-colouring check |
| 8 | L5 | limit (2303) | F2291-5 | which East body pairs with which West body has two surviving assignments |
| 9 | L9 | limit (2303) | F2291-13 | whether our panel is the maker's panel is a registry question |
| 10 | L18 | limit (2303) | fact9, fact34 | all eighteen windows or the 12/16 maximal subsets is a unit choice |
| 11 | L2 | limit (2303) | fact4, fact33 | equal hidden text is conditional on a relabelling premise |
| 12 | L3 | limit (2303) | fact170, fact171 | the glyph's role and the space convention depend on all 246 copied positions being true |
| 13 | L10 | limit (2303) | fact187, I2298-5 | I2288-8 reads reciprocal pair direction but not the four-way traversal |
| 14 | L4 | limit (2305) | I2301-20, I2278-3 | both of its cheap tests were struck; I2294-2 reads one cell pair, not the boundary's meaning |
| 15 | L6 | limit (2305) | I2292-1, I2289-4 | whether the head is one population or two is open |
| 16 | L19 | limit (2305) | I2302-1 | the terminal census is struck; I2274-18 reads tail-to-head continuation, not the last cell |
| 17 | L21 | limit (2305) | I2275-6, I2275-13 | two of three rows struck; the quotability half is docket 36 but the null reading needs a text start |

Seventeen rows, and the two `L6` spellings are separate rows 7 and 15 (`2303-L6-M15` and `2305-L6`
in the audit's `key` column). The 2304 entries come from the no-repeat/label merge, L2–L18 from the
window/set merge, L4–L21 from the opening merge, and row 7 is the window merge's lost two-class test.

## Stage 2 — classification

Against the rows that decided each entry, read at their own notes. Categories: (a) testable from data
already committed here; (b) testable only with data we do not hold, or after an owner decision;
(c) not a test at all; (d) already covered, with a pointer. The two fixed controls both hold: **M15/L6
is (d)** at `notes/gather/SPEC_2309_twoclass.md`, and **C9 is (c)** because 2307's own crosswalk reads
"documentary, not a test". Category (c) was not converted into a test anywhere in this sheet.

| entry | cat | one line of reason |
|---|---|---|
| C5 | a | the count is decidable from the committed per-triangle base-5 digits by recomputing the value multiset under the two tied charts; the chart menu is quoted, not held, so the test rebuilds it |
| C6 | c | both rows are documents, a code enum and a wiki numbering, and the committed transcription already carries five orientation labels beside a row delimiter, so the sixth member is the line delimiter |
| C9 | c | fixed control: whether any carrier states the glyph version is a documentary question about published statements; no observation on the glyphs answers it |
| C11 | a | whether an unbroken range is evidence about the glyphs or an artefact of choosing for significance is a tabulation over the 36 published orders, and the digits are committed |
| C12 | c | a filter at any retention above one repeat per 1,027 leaves a residual this corpus cannot resolve; the limit is the sample's resolution, not a missing test |
| C16 | a | the null is a draw, not new data: an independent label draw at the same length from the recorded counts, with the statistic fixed by FACT66 |
| L6 / M15 | d | fixed control: 2309 wrote the full test on the 246-pair graph after the 2306 audit voided the strike; **pointer `notes/gather/SPEC_2309_twoclass.md`**, cost 2–4 h if run |
| L5 | d | docket 8 (I2251-4) reads East 5 at the two disjoint full-coverage cells and is recorded as settling the pairing |
| L9 | c | whether a registry is the maker's registry is provenance; F2291-13 shows an equality pattern is not identical letters, and no count over our own three registries changes that |
| L18 | c | eighteen windows and the twelve- and sixteen-window maxima are the same panel under three units; which unit a bound assumes is a declaration, not an observation |
| L2 | b | the converse of the equal-word relabelling theorem needs the hidden words themselves; it waits on data the record does not hold |
| L3 | d | the drop-rule sensitivity the cell says is missing was run and accepted as fact 171 (31 pair drops, 143 offsets, 11 whole-window drops); naming the space glyph stays conditional |
| L10 | a | I2298-5 already writes the four-way test (margin agreement plus the initial-to-terminal entropy gradient) and the cells are committed |
| L4 | a | a positional coincidence is measurable without deciding meaning: whether the five cuts fall on the record's window endpoints or row seams more often than permuted cuts |
| L6 | a | the comparison is already written twice as kept rows I2292-1a and I2292-6 (60 min, ranks 7–8); "no live test" is a statement about the docket cut |
| L19 | d | the 2302 result entry records the ENDFIELD closing-field measurement (facts 107–108) finding no shared closing, which is why I2302-1 was struck as already answered |
| L21 | b | the quotability half is docket 36; the null half needs a declared text start, a convention the record does not supply and only the owner can fix |

Tally: **6 (a), 2 (b), 5 (c), 4 (d)**. The four (d) entries are not a single kind of finding:
M15/L6 was repaired after 2307, L3 and L19 were always answered in the record (a fact and a result
entry), and L5's test is a docket row the 2307 cell did not connect to its limit.

## Stage 3 — the smallest test for each testable entry

Six entries, five passes (C5 and C11 read the same table). Statistic, inputs, matched control, the
two readouts and the cost are in `proposed_tests.tsv`; the cost's owner is named in every row — the
row's own number where it states one, "estimate by this step" where it does not.

- **T1, C16 — the flat-draw null (15 min, estimate).** Statistic: Simpson flatness against
  independent label draws at the same length. Inputs: `data/derived/trigrams.csv` value column and
  FACT66's recorded counts and percentiles. Control: a draw from the observed counts and a flat
  eighty-three-way draw; the 40 L1249 practice sheets stay as the existing control. Pass: the eyes sit
  inside the draw interval, so "near-flat" is safe and "flatter than every practice sheet" is a
  practice-deck property. Fail: the eyes sit outside it, so the flatness is a property of the panel.
  Cost owner: I2304-7 says bookkeeping only; the time is this step's.
- **T2, L6 — head population versus fixed entry (about 1 h, row's own).** Statistic: each head
  label's body frequency, at the letter's ordinary share or near half with a partner. Inputs:
  `data/derived/messages.json` and `trigrams.csv`. Control: the body label table, with a label-
  preserving shuffle for membership. Pass: head labels confined to the head. Fail: head labels at
  body frequency; a mixture leaves both readings live and is reported as a mixture. Cost owner:
  I2292-6 ("about an hour"). This is **not a new design**: it is kept rows I2292-1a and I2292-6, and
  the receipt records them as the same run.
- **T3, C5 — the tied charts at one join (20 min, estimate).** Statistic: distinct-value count and
  gap-freeness of the cover with East 1's 27th triangle read 82 and at 86. Inputs: `trigrams.csv`
  digits and the 4,320-chart census quoted at F2291-21. Control: the other charts in the same menu.
  Pass: only the accepted chart keeps an unbroken range. Fail: the 86 reading changes the count or
  opens a gap. Cost owner: I2304-4 names the tabulation and gives no time; the estimate is this
  step's. The underlying datum is one number in an existing receipt — F2291-21 already prints the
  82-or-86 tie — and what T3 adds is its effect on the count.
- **T4, C11 — the 36-order table (40 min, estimate; shared with T3).** Statistic: value counts and
  gap-freeness over the 36 published orders, including the 0-84 order. Inputs: `trigrams.csv`
  digits and the 36 scheme definitions as quoted in F2205-37, F2245-38 and F2226-6. Control: the
  full menu (six fit) is its own null. Pass: the accepted order is the only one with an unbroken
  range together with the isomorphs. Fail: several orders give unbroken ranges, so "fewest symbols"
  follows from choosing for significance. Cost owner: I2304-4, no time stated; estimate by this step.
- **T5, L4 — cuts against endpoints and seams (20 min, estimate).** Statistic: how many of the five
  cut positions fall exactly on a recorded copy-window endpoint or a row seam, against permuted cut
  positions. Inputs: `messages.json` for the cuts and seams, FACT98's recorded endpoints. Control:
  permuted cuts, the method I2289-7 uses. Pass: an excess, so the splits are material edges. Fail: no
  excess, so they are not material edges in the published cells. Cost owner: the straddle form
  (I2289-7, 2303 rank 23) states 60 min as its own estimate; the endpoint form's 20 min is this
  step's.
- **T6, L10 — the four-way direction test (1.5 h, estimate).** Statistic: margin agreement and the
  initial-to-terminal entropy difference for each of four East/West order-and-direction arrangements,
  on all nine bodies. Inputs: `messages.json` cells, margins and line ends. Control: the text as its
  own control — the three non-published arrangements must fail. Pass: exactly one arrangement fits.
  Fail: two or more fit, so direction is not recoverable from the text. Cost owner: I2298-5 gives
  priority 1–2 and no time; the estimate is this step's. Fact 187 (READORDER3, step 2116) already
  ranks whole traversals over a seven-order menu from opening and copy evidence and is silent on the
  four-way East/West arrangement, which is the 2303 limits row's own wording; T6 is the four-way
  readout, not a redesign of that test, and the overlap is recorded in `docket_overlap.tsv`.

**Docket overlap.** All 40 docketed rows and all 169 kept map rows were screened by id and by key
nouns (order, chart, flat, histogram, split, boundary, seam, head, population, direction, traversal).
No proposed test duplicates a docket row, so none was dropped. Five overlaps matter and are recorded
in `docket_overlap.tsv`: T2 is I2292-1a/I2292-6 and T6 is I2298-5, both kept below the cut and
"absorbed" rather than re-listed as new designs; T5 is the endpoint restriction of I2289-7's straddle
count and should run in that pass; T1 shares the histogram-as-null with docket 4 (I2237-11) but not
its statistic; and T6's question was already answered inside a seven-order menu by accepted fact 187
(READORDER3), which ranks traversals by opening and copy evidence but says nothing about the
four-way arrangement. Three adjacent docket rows were checked and are not duplicates: 30 (label 66's
successors), 24 (head genre) and 38 (reciprocal pairs). A later session widened the noun screen and
added two more adjacencies to `docket_overlap.tsv` (rows 26 and 27): docket 15 (`I2274-20`, the
image-blocked maker-seam reading) is the same object as T5's cuts but a different method, and docket 13
(`I2237-10`, pooled versus per-body counting) is a different unit from L18's window panel. Neither is
a duplicate and neither changes a category.

## Stage 4 — rank and bound

Ordered by plausibility per hour, with the plausibility on the record's 1–5 scale. Rates are this
step's own scores divided by its own costs, not measurements of anything.

| # | test | entry | plausibility | cost | rate | what it would settle about the glyphs |
|---|---|---|---|---|---|---|
| 1 | T1 | C16 | 4 | 15 min | about 16/h | whether the flat histogram is a property of the glyph counts or of the label inventory |
| 2 | T3 | C5 | 3 | 20 min | about 9/h | whether one label value at one join is fixed or chart-dependent |
| 3 | T5 | L4 | 2 | 20 min | about 6/h | whether the cut positions are material edges in the published cells |
| 4 | T4 | C11 | 3 | 40 min (shared) | about 4.5/h | whether the label count is a property of the glyphs or of the selection criterion |
| 5 | T2 | L6 | 4 (record) | about 1 h | about 4/h | whether the nine head cells belong to the body population |
| 6 | T6 | L10 | 2 | 1.5 h | about 1.3/h | which end of a body is first |

T3 and T4 are one pass and are ranked together in practice; T2 keeps the record's own 4.0/h and is
placed below T3/T4 only because nine head cells cap what any result can say, which the 2305 limit
itself states.

**Cheapest three:** C16's flat-draw null at 15 minutes, L4's split-to-endpoint count at 20 minutes,
and the shared C5/C11 chart-and-order tabulation at 40 minutes. Together they are under an hour and a
half of bookkeeping on committed files, and none needs a key, a search or an image.

**What this data cannot settle at all, and why.** Seven entries: **L2**, because the converse of the
relabelling theorem needs the hidden words, which no ciphertext observation supplies; **L21**,
because the null reading needs a declared text start and the record supplies no convention for one;
**C12**, because a filter's residual at this length is below the sample's resolution, so no count over
the same cells can distinguish a ban from a filter; **C6** and **C9**, because both are documentary
statements about carriers rather than observations of the glyphs; **L9**, because whether our panel
is the maker's panel is provenance and cannot be turned into a measurement by crosswalking our own
registries; and **L18**, because which of three panel units a bound assumes is a declaration, not an
observation. None of these is a gap in the docket that more work on the eyes can close; each needs a
document, a plaintext, or an owner's convention.

The other four (M15/L6, L3, L5, L19) need no test at all, for the reasons in Stage 2. That leaves six
entries that a sitting could settle, and all six would settle a statement about the glyphs' own
description — their frequency profile, their label inventory, their edges and their reading
direction — none of them a reading, a key or a plaintext.

## Stage 5 — audit

- **Every entry once.** 17 rows, 17 distinct `key` values, and rows 7 and 15 are the two `L6`
  spellings kept apart by source note. Entry, kind, source-row and why cells `diff` clean against the
  2307 receipt.
- **Quotes grep once.** One distinctive phrase per entry (for example "432 numberings", "six-member
  enum", "is documentary, not a test", "two-class split", "one population or two", "content-free
  test") greps exactly once in `unsettled.tsv`, at its own row: 17 of 17.
- **Cost owners.** All six proposed tests name where their cost comes from: three are the row's own
  number (I2292-6, I2289-7's straddle form, I2298-5's priority) and three are this step's estimates,
  marked as such.
- **No statistic evaluated.** No formula, no count recomputed, no arithmetic at 83, 1,027, the window
  lengths or the panel counts; the only rates printed are this step's own scores per hour.
- **Five transcription defects found in the seventeen, left verbatim and recorded here.** (1) L5's
  source-row cell prints `F2291-5`, which is the five-glyph-return fact; the 2303 receipt names
  `F2291-18`, `F2291-19` and `F2297-15`, and the classification follows the receipt. (2) L9 prints
  one row where the receipt names four (`F2291-13`, `F2229-12`, `F2291-1`, `F2297-2`), a shortened
  list rather than a wrong one. (3) L10 omits `F2297-stage4` from the receipt's three rows. (4) L6's
  cell says "no live test compares the fixed-entry and pooled populations", but the 2307 map itself
  keeps I2292-1a and I2292-6 as live, which is why it is (a) and not (b). (5) L19's cell says there is
  no live cheap test, while its own strike reason — already answered by the 2302 result — is what
  makes it (d).
- **One status change since 2307** is confirmed and recorded as a pointer, not a claim: 2309 wrote
  the two-class specification, so M15/L6 leaves the unsettled list. The 2309 result's own cost for
  running it, if the owner chooses, is 2–4 h on one worker; nothing in this step runs it.

### Continuation re-audit (same step, second session)

The sheet was already committed when the earlier session ended; this session re-checked it and
changed no category, test or count. Re-run: the seventeen entry/source-row/why cells `diff` clean
against `results/gather_2307_20261208/unsettled.tsv`; all seventeen distinctive phrases still grep
exactly once in that file at their own rows; `data/derived/messages.json` still carries five
`orientation_labels` and a `row_delimiter`, supporting C6's (c); docket 8 still prints "East/West
pairing (2303 L5) and the side split" in its settles cell, supporting L5's (d); `data/derived/` still
holds both files named as test inputs; and facts 107–108 still record the ENDFIELD and ENDFIELD2
closing-field measurements, supporting L19's (d). `notes/gather/SPEC_2309_twoclass.md` exists and is
still the M15/L6 pointer. No source outside the earlier session's list was read, because the list
already covered every named place and this step carries no reading floor. Counts stay **0 sources,
0 information items, 0 idea rows**.

### Continuation re-audit (same step, later session)

Third session on the committed sheet. Re-ran the cell-for-cell comparison against
`results/gather_2307_20261208/unsettled.tsv` (17 rows, 0 differences), the seventeen-row and
two-`L6` checks, the category tally (6 a, 2 b, 5 c, 4 d) and the seventeen one-hit phrases (the
earlier paragraph said sixteen, a miscount: one phrase per entry, seventeen entries, re-verified one
hit each). Verified
every file the sheet names as an input or pointer exists (`data/derived/trigrams.csv`,
`data/derived/messages.json`, `results/easyplant360_1561_20261121/PERCENTILES.csv`,
`results/gather_2305_20261208/ranking.tsv`, `results/gather_2304_20261208/contradictions_to_tests.tsv`,
`results/gather_2306_20261208/registries.tsv`, `notes/gather/SPEC_2309_twoclass.md`,
`notes/EYE_FACTS.md`), that the map holds 169 kept of 256 entries, that docket 8 is the East 5
two-cell row at 30 min, and that ranking rows 7–8 are I2292-1a and I2292-6 at 60 min and 4.0/h.
Read the cited facts at their own numbers (4, 9, 33, 34, 107, 108, 170, 171, 187): each says what the
sheet's line says it says. One addition and no change of substance: accepted fact 187 (READORDER3,
step 2116) answers T6's question only inside a seven-order menu, so it is now recorded as a fifth
overlap in `docket_overlap.tsv` and named in the T6 bullet and the overlap paragraph; no category,
test, cost or count changed. Counts stay **0 sources, 0 information items, 0 idea rows**.

### Continuation reading log (same step, fourth session)

Clock at resumption: 2026-12-08 13:57 UTC. The earlier sessions named every source they used
except the three journal result entries for the merges this sheet classifies against, so this
session read those, and the lane's not-yet-visited list, and found nothing that changes a
category, test or cost.

- **Sources.** `~/eyeloop/RESEARCH_STATE.md` (13:52 UTC) and the journal's `## Iteration 2303
  result`, `## Iteration 2304 result` and `## Iteration 2305 result`. The state file's "Not yet
  visited" section is empty for this lane: all three territories are read out, no outside corner
  remains on a named property, and lane 3's next delta sweep is not due before 2026-12-11 06:58
  UTC. So the continuation's order-2 list holds nothing unread, order 3 ("references met so far")
  is the record already screened, and no sitting was padded to fill a clock.
- **Information.** (i) The 2303 entry states the two-class split rests on the 246 pairs being
  copies, with about 22 of them expected false at the parent detector's quoted precision; the
  2309 specification inherits that caveat and the M15/L6 pointer is unchanged. It also records
  that the 2303 note's 173-row count is 171 accepted plus 2 struck (`I2300-4`, `I2301-10`), which
  2306 repaired; our seventeen cite neither row. (ii) The 2304 entry confirms that the six
  contradictions with no named test are exactly C5, C6, C9, C11, C12 and C16 — rows 1–6 here —
  and that five of its ten ideas stand, none tested. (iii) The 2305 entry records the head's two
  incompatible readings (fixed entry versus pooled text) and keeps `I2292-1a` and `I2292-6` live
  at 60 min, which is the 2305-L6 category (a) pointer; `I2305-1` prices the same head census.
- **Ideas.** None admitted. These are re-reads of the record, not two accepted rows forcing a new
  prediction about the glyphs, so the counts stay **0 sources, 0 information items, 0 idea rows**.

Re-ran the sheet's own checks on the committed receipts: the entry/kind/source-row/why cells
`diff` clean against `results/gather_2307_20261208/unsettled.tsv` (17 of 17); the seventeen
one-hit phrases still grep exactly once each in that file; the category tally is 6 (a), 2 (b),
5 (c), 4 (d); both `L6` keys are present and distinct (`2303-L6-M15`, `2305-L6`); and every file
named above as an input or pointer exists.

### Continuation log (same step, fifth session)

Clock at resumption: 2026-12-08 14:03 UTC. The earlier sessions had already named and used every
source the task lists, and `~/eyeloop/RESEARCH_STATE.md` (13:52 UTC) still shows this lane's
not-yet-visited list empty and its next delta sweep not due before 11 December, so the continuation's
order-2 and order-3 lists held nothing unread. Rather than pad the clock, this session re-checked the
receipts and widened two screens.

- **Receipt integrity.** `results/gather_2313_20261208/unsettled_audit.tsv` has one header plus
  seventeen data rows with seventeen distinct `key` values and both `L6` spellings (`2303-L6-M15`,
  `2305-L6`); `proposed_tests.tsv` has one header plus six tests, one per testable entry (C5 and C11
  share one table but keep separate rows); `docket_overlap.tsv` had one header plus 25 rows before
  this session and 27 after. Entry, kind, source-row and why cells still `diff` clean against
  `results/gather_2307_20261208/unsettled.tsv`.
- **Widened noun screen.** Beyond the nouns named in Stage 3, this session grepped `docket.tsv` and
  `dedupe_map.tsv` for provenance, registry, unit, drop, phase, parity, colour/color, inventory,
  flat, chart, the value 82, the value 432, order, head, population, direction, traversal, seam,
  endpoint, split, cut, histogram, cover, gap, range, digit, triangle and multiset. Two live rows had
  not been screened: docket 15 (`I2274-20`, the image-blocked seam question) and docket 13
  (`I2237-10`, pooled versus per-body counting). Both are recorded as adjacencies, rows 26 and 27,
  and neither is a duplicate: docket 15 reads one seam from images where T5 counts five cuts by
  position, and docket 13 counts per body where L18 chooses a window-panel unit. No other hit named a
  question any proposed test asks; the rest are the rows already listed.
- **Status check after 2307.** The journal now carries result entries for 2308 and 2310, both
  ledger-only (seven strikes and one merge on idea rows; six status-cell repairs); neither touches an
  entry here. 2311's journal entry was read as a result entry only — its note is excluded from this
  step by rule and is not cited — and it counts docket readiness, holding the seventeen as a separate
  class without naming any of them individually. So no entry has changed status since 2307 except
  M15/L6, which 2309 covered: one status change, as the sheet says.
- **Information.** None new about the glyphs; every add is bookkeeping about the docket's own rows.
  **Ideas.** None admitted; the counts stay 0/0/0.

Re-ran the sheet's own checks after the edits: seventeen rows and both `L6` keys, the category tally
(6 a, 2 b, 5 c, 4 d), and the seventeen one-hit phrases in `unsettled.tsv`. No category, test, cost or
count changed.

### Continuation log (same step, sixth session)

Clock at resumption: 2026-12-08 14:12 UTC, one minute after the fifth session's commit. The
continuation asked for new sources in a fixed order until 110 minutes past 13:10 UTC; every named
place was already read and `~/eyeloop/RESEARCH_STATE.md` (14:12 UTC) still shows this lane's
not-yet-visited list empty, with no delta sweep due before 11 December and nothing owed until 2315
ends. The three territories the seventeen sit on are written out, so order 2 and order 3 of that list
hold nothing unread, and padding the clock with re-reads would add no source. Closed early under the
step's own rule ("stop when the sheet and its receipts are committed"), having re-run the checks:

- **Receipts.** `unsettled_audit.tsv` 17 data rows, 17 distinct `key` values, both `L6` spellings
  (`2303-L6-M15`, `2305-L6`); `proposed_tests.tsv` 6 rows; `docket_overlap.tsv` 27 rows. Entry, kind,
  source-row **and** why cells `diff` clean against `results/gather_2307_20261208/unsettled.tsv`
  (17 of 17 in each column). Category tally 6 (a), 2 (b), 5 (c), 4 (d).
- **Phrases.** All seventeen one-hit phrases still grep exactly once each in the 2307 sheet at their
  own rows.
- **Named files and rows.** Every input and pointer the sheet names exists; docket 8 is the East 5
  two-cell row at 30 min; ranking rows 7–8 are I2292-1a and I2292-6 at 60 min and 4.0/h.
- **No status change.** 2313 has no result entry, so nothing folded from it, and no journal entry since
  2310 touches an entry here. `notes/pending/step2313_IDEAS_ROWS.md` still declares zero rows.
- **Information and ideas.** None: nothing new about the glyphs, no two accepted rows read together
  forcing a prediction. Counts stay **0 sources, 0 information items, 0 idea rows**.

No category, test, cost or count changed in this session.

### Continuation log (same step, seventh session)

Clock at resumption: 2026-12-08 14:28 UTC. One source existed that the fifth and sixth sessions
could not have read, because it was posted after them: the journal's `## Iteration 2312 result`
entry, written at 14:12 UTC. It was read (that entry only; the 2312 note and receipts stay excluded by
this step's rule, and step 2315 is named by number, since it has no result entry). It changes no
category, test or cost, and it corroborates two lines this sheet already carries:

- **L6 / M15 (row 7).** 2312 lists the sixteen strike verdicts it repaired, one of them `I2230-2` —
  the second of the two rows the 2306 audit struck and the row this sheet names as the entry's
  supporting row. `I2230-2`'s cell in the ledger still reads "**Struck** (`## Iteration 2230
  result`): is struck as already covered; UNTESTED (gathering)", while `notes/gather/SPEC_2309_twoclass.md`
  finds that strike's reason void for the companion row `I2228-3` (C07 ran on the adjacency graph,
  not the aligned pairs) and gives the pair its test. That tension between a repaired ledger cell
  and the 2309 specification is the debt the journal assigns to the 2315 fold, which carries the two
  2309 rulings; it is a pointer, not a status change, and M15/L6 stays **(d)** at
  `notes/gather/SPEC_2309_twoclass.md`.
- **L4 (row 14).** 2312 names `I2278-3` as the case where a row "certified live while its section
  struck it", and its fold gate now files that row struck. This sheet's L4 line already reads both
  of the entry's cheap tests as struck, so the repair agrees with it. `notes/IDEAS.md` line 612 still
  prints the 2281-fold strike verbatim ("the type-diversity test is **void at a two-glyph head**"),
  which is the section 2312 is describing.

- **State and the reading list.** `~/eyeloop/RESEARCH_STATE.md` (14:15 UTC) still shows this lane's
  "Not yet visited" list empty, the next delta sweep not due before 2026-12-11 06:58 UTC, and 2313
  itself as in flight with no result entry. So order 2 and order 3 of the continuation's list hold
  nothing unread, and the only new source was the 2312 entry above.
- **Information.** (i) 2312 re-derived its own counts from the committed receipts (121 blind-spot
  rows splitting 82/16/5/18) and repaired 46 cells cell-only, with no row added or deleted; none of
  the seventeen entries is a blind-spot row, so no entry's evidence moved. (ii) The fourteen
  `I2239-*` Result cells still `gathering; unrun` are named; none is a source row here. (iii)
  `I2309-1` and `I2309-2` remain unfolded in `notes/pending/step2309_IDEAS_ROWS.md`, which is 2315's
  work and does not touch M15/L6's pointer.
- **Ideas.** None admitted; the counts stay **0 sources, 0 information items, 0 idea rows**. 2312 is
  ledger bookkeeping, not a statement about the glyphs, and no two accepted rows read through it force
  a new prediction about them.

Re-ran the sheet's own checks after the edit: `unsettled_audit.tsv` 17 data rows with 17 distinct
`key` values and both `L6` spellings (`2303-L6-M15`, `2305-L6`); `proposed_tests.tsv` 6 data rows;
`docket_overlap.tsv` 27 data rows; the entry, kind, source-row and why cells `diff` clean against
`results/gather_2307_20261208/unsettled.tsv`; the category tally 6 (a), 2 (b), 5 (c), 4 (d); the
seventeen one-hit phrases still one hit each. Closed early under the step's own rule, having added the
one source that was new.

### Continuation log (same step, eighth session)

Clock at resumption: 2026-12-08 14:36 UTC. The seventh session's commit (`9a2202060`, 14:33 local time
in its log) had already read the newest result entry in the record, and nothing newer exists: the
journal's last result entry is still `## Iteration 2312 result`, and the only entries after it are the
`## Iteration 2315 plan` paragraph and its task pointer, which carry no result. So the continuation's
order-2 list is empty again (`~/eyeloop/RESEARCH_STATE.md`, 14:12 UTC: this lane's "Not yet visited"
section blank, no sweep due before 11 December, 2313 in flight with no result entry) and order 3 has
nothing unread.

- **The one source this session added.** The journal's `## Iteration 2315 plan` entry (lane 1, 14:12
  UTC). It is a plan, not a result, and says nothing about the glyphs. Two of its named repairs sit
  next to entries here: it opens the ledger row for the panel test that the M15/L6 pointer cites
  (`I2309-TC`, the 2309 specification's own test) and it repairs `I2298-4`'s cost cell. Neither is a
  source row of any of the seventeen — L10's row is `I2298-5`, which the plan does not touch — so no
  category moves. What it does mean is that once 2315 has a journal result entry, the M15/L6 pointer
  will have a second address in the ledger alongside `notes/gather/SPEC_2309_twoclass.md`; that is
  recorded here as a forward pointer, not applied, because a plan is not a result and step 2315 has
  no result entry yet.
- **Not read, named by number.** Step 2314's sitting pack (lane 2) and the two files this step
  excludes; none has a journal result entry. The pack schedules docket rows, which this sheet has
  already screened by id, and the six proposed tests are for entries outside the docket, so no
  duplicate can arise from it.
- **Checks re-run on the committed receipts.** `unsettled_audit.tsv`: 17 data rows, 17 distinct `key`
  values, both `L6` spellings present and distinct (`2303-L6-M15`, `2305-L6`); entry, kind, source-row
  and why cells compared cell-for-cell against `results/gather_2307_20261208/unsettled.tsv` with zero
  differences in all four columns; category tally 6 (a), 2 (b), 5 (c), 4 (d); six of the seventeen
  one-hit phrases re-grepped, one hit each. `proposed_tests.tsv` 6 data rows, `docket_overlap.tsv` 27
  data rows. `notes/pending/step2313_IDEAS_ROWS.md` still declares zero rows and records its two
  refused candidate pairs with their greps.
- **Information.** None about the glyphs: the one new source is a work plan, and a plan about ledger
  bookkeeping predicts nothing about the published cells. **Ideas.** None admitted; the counts stay
  **0 sources, 0 information items, 0 idea rows**.

Closed early under the step's own rule ("stop when the sheet and its receipts are committed"), since
no unread source remains in any of the three orders. No category, test, cost or count changed in this
session.

### Continuation log (same step, ninth session)

Clock at resumption: 2026-12-08 14:39 UTC. The continuation asks for new sources in a fixed order,
so this session first looked for any that did not exist when the eighth session closed at 14:36: the
shared journal (`~/eyeloop/journal.md`) still ends at `## Iteration 2315 plan` with `## Iteration 2312
result` as its last result entry; the state file (`~/eyeloop/RESEARCH_STATE.md`, 14:12 UTC) still
shows this lane's "Not yet visited" section empty, no sweep due before 11 December and 2313 in flight;
and the run log (`~/eyeloop/STATUS.md`, 14:13 UTC) was read for the first time in this step as the one
remaining unvisited status document — it describes 2313 in general terms ("sorting the seventeen
questions … into testable now, needs data we do not have, or not a test at all, with a cost for
each") and names none of the seventeen, so it changes no classification. Order 3 of the continuation's
list ("references met so far") is the record already screened; no sitting was padded with re-reads.

- **Information.** None about the glyphs: the three documents above are bookkeeping about the loop,
  not observations of the panel. **Ideas.** None admitted; counts stay **0 sources, 0 information
  items, 0 idea rows**.
- **Checks re-run on the committed receipts.** `unsettled_audit.tsv` 17 data rows with 17 distinct
  `key` values and both `L6` spellings (`2303-L6-M15`, `2305-L6`); entry, kind, source-row and why
  cells compared cell-for-cell against `results/gather_2307_20261208/unsettled.tsv` (four columns,
  zero differences); category tally 6 (a), 2 (b), 5 (c), 4 (d); six of the seventeen one-hit phrases
  re-grepped in the 2307 sheet, one hit each; `proposed_tests.tsv` 6 data rows; `docket_overlap.tsv`
  27 data rows.

Closed under the step's own rule ("stop when the sheet and its receipts are committed"), since no
unread source remains in any of the three orders. No category, test, cost or count changed in this
session.

### Continuation log (same step, tenth session)

Clock at resumption: 2026-12-08 14:46 UTC. Checked the three live documents for anything posted after
the ninth session closed at 14:39: `~/eyeloop/journal.md` (last modified 14:11 UTC) still ends at
`## Iteration 2315 plan`, with `## Iteration 2312 result` as its last result entry; no result entry
exists for 2313, 2314 or 2315, so those are named by number only and their notes and receipts stay
unread by this step's rule; `~/eyeloop/RESEARCH_STATE.md` (14:12 UTC) still shows this lane's "Not yet
visited" section empty, no delta sweep due before 2026-12-11 06:58 UTC and 2313 in flight; and
`~/eyeloop/STATUS.md` (14:13 UTC) is the same run log read in the ninth session. The named places in
the task, the lane's not-yet-visited list and the references already screened therefore hold no unread
source, and this session added none rather than re-reading the record to fill a clock.

- **Checks re-run on the committed receipts.** `unsettled_audit.tsv` 17 data rows with 17 distinct
  `key` values and both `L6` spellings (`2303-L6-M15`, `2305-L6`); entry, kind, source-row and why
  cells compared cell-for-cell against `results/gather_2307_20261208/unsettled.tsv` (four columns,
  zero differences); category tally 6 (a), 2 (b), 5 (c), 4 (d); all seventeen one-hit phrases re-grepped
  in the 2307 sheet at one hit each; `proposed_tests.tsv` 6 data rows; `docket_overlap.tsv` 27 data
  rows; `notes/pending/step2313_IDEAS_ROWS.md` still declares zero rows with its two refused pairs.
- **Information.** None: no document changed since the ninth session. **Ideas.** None admitted;
  counts stay **0 sources, 0 information items, 0 idea rows**.

Closed under the step's own rule ("stop when the sheet and its receipts are committed"); the
continuation's reading order is exhausted and no source exists to read. No category, test, cost or
count changed in this session.

### Continuation log (same step, eleventh session)

Clock at resumption: 2026-12-08 14:50 UTC, with the continuation's reading window closing at 15:00
UTC. The three live documents were unchanged since the tenth session: `~/eyeloop/journal.md` (14:11
UTC) still ends at `## Iteration 2315 plan` with `## Iteration 2312 result` as its last result entry,
so 2313, 2314 and 2315 still have no result entry and are named by number only; `~/eyeloop/RESEARCH_STATE.md`
(14:12 UTC) still shows this lane's "Not yet visited" list empty, all three territories read out, and
the next delta sweep not due before 2026-12-11 06:58 UTC; `~/eyeloop/STATUS.md` (14:13 UTC) is the run
log already read. Orders 1–3 of the continuation's reading list therefore held no unread source, and
this session added none.

Two cells the sheet leans on were read for the first time at their own row, as a check rather than a
new source, and both say what the sheet says they say: docket 8 (`I2251-4`) is the East 5 two-cell
row, 30 min, its settles cell reading "East/West pairing (2303 L5) and the side split"; and docket 36
(`I2274-19`) is the quotability row at 30 min (the IDEAS kept-row table says 45), which is the half of
L21 the sheet leaves to the docket while the null reading waits on a text start. Neither check moves a
category.

Checks re-run on the committed receipts:

- `unsettled_audit.tsv`: 17 data rows, 17 distinct `key` values, both `L6` spellings present and
  distinct (`2303-L6-M15`, `2305-L6`); entry, kind, source-row and why cells compared cell-for-cell
  against `results/gather_2307_20261208/unsettled.tsv` — identical for 17 of 17 in all four columns
  (this session's first attempt used the wrong column numbers and printed a spurious mismatch; the
  audit sheet carries `key` first, so entry/kind/source-row/why are columns 2, 3, 5 and 6, and the
  comparison was re-run under that reading).
- Seventeen one-hit phrases, one per entry, re-grepped in the 2307 sheet: "432 numberings", "six-member
  enum", "is documentary, not a test", "0-84", "unobservable", "practice-deck control", "2-colouring
  check", "two surviving assignments", "registry question", "unit choice", "relabelling premise",
  "drop rule", "four-way traversal", "lost both of its cheap tests", "one population or two", "terminal
  census", "content-free test" — exactly one hit each, 17 of 17.
- Category tally 6 (a), 2 (b), 5 (c), 4 (d). `proposed_tests.tsv` 6 data rows (T5, T3, T4, T2, T6 in
  receipt order plus T1); `docket_overlap.tsv` 27 data rows; `notes/pending/step2313_IDEAS_ROWS.md`
  still declares zero rows and records its two refused candidate pairs with their greps.
- **Information.** None about the glyphs: the two docket cells read here are the docket's own
  bookkeeping, which the sheet had already screened by id. **Ideas.** None admitted; counts stay
  **0 sources, 0 information items, 0 idea rows**.

Closed under the step's own rule ("stop when the sheet and its receipts are committed"), the reading
order being exhausted. No category, test, cost or count changed in this session or any other.

### Continuation log (same step, twelfth session)

Clock at resumption: 2026-12-08 14:54 UTC, six minutes before the continuation's reading window closes
at 15:00 UTC. The three live documents were unchanged since the eleventh session: `~/eyeloop/journal.md`
(14:11 UTC) still ends at `## Iteration 2315 plan`, with `## Iteration 2312 result` as its last result
entry, so 2313, 2314 and 2315 still have no result entry and are named by number only;
`~/eyeloop/RESEARCH_STATE.md` (14:12 UTC) still shows this lane's "Not yet visited" section empty, all
three territories read out, and the next delta sweep not due before 2026-12-11 06:58 UTC; and
`~/eyeloop/STATUS.md` (14:13 UTC) is the run log already read in the ninth session. Orders 1–3 of the
continuation's reading list therefore held no unread source, and this session added none rather than
re-reading the record to fill the last minutes.

Checks re-run on the committed receipts, this session by parsing the TSVs rather than by `cut`:

- `unsettled_audit.tsv`: 17 data rows against the 2307 sheet's 17; entry, kind, source-row and why
  cells compared column-by-column through the two headers (`entry`, `kind`, `source_row`,
  `why_no_live_test`) — zero differences in 17 of 17. The audit adds four columns of its own (`key`,
  `source_note`, `category`, `reason`, `pointer`).
- Both `L6` spellings present and distinct: `2303-L6-M15` and `2305-L6`; 17 distinct `key` values, no
  duplicates.
- Category tally 6 (a), 2 (b), 5 (c), 4 (d).
- All seventeen one-hit phrases re-grepped in the 2307 sheet, case-insensitive: exactly one hit each,
  17 of 17.
- `proposed_tests.tsv` 6 data rows; `docket_overlap.tsv` 27 data rows;
  `notes/pending/step2313_IDEAS_ROWS.md` still declares zero rows with its two refused candidate pairs.
- **Information.** None about the glyphs: no document changed since the eleventh session. **Ideas.**
  None admitted; counts stay **0 sources, 0 information items, 0 idea rows**.

Closed under the step's own rule ("stop when the sheet and its receipts are committed"), the reading
order being exhausted and the window nearly out. No category, test, cost or count changed in this
session or any other.

### Continuation log (same step, thirteenth session — final)

Clock at resumption: 2026-12-08 15:00:09 UTC. The continuation sets the reading window at 110 minutes
from 13:10 UTC, which is 15:00 UTC, so the window had already closed when this session began and no
source was read. The four outputs were present and committed: `notes/gather/UNSETTLED_2313.md`,
`results/gather_2313_20261208/unsettled_audit.tsv`, `proposed_tests.tsv`, `docket_overlap.tsv`, plus
`notes/pending/step2313_IDEAS_ROWS.md`. All receipt checks were re-run independently of the earlier
sessions, by parser:

- `unsettled_audit.tsv` 17 data rows, 17 distinct `key` values, both `L6` spellings present and
  distinct (`2303-L6-M15`, `2305-L6`); entry, kind, source-row and why cells compared row by row
  against `results/gather_2307_20261208/unsettled.tsv` — zero differences in 17 of 17.
- Category tally 6 (a), 2 (b), 5 (c), 4 (d); the two fixed controls hold: `2304-C9` is (c) with the
  reason "documentary, not a test", and `2303-L6-M15` is (d) with the pointer to
  `notes/gather/SPEC_2309_twoclass.md`.
- Seventeen one-hit phrases, one per entry, re-grepped case-insensitively in the 2307 sheet: exactly
  one hit each, 17 of 17.
- `proposed_tests.tsv` 6 data rows (T1–T6); `docket_overlap.tsv` 27 data rows;
  `notes/pending/step2313_IDEAS_ROWS.md` still declares zero rows with its two refused pairs.
- `python scripts/check_artifact_budget.py` on the staged note: PASS, metadata only, 0 new bytes.

- **Information.** None about the glyphs; no document was read in this session. **Ideas.** None
  admitted; counts stay **0 sources, 0 information items, 0 idea rows**.

Closed under the step's own rule ("stop when the sheet and its receipts are committed"); the
continuation's reading window was already out. No category, test, cost or count changed in this
session or any other.

## Limits

This is a docket of designs. No test was run, no null was drawn, no count was taken and no cell was
read; every pass/fail line states what a result would mean, not what any result is. The classification
is a reading of the record at the rows' own notes, and where a cell's source-row column disagrees with
its own receipt the receipt is followed and the disagreement recorded rather than repaired. Costs are
the record's where it gives one and this step's judgement where it does not, and the judgement could
be wrong by a factor of two in either direction. Nothing here bears on the recovery gate, on any key,
or on readable plaintext; the seventeen are statements about the panel's description, and settling
all of them would still leave the messages undecoded.
