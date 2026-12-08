# Ledger 2318 — the fold tail closed, and a cost inventory of the live rows

Lane 1, 2026-12-08. Start **15:21:20 UTC**, hard limit 17:21:20 UTC. A repair step: it
transcribes printed costs and folds one empty pending file. Nothing was fitted, run, measured
or counted on the eyes. Counts for this step: **0 sources, 0 information items, 0 ideas**.

Receipts: `results/gather_2318_20261208/` — `fold_tail_gate.tsv`, `cost_inventory.tsv`,
`cost_repairs.tsv`, `unpriced.tsv`, `docket_costs.tsv`, `audit.tsv`, `COUNTS.txt`.

## Positive controls (all checked before the first edit)

- (a) `notes/pending/` held exactly one file, `step2313_IDEAS_ROWS.md`, sha256
  `e5cfde6c49f4671f4a044d3c17170832a98a7c14d268a99a5382d7e926bd5209`. **Pass.**
- (b) `grep -cF '## Iteration 2313 result' ~/eyeloop/journal.md` returns **3**, not 1. The
  three hits are one real heading (line 40053) and two prose mentions on lines 40095 and 40113
  that quote the string inside a sentence. The literal line-grep therefore overcounts; the
  method was corrected to an anchored match, `grep -cE '^## Iteration 2313 result$'` = **1**.
  The gate's own rule (G0) stops only on 0, so the fold is still lawful. **Pass after the fix.**
- (c) `I2297-1`'s cost cell reads exactly `unpriced (positions only)`. **Pass.**
- (d) `I2298-4`'s cost cell begins `2 h` (2315's repair). **Pass**, unchanged by this step.
- (e) 51 rows have an empty fifth pipe field — 2312's three-cell class. **Pass.**

## The parse rule (fixed before any edit)

`notes/IDEAS.md` data rows are the lines matching `^\| *I[0-9]`; there are **604**: 602 with
ids `I<year>-<n>` and two legacy `I1:` / `I2:` rows. The **cost cell is the fifth pipe field**
after a split on unescaped `|`. The split first replaces the escaped pipe `\|` (which occurs in
at least `I2252-2`'s prediction cell `H(K\|C)`) with a placeholder and restores it, so a stray
pipe cannot shift the columns. The fifth field is the cost cell in the four ledger table shapes
that carry one — `| ID | Hypothesis | Prediction | Rough cost | Status |`,
`| ID | Hypothesis | Prediction | Test and cost |`, and `| id | idea | source | prediction | cost |`
— and it is the class-2312 three-cell row's empty field where the table stops after the
prediction. Caveat, stated rather than hidden: the 35 rows of the six-column legacy tables
(`| Idea | Hypothesis | Expected observation | Test | Result | Numbers |`, ids `I2230-*`,
`I2233-*`, `I2239-*`) put a **Test** cell at the fifth field, not a cost; they are classified
by the same rule for the inventory and are never repriced, because their fifth field is a test
cell this step may not touch.

Classification (four classes, summing to 604):

- **time** — the cell contains a printed duration (min / h / sec / day / week, or "about a day",
  "half a day"): 486.
- **bookkeeping** — the cell begins `bookkeeping`: 20.
- **nonprice** — `unpriced (positions only)`, `unstated`, `no cost`, `see note`, or any other
  non-time work description: 47 by the end of the step (93 before stage 3).
- **empty** — the three-cell class with an empty fifth field: 51.

Sum: 486 + 20 + 47 + 51 = **604**.

## Stage 1 — the fold tail (gate for everything after)

`step2313_IDEAS_ROWS.md` declares zero rows: `grep -cE '^\| *I[0-9]'` = 0 and
`grep -cE '^\|'` = 0. Its step now has a `## Iteration 2313 result` heading (control b). The
G0–G10 gate (`fold_tail_gate.tsv`) passes every check, eight of them vacuously because there
are no rows to take, file, verdict, dedupe or place. Folded by deletion. **This discharges the
last pending-file duty owed to lane 1.** `notes/pending/` holds **0** files after the step, and
no new file arrived during it. No other lane's file was touched; `step2313_IDEAS_ROWS.md` was
not read for content.

## Stage 2 — cost inventory

`cost_inventory.tsv` is one row per ledger line: id, field count, class, cost cell. The classes
satisfy the gate: 486 / 20 / 47 / 51 = 604. Two parser defects were found and fixed before
trusting the split: the escaped pipe in `I2252-2` (which had pushed its cost into the
prediction) and BSD awk's lack of `{4}` interval expressions (which silently matched no rows).
No cell was changed in this stage.

## Stage 3 — price only what the source prints

For each non-price row whose cost cell could carry a cost (field count 6 or 7, i.e. not the
35 six-column rows), the row's own `notes/gather/GATHER_<year>.md` was located with
`grep -lF` and read for a printed figure:

- If a duration is printed, the cost cell becomes that figure (verbatim, plus a short comma
  qualifier when the printed cell has one) followed by ` (cost from its own gather row, step 2318)`.
- If no figure is printed, the cell is left byte-identical and the row is listed in
  `unpriced.tsv` as **unpriced by its source; no estimate made**.

**46 rows repriced**, each from a figure that greps verbatim in the cited note
(`cost_repairs.tsv` records id, old cell, new cell, source note and the source's printed cell):

| note | rows | figure range |
|---|---|---|
| `GATHER_2255.md` | 12 | 1 h to 2 h |
| `GATHER_2260.md` | 12 | 1 h to 2 h |
| `GATHER_2267.md` | 13 | 45 min to 2–3 h |
| `GATHER_2290.md` | 2 | 45 min, 1 h |
| `GATHER_2298.md` | 7 | 1 h to 2–3 h (printed bare, read as hours, the 2315 convention) |

`GATHER_2298.md` prints the figure as a bare number; 2315 already read `I2298-4`'s `2` as
`2 h`, and the same convention is applied to the seven rows priced there. `I2267-14` was left
alone: its note prints `high (needs a shape dataset)`, which is not a time figure.

The `notes/IDEAS.md` diff changes **exactly one field per edited line, and it is field 5**, on
exactly these 46 lines; the diff is 46 removed + 46 added lines with identical field counts.
No status, hypothesis, prediction or test cell, and no row, was added, deleted or reordered.

### Left unpriced (47 rows)

`unpriced.tsv` names all 47 with the reason:

- **35** are six-column legacy tables whose fifth field is a Test, not a cost (no cost cell
  exists to price; left byte-identical).
- **11** are cost-carrying rows whose own gather note prints no time figure — `I2297-1..5`
  (`GATHER_2297.md` has no cost column), `I2300-2,-3,-5` (`GATHER_2300.md` likewise),
  `I2252-10` (its note's table is Test/Result, no cost), `I2277-4,-10` (the note's "cost"
  cell is a test description, no duration).
- **1** is `I2267-14`, whose note prints `high (needs a shape dataset)` with no time figure.

## Stage 4 — the docket's own numbers

`results/gather_2307_20261208/docket.tsv` has 40 data rows. `docket_costs.tsv`:

- every `cost` cell is non-empty and every `cost_owner` cell is non-empty (0 empty, 0 empty).
- **10 non-numeric costs, named**: `I2237-9` (`about 1 h`), `I2258-1` (`~15 min`),
  `I2295-4` (`about 1 h`), `I2298-6` (`about 1 h`), `I2295-3` (`about 1 h`), `I2244-17`
  (`about 1 h`), `I2240-16` (`unpriced (estimate by 2305)`), `I2247-8` (`bookkeeping`),
  `I2274-18` (`unpriced (estimate by 2305)`), `I2244-5` (`about 1 h`).
- Against the ledger's cost cell for the same id: **3 identical, 25 differ, 12 have no ledger
  row.** The 25 differences are mostly wording and unit (`60 min` vs `1 h`, `~15 min` vs
  `15 min`); where the figure itself differs they are flagged in the receipt, notably
  `I2290-10` (docket `40 min` vs ledger `1 h`), `I2281-1` (docket `25 min` vs ledger
  `45 min`), `I2295-4` (docket `about 1 h` vs ledger `30 min`), and `I2247-8` (docket
  `bookkeeping` vs ledger `30 min`). The 12 with no ledger row are `I2237-9`, `I2237-11`,
  `I2237-10`, `I2237-4`, `I2237-15`, `I2237-18`, `I2240-12`, `I2240-16`, `I2242-7`,
  `I2244-17`, `F2229-17`, `F2288-26`; each exists only in its gather note, so a docketed id
  can be live without a ledger row. Neither the docket note nor its receipts were edited.

## Stage 5 — the shortlist

The ranked twenty of `notes/GATHER_SHORTLIST.md` (step 2310 refresh, ids and order) are
restated unchanged. Exactly one printed row gained a price in stage 3: **`I2298-8`**, ranked
16, whose row read `unpriced; about 1 h by this step's estimate` and now reads its own note's
printed `1 h` (`(cost from its own gather row, step 2318)`). No other shortlist row was priced
here; no row was re-ranked or promoted, and the tail is unchanged.

## Stage 6 — audit and close (`audit.tsv`)

- Ledger rows: 604 before, 604 after. Classes: 486 / 20 / 47 / 51 = 604.
- 46 changed cells, each the fifth field, each figure grepping verbatim in its cited note
  (46/46), each edited id exactly one row start (46/46).
- Distinct ids: 604 rows over 599 distinct ids; `I2247-1,-3,-4,-5,-6` each appear twice. This
  is present at `HEAD` and predates the step; it was not created or altered here.
- No eye input, no fit, no statistic, no test, no network request, no image read.

## Limits

- This is a record repair. A time in a cost cell is a claim the owning gather note prints, not
  a measurement; nothing here was run.
- The 47 unpriced rows stay unpriced; no figure was estimated, converted or invented, and
  "bookkeeping" was never turned into a time.
- The docket's 12 ledger-less ids are reported, not repaired: adding a ledger row is outside
  this step.
