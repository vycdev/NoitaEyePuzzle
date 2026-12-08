# Docket 2320 — every docketed test findable, and one price per test

Lane 1, 2026-12-08. Start **16:17:01 UTC**, hard limit 18:17:01 UTC. A record repair: no Eye-derived
file was opened for computation, no statistic was computed, no test was run, no formula was evaluated,
no image and no network. **Counts for this step: 0 sources, 0 information items, 0 ideas** (one
existing gather row was folded into the ledger; no new idea was proposed).

Receipts: `results/gather_2320_20261208/` — `recon.tsv` (40 rows), `orphans.tsv` (12), `cost_alignments.tsv`
(28), `cost_corrections.tsv` (4), `new_rows.tsv` (1), `docket_align.tsv` (40), `audit.tsv`, `COUNTS.txt`.

Built on `notes/gather/LEDGER_2318.md` stage 4, `results/gather_2318_20261208/docket_costs.tsv`,
`results/gather_2307_20261208/docket.tsv` (read-only), `notes/IDEAS.md`, `notes/GATHER_SHORTLIST.md` and
each id's own gather row. The docket, its receipts and every lane-2 or lane-3 note were left untouched.

## Positive controls, all checked before the first edit

- (a) `results/gather_2307_20261208/docket.tsv` has **40** data rows (41 lines with the header). **Pass.**
- (b) `docket_costs.tsv` resolves **3 / 25 / 12** (identical / differ / no ledger row). **Pass.**
- (c) `grep -cE '^\| *I[0-9]' notes/IDEAS.md` = **604**. **Pass.**
- (d) `notes/pending/` does not exist (`ls` fails). **Pass**, so no fold was owed and none was opened.
- (e) `I2298-8`'s cost cell begins `1 h` and `I2298-4`'s begins `2 h` (fifth pipe field). **Pass.**

## Stage 0 — a premise correction, found before the first edit

The brief says the twelve orphans are "absent from the ledger entirely". Eight of them are not absent
from the *file*: they sit in pasted "rows for the ledger" blocks — `| 2026-12-02 / Tier1 / I2237-4 | idea |
predicts | cost |` — the shape lane-2 gather steps write into `notes/IDEAS.md` for later folding. There
are **758** rows of that shape in the file, and the id-anchored count (control c) cannot see any of them,
which is why 2318 classified these ids as having no ledger row. This is the mirror image of the defect
2318 fixed: there a status lived only in the journal; here the row lives only in a pasted block. Both are
invisible to the fold gate, and both leave a sitter looking at a ledger that does not list the test.

For the twelve orphans this changes the decision, not the goal: seven live ids and one struck id are
already findable by `grep -F` and already carry their owning note's cost verbatim, so folding a canonical
row for them would create two rows for one test and would fail the 2312 gate's "no row already present"
check. They get a pointer, not a duplicate. The one live id with no row anywhere is folded. The audit
line "0 hits before, 1 after" therefore holds for the one folded id and, as reported in `audit.tsv`,
fails by construction for the seven pointers — that is the correction, not a shortcut.

## Stage 1 — the map (`recon.tsv`)

Rebuilt all 40 id → docket cell / ledger cell pairs from the two receipts and re-read each gather row.
Classifying the **25** differences by whether the *figure* or only the unit and wording differs:

- **18 unit-or-wording-only**: `I2294-2`, `I2278-5`, `I2258-1`, `I2251-4`, `I2278-1`, `I2288-7`,
  `I2274-20`, `I2298-6`, `I2281-1`*, `I2290-10`*, `I2251-2`, `I2270-4`, `I2295-3`, `I2256-6`,
  `I2281-5`, `I2301-9`, `I2281-11`, `I2247-8`* (stars: docket-vs-ledger agreement that Stage 3 finds
  wrong against the *note*; see below).
- **7 figure-differing**: `I2295-4` (1 h vs 30 min), `I2277-10` (30 min vs no figure), `I2281-1`
  (25 vs 45 min), `I2290-10` (40 min vs 1 h), `I2247-8` (bookkeeping vs 30 min), `I2274-19`
  (30 vs 45 min), `I2274-18` (unpriced vs 45 min).
- **12 no-ledger-row**: `I2237-4`, `I2237-9`, `I2237-10`, `I2237-11`, `I2237-15`, `I2237-18`, `I2240-12`,
  `I2240-16`, `I2242-7`, `I2244-17`, `F2229-17`, `F2288-26`.

18 + 7 = **25** and the orphan list is **12**, as the controls require. The four figure disagreements the
brief names are `I2290-10`, `I2281-1`, `I2295-4` and `I2247-8`; the other three are the ids whose docket
cell is non-numeric (`I2277-10` "30 min" vs a test description, `I2274-18` "unpriced", `I2274-19` a cell
that itself flags the conflict). All forty were checked; `I2248-1` is covered in Stage 3 because the check
of the three "identical" ids found it disagrees with its own note.

## Stage 2 — the twelve orphans, one id at a time (`orphans.tsv`)

For each id: `grep -F` in `~/eyeloop/journal.md` and in `notes/IDEAS.md` (and for suffixed spellings),
then only its own gather row(s) were read. Decisions:

**Struck (2).**

- `I2237-10` — `## Iteration 2237 result`: "Struck: I2237-1 …, -3 …, -5 …, -7 …, -8 …, **-10 (a pooling
  audit of our own record, not a test of the eyes)**, and -19 …". No row added. Its pasted row at
  `notes/IDEAS.md:2401` still reads live, so this is the concrete instance of the defect the brief names:
  the strike exists only in the journal, and the pasted block a sitter would find shows the test as open.
- `I2244-17` — `## Iteration 2244 result`: "Struck I2244-13 (…), I2244-14 (…) and **I2244-17 (an audit of
  how the record states fact 11, predicting a wording correction rather than anything about the glyphs)**".
  No row added; the id appears nowhere in `notes/IDEAS.md` (`grep -F` = 0), so no stale row misleads.

**Not a ledger idea (2).**

- `F2229-17` — a fact row (`GATHER_2229.md:289`): a dated retraction of the d2/d3 and d4 fingerprints.
  The docket's row 19 asks the check it implies ("does the lag-2/3 shortfall survive a simulated
  deck-cipher null?") at `2-3 h`, but the note prints no time figure for the row and `2-3 h` greps
  nowhere in `GATHER_2229.md`. It stays out of `notes/IDEAS.md` because the ledger holds ideas, not
  published facts; `docket_align.tsv` carries the pointer and the missing source.
- `F2288-26` — a fact row (a raw-table numbering convention), docket row 27 at `15 min` "row states
  15 min; pass-6 rank 13". `15 min` greps nowhere in `GATHER_2288.md`; the fact table has no cost column.
  Same disposition.

**Already findable in a pasted block (7).** `I2237-4` (`IDEAS.md:2395`), `I2237-9` (`:2400`),
`I2237-11` (`:2402`), `I2237-15` (`:2407`), `I2237-18` (`:2411`), `I2240-12` (`:2013`),
`I2240-16` (`:2041`). Each pasted cost cell already matches its gather row verbatim (checked one by one;
`I2237-18`'s paste adds a "Rough cost:" label but keeps the note's `20–30 min`). No row added; the gate
fields are in `orphans.tsv`.

**New, live idea (1).** `I2242-7` — live (the 2242 result strikes only `-5` and `-3`; the brief's own
review says "the 26 stand"), zero exact-id hits in `notes/IDEAS.md` before the fold. A key-noun dedupe
grep does hit: `IDEAS.md:2173` restates the test as numbered item 5 of the step-2242 review list, and
`IDEAS.md:2165` carries the same cross-check as the "Test or check" cell of record row `2242-F`. Neither
is an id-anchored row: neither has a prediction or a status, and `grep -F 'I2242-7'` found neither. One
five-cell row was folded, transcribed verbatim from `GATHER_2242.md:295` (hypothesis, prediction and cost
compare equal to the note's cells, 3/3), with status `unrun; folded from GATHER_2242.md at step 2320`.

## Stage 3 — the 25 prices, against the owning note (`cost_alignments.tsv`)

The authoritative figure is the one the owning gather note prints, grepped verbatim. Of the 25:

- **4 corrected**, each cell replaced by the printed figure plus `(cost from its own gather row, step 2320)`.
  Three are inside the declared 25 and one is not:
  | id | ledger before | note prints | ledger after |
  |---|---|---|---|
  | `I2251-4` | `30 min *(est.)*` | `~20 min` (GATHER_2251.md:860) | `~20 min (cost from its own gather row, step 2320)` |
  | `I2295-4` | `30 min: gap histogram against a shuffled pool` | `1 (read off existing gap tables; no key, no search)` (GATHER_2295.md:1005), read as 1 h by the 2315/2318 bare-number convention | `1 h, read off existing gap tables; no key, no search (cost from its own gather row, step 2320)` |
  | `I2251-2` | `1 h *(est.)*` | `~30 min` (GATHER_2251.md:858) | `~30 min (cost from its own gather row, step 2320)` |
  | `I2248-1` *(outside the 25)* | `45 min` | `~20–30 min, no key fitting, published text only` (GATHER_2248.md:299) | `~20–30 min, no key fitting, published text only (cost from its own gather row, step 2320)` |
- **20 left byte-identical**, each because the ledger figure already equals the note's (18 of them were
  the docket's "wording or unit only" class; `I2248-1`'s replacement is the 28th of the 28 canonical rows
  checked and is disclosed as outside the declared 25 rather than hidden).
- **2 unresolved**: `I2294-2` (`GATHER_2294.md:519` prints no time figure at all — its cells are idea,
  source) and `I2277-10` (`GATHER_2277.md:220` prints a test description, no duration). Their ledger cells
  are byte-identical and the conflict is recorded, not patched with an estimate.

**Where the four named figure disagreements actually sit.** `I2290-10`, `I2281-1` and `I2247-8` are
*docket* errors: the ledger already prints `1 h`, `45 min` and `30 min, no naming` and its owning note
prints the same, while the docket carries `40 min` (an estimate by 2305), `25 min` with a false "row
states 25 min" citation, and `bookkeeping`. Only `I2295-4` of the four was a ledger error. The step
therefore corrects three ledger cells the docket did not flag (`I2251-4`, `I2251-2`, `I2248-1`) and sends
eleven docket-cell corrections back to the lane that owns the docket.

## Stage 4 — alignment for lane 2 (`docket_align.tsv`)

One row per docketed id: id, docket cell, ledger cell after this step, authoritative figure, source note
and row, and one action. 40 rows: **11 "update docket cell"**, **23 "keep, resolved by pointer"**,
**2 "unresolved, no printed figure"**, **2 "strike the docket cell"**, **2 "not a ledger idea"**. The
docket itself was not edited.

## Stage 5 — the shortlist

Of the shortlisted twenty, exactly one row's ledger cost changed: `I2295-4`, ranked 9, whose line read
`30 min, shuffled pool` and now reads `1 h, shuffled pool (cost from its own gather row, step 2320)`.
Same order, no addition, no promotion; the superseded refresh blocks further down the file are historical
and were left alone.

## Stage 6 — audit (`audit.tsv`)

- Ledger rows: **604 before, 605 after** (`grep -cE '^\| *I[0-9]'`).
- `git diff --numstat notes/IDEAS.md` = **22 added / 4 removed**, not 4/4: the four replaced lines
  contribute 4 removed and 4 added, and **18 lines are new** — 2 for the daily summary (paragraph and
  blank line) and 16 for the folded-row block. This is the class of miscount 2318 reported (48/46 against
  a claimed 46/46) and it is stated in numbers here rather than as "one field per line".
- Every changed existing line differs in **exactly one field and it is field 5** (`fielddiff.py` reports
  `changed fields=[4]`, 0-based, for `I2295-4`, `I2248-1`, `I2251-2`, `I2251-4`) with field counts equal
  before and after (6 and 7 cells, unchanged). No status, hypothesis, prediction, test or result cell
  changed; no row was deleted or reordered.
- The one new row's three source cells grep verbatim in `GATHER_2242.md:295` (**3/3**).
- The new id had **0** exact hits in `notes/IDEAS.md` at HEAD and **1** after.
- Every corrected figure cites its source row (4/4 in `cost_corrections.tsv`); every one of the 28
  canonical rows checked carries a source row in `cost_alignments.tsv`.
- No arithmetic at 83, 1,027, the window lengths or the panel counts; no test; no network; no image.

## Limits

- A time in a cost cell is a claim the owning gather note prints, not a measurement, and nothing here was
  run. Where a note prints a bare number (`1` in three rows) the 2315/2318 convention reads it as hours;
  that convention is disclosed per row, not applied silently.
- The seven pasted rows are pointers, not canonical ledger rows: they are findable by `grep -F <id>` and
  carry the right price, but the 605-row count still cannot see them, and one of the eight pasted
  docketed rows (`I2237-10`) shows a struck test as live. Canonicalising them means moving a row, not
  adding a duplicate, which the 2312 gate forbids this step from doing.
- Two docketed costs stay unresolved because no owning note prints a figure; the docket's `10 min` and
  `30 min` there are estimates by 2305, not quotes.
