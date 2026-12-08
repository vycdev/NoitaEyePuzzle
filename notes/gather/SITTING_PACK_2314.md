# Sitting pack: what each of the 21 in-sitting tests opens, ticks and records

Lane 2, step 2314. Clock read with `date -u` at **2026-12-08 13:55:41 UTC**; the two-hour limit ends
**15:55:41 UTC**. Record work only, in the family of 2307, 2311 and 2313: no test was run, no formula
evaluated, no count taken on the eyes, no image read, no network request, no source opened. Read:
`sittings_ready.tsv`, `passes.tsv`, `docket.tsv`, `readiness.tsv`, `quote_sufficiency.tsv`,
`rates.tsv`, `control_cells_2311.tsv`, `audit.tsv`, the six synthesis notes the docket cites
(`SYNTHESIS_norepeat_labels.md`, `SYNTHESIS_windows_sets.md`, `SYNTHESIS_opening.md`), the gather rows
named in `held_at`, and `notes/pending/step2311_IDEAS_ROWS.md` (this lane's own file, deleted in this
step). Receipts: `results/gather_2314_20261208/`. Counts: **0 sources, 0 information items, 0 ideas** —
a protocol is a design, and designs are not counted.

## Answer

**Twenty-one in-sitting tests are covered: six in sitting 1, five in sitting 2, six in sitting 3, one
in sitting 4, two in sitting 5 and one in sitting 6** — six sittings, each with a checklist, a printed
cost, an ordered test list, a stop rule and a materials row. Every test has a protocol naming the
committed file and the cell to open (copied from `held_at`, never guessed), the operation in plain
words, any formula quoted and left unevaluated, its control, the fields a sitter records, and one line
each on what a yes and a no would settle about the glyphs. **The safest sitting to run first is
sitting 4**: one test, `I2258-1`, at its printed 15 minutes, whose only input beyond committed cells is
a rule its gather row quotes in full, and it settles 2304's C6 and the 2023 shape claim — either a
forbidden L-L or D-D trigram exists or the ten predicted absences hold. The safest *fully held*
sitting is sitting 1 (6/6, about 4.5 h, no quote and no image). Nothing readable appeared; nothing was
run.

## Stage 1 — inventory

The 21 come from `sittings_ready.tsv` (test lists) and `passes.tsv` (sitting order and stop rules); the
cost and docket number are each row's own, read from `docket.tsv`.

| sitting | tests with docket # | printed cost |
|---|---|---|
| 1 | I2237-9 (1), I2237-11 (4), I2295-4 (10), I2237-10 (13), I2298-6 (16), I2234-1 (31) | about 4.5 h |
| 2 | I2240-12 (2), I2242-7 (5), I2237-4 (14), I2281-1 (17), I2251-2 (20) | about 2.8 h |
| 3 | I2294-2 (3), I2278-5 (6), I2251-4 (8), I2278-1 (9), I2288-7 (11), I2277-10 (12) | about 2.6 h |
| 4 | I2258-1 (7) | 15 min |
| 5 | I2274-20 (15), I2290-10 (18) | about 1.4 h |
| 6 | F2229-17 (19) | 2-3 h |

The tally is 6 + 5 + 6 + 1 + 2 + 1 = 21, and each sitting's test list and order equal `passes.tsv`
byte for byte (checked mechanically by `build_2314.py`). **Control (a) passes**: sitting 1 lists six
tests and `I2234-1` is one of them.

**One docket wording slip, recorded and not repaired.** The docket's sitting section is headed "the
top twenty" and its sentence says "Every test 1-20 sits in exactly one sitting", but its own table
lists test 31 (`I2234-1`) in sitting 1. The sheet therefore records 21 tests, and 2311 already noted
the same inconsistency. This is a wording defect in a sibling note, not a count to change here: the
pack covers all 21 and leaves the docket alone.

## Stage 2 — the protocols

`protocols.tsv` has one row per test, 19 columns: id, sitting, docket number, printed cost, readiness
status, `held_at` copied verbatim from `readiness.tsv`, row id, the exact file and cell to open, the
operation in plain words, the docket's question and statistic cells copied verbatim, the formula
quoted verbatim, the control, the fields a sitter records, what a pass means for that row, and one line
each for pass and fail.

**Convention.** *Pass* means the row's own question answered the way its wording predicts (for a count
row, its stated direction); *fail* means the other answer. Every pass/fail line is about glyph
properties — counts, positions, groupings, conventions — never about reading or decoding. Nothing was
evaluated to write them; each is the row's own `settles` field in words.

### Sitting 1 (six tests, about 4.5 h)

- **I2237-9.** Open `data/derived/trigrams.csv` value column and the nine `Pos` rows of
  `data/raw/ngraham_trigrams.csv`; count on the canonical stream (drop the first value of each message,
  `GATHER_2258` F2258-9). Count positions with `label_i = label_{i+2}`; place the count against the
  memory-1 no-repeat chain. Formula quoted: "mean 12.30, P(0) = (81/82)^1009". Control: matched null
  (the memory-1 chain). Record the lag-2 count, the chain's mean and P(0) as quoted, the per-body
  contribution, and the signed profile `I2237-17` with the join `I2304-8` from the same pass. A pass
  (a deficit) settles C4 on the window/chance side and prices C13 and L18; a fail leaves the
  zero-doubles compatible with a memory-1 process and C4 open toward adjacency.
- **I2237-11.** Open the same value column and build the histogram (not tabulated). Compute the
  adjacent-equal count the observed histogram would give as a plug-in null and compare with the
  observed zero. Formula quoted: "at least about 12.3". Control: plug-in histogram. Record the
  histogram summary, the expected count, the observed count and the verdict. A pass (expected at least
  about 12.3) puts the zero outside every i.i.d. null built from that histogram, settling C1's null
  side and pricing C8 and C15; a fail leaves i.i.d. histogram families unexcluded.
- **I2295-4.** Open `results/retspec_1248_20261110/GAPS.csv` (`body,gap,count,exposure,...` rows) and
  `notes/EYE_FACTS.md` facts 28 and 38. Read equal-label counts by distance; check whether counts just
  above adjacency follow chance or a floor. No formula printed; the null is stated as chance above
  adjacency. Record counts by gap, the four bands and first returns as printed, and the verdict. A pass
  (chance-like) makes the zero an adjacency-only floor and settles C4 on the window side; a fail (a
  floor) settles it on the adjacency reading.
- **I2237-10.** Open `notes/EYE_FACTS.md` facts 2 and 7. Label each published no-double and window
  count pooled or per body from the row's own text. Formula quoted: "per-body p ≈ 0.31" (the docket
  adds "n about 100"). Control: none required by the row — it is bookkeeping on published counts. A
  pass (every count assignable) settles C3 and C14 per count; a fail leaves a count's unit unlabelled.
- **I2298-6.** Open the value column and `notes/gather/GATHER_2298.md` rows F2298-34 and I2298-6.
  Count repeats by position at the printed width, then at widths 6 and 7. Formula quoted: "re-cast at
  6 and 7". Control: none required by the row; the re-casts are its own check. A pass (clustering and
  movement) settles the per-line anchor in C3/C14; a fail leaves the line unit unsupported.
- **I2234-1.** Open the value column and count adjacent equals on the canonical stream. Formula
  quoted: "binomial band around 12.4". Control: matched null (binomial band, i.i.d. draw). A pass
  (inside the band) means the zero carries no null-side evidence and C1 is priced that way; a fail
  (outside) gives the rule a null-side calibration.

### Sitting 2 (five tests, about 2.8 h)

- **I2240-12.** Open `results/fixsize_2041_20261128/STAGE0.json` (`windows[0..17]`,
  `unique_pairs=246`) and the quoted densities at `GATHER_2240.md` F2240-29. Divide pairs by cells and
  compare with both published duplicated-code densities. Formula quoted: "0.0034 and 0.28 pairs per
  symbol" (t=150 and t=30). Control: none required by the row — arithmetic on printed numbers. A pass
  (at the published density) makes the panel ordinary and gives every 246-dependent bound a stated
  status; a fail moves the panel's status and those bounds with it.
- **I2242-7.** Open `results/windowimply_2013_20261128/STAGE0.json` (`unique_aligned_pairs=246`,
  `extra_removals`, `layout.windows`) and `GATHER_2242.md` F2242-14. List the pairs dropped on
  injectivity contradictions and the expected false ties at the detector's precision; count the
  overlap. Formula quoted: "23 dropped pairs against 22.2 expected false ties", precision "90.97 %".
  Control: none required by the row; the precision is the comparator. A pass (the two coincide) prices
  L3 and L7 and the premise of every 246-dependent result; a fail says the drops went for another
  reason and those bounds lose their footing.
- **I2237-4.** Open the same `windowimply` keys. Take the union of the repeated ordered pairs the
  windows force into one role and compare with an unconstrained sheet. No formula printed. Control:
  none required by the row; the sheet is the comparator. A pass (union equals the sheet) makes the
  pair set a certificate and settles C3; a fail leaves C3 open.
- **I2281-1.** Open `SYNTHESIS_opening.md` rows M1 and M6, `EYE_FACTS.md` fact 3, and columns 1-24 of
  the nine rows. Measure the shared opening, look for it again inside the bodies, check its labels'
  frequency against body labels. No formula printed; control: none required. A pass (short, not
  recurring, atypical frequency) supports the devise reading and settles C2/C13; a fail says it reads
  like body text.
- **I2251-2.** Open `GATHER_2251.md` F2251-20 and the nine rows. Compare the printed binned Jaccard
  0.478 with the distribution from 1,000 random 5/4 re-splits. Formula quoted: "1,000 random 5/4
  splits"; observed "high-8/mid-8 0.478". Control: matched null (1,000 re-splits). A pass (the
  re-split reproduces it) means the value is not distinctive and L9 settles against structure; a fail
  gains L9 a structural reading.

### Sitting 3 (six tests, about 2.6 h)

- **I2294-2.** Open `data/raw/ngraham_trigrams.csv` rows East 1-East 5 and West 1-West 4, **csv
  columns 3-4 (canonical positions 2-3)**: the two cells read `5, 49` on six openings and `5, 48` on
  three; the row is `GATHER_2294.md` F2294-8. Operation: read the two cells on all nine bodies and see
  whether the pair is fixed on six and different on three. Formula quoted: "the fixed pair at 2-3
  across six panels against three carrying a different pair". Control: known-copy positive — the
  5,49 read stands as 2311's positive control. A pass settles C6 and prices C11 (a header field at
  2-3); a fail leaves both open. **Control (b) passes**: the test is in sitting 3 with its two cells
  and its file.
- **I2278-5.** Open the nine rows from column 25 onward and `SYNTHESIS_opening.md` M6. Count distinct
  successors of each body's first post-head cell and compare with within-body variability. No formula
  printed; control: none required (within-body variability is the comparator). A pass supports the
  relation-slot reading; a fail leaves it without its cheap test.
- **I2251-4.** Open `GATHER_2251.md` F2251-19 and group cells with `data/derived/messages.json`
  (row/col/x2). Read East 5 at the two published full-coverage cells and its neighbours. Formula
  quoted: "(7,1) East {2,3} vs West {1} and (7,17) East {0,1} vs West {2,3}". Control: none required —
  the prediction is written, so a miss is informative. A pass prices the East/West pairing L5; a fail
  breaks the East 5 prediction.
- **I2278-1.** Open `SYNTHESIS_opening.md` M6 and the nine rows. Read each body's first divergence and
  count distinct lengths. Formula quoted: "forks at 2, 5, 9, 20, 24, arities 2,3,2,3,3". Control: none
  required. A pass fixes the split geometry in M6/L4; a fail means fewer edges than recipients.
- **I2288-7.** Open `GATHER_2288.md` F2288-25. **Not runnable here**: the cell after raw 129 in East 3
  has no committed bytes. Formula quoted: "candidate values 20/45/80". Control: none required by the
  row; an independent read is itself the second reader. A pass would match exactly one candidate and
  settle East 3's band order (L13); a fail (a fourth value) would leave L13 open.
- **I2277-10.** Open the nine rows, column 25. Count distinct values. Formula quoted: "fewer than
  nine distinct values in the post-run slot". Control: none required; a serial is the comparator. A
  pass supports the discriminator-slot reading; a fail makes the slot a serial.

### Sitting 4 (one test, 15 min)

- **I2258-1.** Open `data/derived/trigrams.csv` value column; the rule and the ten predicted absences
  are quoted at `GATHER_2258.md` background (b); `data/derived/messages.json` carries the per-glyph
  orientation integer and the 5-entry `orientation_labels` list. Check the support for any trigram
  whose first two components are both left or both down, at component pairs 1-2, 1-3 and 2-3. Formula
  quoted: "components 1-2, 1-3, 2-3" and "positions 1 and 2 of a trigram never hit both left or both
  down". Control: none required beyond the quoted ten absences. A pass (a forbidden trigram exists)
  settles C6 and the 2023 shape claim negatively; a fail (the ten absences hold) supports C6's shape
  side.

### Sitting 5 (two tests, about 1.4 h, image-blocked)

- **I2274-20.** No committed file: the panels are photographs. Look for a physical seam after the head
  and compare with body spacing. No formula. Control: none required (observation). **Blocked by the
  image rule**; a pass would read the split as a maker edge (M7), a fail would leave M7 without its
  only image test.
- **I2290-10.** Base form held: the nine `Pos` rows. Read one position's value across the bodies and
  check whether one subset departs. The strong form needs images. No formula; control: none required.
  A pass says the head convention is not uniform; a fail closes it on the uniform side.

### Sitting 6 (one test, 2-3 h)

- **F2229-17.** Open `data/reference_texts/kalevala_english_pg5186.txt`,
  `kalevala_finnish_pg7000.txt`, `scripts/lag83_and_progressive_form_20261027.py` (`plant_clean`, the
  frozen 64 generic + 64 cycle83 cohorts) and `GATHER_2229.md` F2229-17. Recompute the lag-2/3
  shortfall on the corpora, run the plants, place the shortfall inside or outside the bands. Formula
  quoted: "12-26% English / 13-18% Finnish". Control: **planted case** (simulated deck-cipher plants).
  A pass (outside both bands) means the shortfall survives the retraction and C10 settles for it; a
  fail means the retraction holds and C10 settles against it.

## Stage 3 — per-sitting checklists and the materials index

`sitting_checklists.tsv` gives, for each sitting, its ordered tests, printed cost, docket numbers, the
stop rule (from `passes.tsv`, quoted), what counts as not run, and whether it can start today.

| sitting | cost | stop rule in one line | can start |
|---|---|---|---|
| 1 | about 4.5 h | one pass; stop if the counts are one stream's and the two line re-casts do not flip the sign | yes |
| 2 | about 2.8 h | stop when the pair unit and the panel density are both priced; no glyph is read | yes, on two recorded quotes |
| 3 | about 2.6 h | stop when each cell question with held bytes has a yes/no | partly: I2288-7 blocked |
| 4 | 15 min | one membership pass | yes, on the recorded quote |
| 5 | about 1.4 h | blocked by the no-image rule; only I2290-10's base form can run | no |
| 6 | 2-3 h | stop when the shortfall is inside or outside the retraction's bands | yes |

**Not run** is defined once, in the sheet: a test not started when a sitting ends has no outcome and is
not a negative result for its row; a capped plant run is not a band placement.

`materials.tsv` lists every distinct file and row the pack uses once each — 19 committed files, the one
uncommitted image set, and the eight quoted row ids — with what to open and which tests use it, so a
sitter never greps. The
three record tables that are *not* materialised as files (the histogram, the 246-pair list, the 1,027
stream) are named as pass steps in that column, not as missing inputs.

**Control (c) passes**: `I2288-7` is marked blocked (sitting 3) and sitting 5 is marked image-blocked
in `sitting_checklists.tsv` and in `gaps.tsv`.

## Stage 4 — gaps and reconstruction

`gaps.tsv` holds seven quote-only inputs and three eye/image inputs.

**The seven quote-only inputs**, each runnable on the quote if labelled as a quote:

| id | sitting | the quoted figure | quoting row | runs on it |
|---|---|---|---|---|
| I2240-12 | 2 | "0.0034 and 0.28 pairs per symbol" (t=150, t=30) | GATHER_2240 F2240-29 | yes, complete |
| I2251-2 | 2 | the whole ladder: 0.069, bins 0.533/0.456/0.511, 0.478, 0.544/0.567, 0.555, 4/15 | GATHER_2251 F2251-20 | yes, complete |
| I2251-4 | 3 | "(7,1) East {2,3} vs West {1} and (7,17) East {0,1} vs West {2,3}" | GATHER_2251 F2251-19 | yes, with a grouping pass |
| I2258-1 | 4 | "positions 1 and 2 of a trigram never hit both left or both down", plus four absent vectors | GATHER_2258 background (b) | yes, rule complete; list partial |
| I2288-9 | none | 81 and 67 characters, 14-character run 28 apart | GATHER_2288 F2288-34 | no — shape only, text absent |
| I2248-1 | none | the 103-character ASCII+32 string verbatim | GATHER_2248 F2248-3 | yes, complete |
| I2247-8 | none | Finnish 7,448,536 of 88,871,176 bigrams = 8.381 % | GATHER_2247 F2247-26 | partly — Finnish only |

**The three eye/image inputs**: `I2288-7` (one East 3 cell; cheapest read is a photograph, a second
transcript or the native bitmap; the row already marks it blocked), `I2274-20` and `I2270-4` (panel
photographs under the no-image rule; the owner may read them). Only `I2288-7` and `I2274-20` sit in a
sitting; `I2270-4` is docket row 21 with no sitting.

**Reconstruction recipes (unevaluated; neither file was built, no count taken).**

1. **The 246-pair aligned list.** The record holds no pair-level file. Quoted from `READINESS_2311`:
   "*The 246-pair table is not a table file.* … the record holds its 18-window coordinate list, the
   count 246 and the 30 removed occurrences in `STAGE0.json`, not a pair-level tsv. A sitting must
   reconstruct the pairs (windows minus removals) before counting — a two-file step, not a missing
   input." In words: take the 18 window coordinate entries from
   `results/windowimply_2013_20261128/STAGE0.json`, subtract the 30 recorded removed occurrences, and
   the remainder is the aligned pair list to count over. **Cost**: no separate figure is printed; the
   reconstruction is a pass step inside the cost of the rows that need it (0.5 h for `I2242-7`, 30 min
   for `I2237-4`).
2. **The 1,027-glyph stream.** Quoted from `READINESS_2311`: "The committed transcription carries each
   body with one extra leading symbol (99, 103, 118, 102, 137, 124, 119, 120, 114), and the record's
   1,027-character framing drops one per body (`GATHER_2258.md` F2258-9 records the one-per-panel
   difference)." In words: read the nine `Pos` rows' value columns and drop the first symbol of each
   body to obtain the canonical stream the counts are defined on. **Cost**: no separate figure; a pass
   step inside sitting 1's about 4.5 h.

Both are stated on the record and deliberately left unbuilt: building either would be materialising an
input, which this step does not do.

## Stage 5 — one wording fix

`sittings_ready.tsv`'s column `one_input_short` counts quote-only rows, so sittings 2, 3 and 4 show a
"short" cell although 2311's own `quote_sufficiency.tsv` says those quotes carry the figure. The
header now reads **`one_input_short_quoted`** — one clarifying word, so a sitter does not read "short"
as "blocked". No count, no status and no sitting cell changed; the six data rows are byte-identical.
**Commit read**: `590cb5d84` is the commit 2311's statuses were taken at; the sheet was re-read at the
pack commit `00eb5d9f9` before the edit, and the edit itself is `eba7e82b4`. The lane's `pull --rebase`
recreated the three step-2314 commits when another lane pushed, so the pre-rebase ids first written
into these receipts (`029a0f06b` for the sheet read and `9f235acc4` for the stage-5 checkpoint) are
superseded here by `00eb5d9f9` and `eba7e82b4`; the continuation receipt records the mapping and the
content is unchanged. One knock-on is recorded and not repaired: 2311's `verify_2311.py` reads the old
key, so if that historical verifier is ever re-run it needs the one-key rename; the 2311 receipt itself
is untouched.

## Stage 6 — audit

Mechanical checks, all run over this pack's own files (`build_2314.py`, output printed at build time):

- **Coverage.** 21 protocols, each id once; per-sitting counts 6/5/6/1/2/1; the 21 ids equal the sheet's
  set; each sitting's order equals `passes.tsv`.
- **Paths.** Every path token named in `open_this` exists at the commit read; `held_at_verbatim` equals
  `readiness.tsv` cell for cell.
- **Row ids.** Every `F…`/`S…`/`I…` id named in `row_id` or `open_this` greps verbatim in its own
  `GATHER_nnnn.md`.
- **No arithmetic.** No sum, product or probability was evaluated. The only arithmetic in the pack is
  the sitting tally the task requires (6+5+6+1+2+1 = 21). Nothing is computed at 83, at 1,027, at the
  window lengths or at the panel counts; every figure is a row's own, quoted.
- **No test run.** No docketed test was executed, no statistic or formula evaluated, no image read, no
  Eye input read or hashed, no network request.
- **Controls (a), (b), (c)** pass as recorded in stages 1-3.

**Safest first: sitting 4**, 15 minutes, `I2258-1` alone. It reads only committed cells plus one rule
its gather row quotes in full, and it would settle whether the 83-value support contains a forbidden
L-L or D-D trigram at components 1-2, 1-3 or 2-3 — 2304's C6 and the 2023 shape claim — without a
null, an image or a second reader. If a fully held sitting is preferred, sitting 1 (6/6, about 4.5 h)
is the one with no quote in it.

## Limits

The pack is a design, not a result: it says what a sitting would open, tick and record, and predicts
nothing about what the eyes will show. Costs are the rows' own and may understate a sitting, because
two reconstructions above are pass steps rather than priced inputs. Two of the 21 cannot run in this
clone (`I2288-7` and `I2274-20`), and `I2290-10`'s strong form cannot either; that is the image rule,
not a gap in the record. Nothing was fitted to the eyes. **0 sources, 0 information items, 0 ideas.**

Lane duty: `notes/pending/step2311_IDEAS_ROWS.md` (this lane's own file, declaring zero rows) was
deleted; no other pending file, `notes/IDEAS.md`, `notes/GATHER_SHORTLIST.md`, the ledger, the map or
another lane's note was touched.

## Five-line summary

1. **What was done:** wrote the sitting pack for the 21 in-sitting tests — a protocol per test naming
   the file and cell to open, the operation, any quoted formula, the control, the fields to record and
   what a yes and a no would settle, plus per-sitting checklists, a materials index and a gaps table.
2. **The result:** six sittings covering 21 tests (6+5+6+1+2+1), every input resolved to a committed
   file or a named quote, seven quote-only and three eye/image gaps recorded, and the two
   un-materialised inputs (the 246-pair list, the 1,027 stream) written as unevaluated recipes.
3. **The safest start:** sitting 4, `I2258-1` alone at its printed 15 minutes, which would settle
   whether a forbidden L-L or D-D trigram exists in the 83-value support; sitting 1 is the safest fully
   held one at about 4.5 hours.
4. **What was not done:** nothing was run, no formula evaluated, no count taken on the eyes, no image
   read and no network request made; the only sheet change is one clarifying word in a column header,
   with no count, status or sitting cell touched.
5. **What comes next:** the owner's choice of sitting is still the decision; the pack now makes any
   choice executable without a search, and the next agent-only step is to run sitting 4 under this
   protocol and record its two outcomes, not to add another synthesis.
