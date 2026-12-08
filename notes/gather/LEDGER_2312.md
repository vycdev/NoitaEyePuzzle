# LEDGER_2312 — the rows no status cell reaches

Five-line summary. This step went after the three classes of idea row that 2310's status audit could not see: the 84
ledger rows that sit in old tables with no status column, the 37 six-column Result cells, 14 of which read
"gathering; unrun", and the 10 places where a heading names one step while the rows beneath it belong to another. It
inventoried all 601 rows, classified the 121 blind-spot rows against their own journal result entry with a clause that
`grep -F` finds verbatim, and repaired 46 cells: 16 struck verdicts written where the section strikes and 30 live
verdicts written where a Result cell had been read as an outcome but the section says the idea stands unrun. Eighteen
rows stayed ambiguous and were listed, never touched; the ten mis-headed places were mapped, none renamed; the twenty
on the shortlist were re-certified with the widened check and all twenty still pass. A continuation re-grep of the
repaired cells found eleven `I2232` quotes with a period added after the journal's own text and 38 receipt clauses
that were group-level, shorter or aimed at a sibling id rather than the clause deciding that row; those quote
strings and clauses were corrected and no verdict changed. Nothing was read, fetched, run or
evaluated on the eyes, so the counts are 0 sources, 0 information items and 0 ideas, and `notes/pending/` was not
opened.

## Stage 1 — the blind-spot inventory (gate)

`scripts/ledger_2312_inventory.awk` (grep/awk only) over `notes/IDEAS.md` writes
`results/gather_2312_20261208/blind_spot_inventory.tsv`: one row per idea row with its id, line, cell count, class, the
status or Result cell verbatim, the nearest `#` and `##` headings, the step each heading names, and the whole row
verbatim. The three counts reproduce:

| class | rows |
| --- | --- |
| five-or-more-cell rows with a status or Result cell | 517 |
| rows in tables with no status column (51 three-cell, 33 four-cell) | 84 |
| six-column Result cells (14 of them "gathering; unrun", `I2239-1`…`-14`) | 37 |
| total idea rows | 601 |

A naive pipe split gives 516/85 rather than 517/84. The one row that causes it is `I2306-SYN`, whose line has no
trailing pipe (its last cell ends "No new measurement, nothing readable."), so a counter that splits on `|` sees four
cells. `I2252-2` is the second trap in the other direction: its math cell contains an escaped pipe (`\|`), so a naive
split gives it seven fields; it is a five-cell row. Parsing by the table's header kind, as both ledger scripts do,
reproduces 517/84 and 601.

The 84 no-status rows are not one table. Fifty-one are three-cell rows in the old idea tables of steps 2210, 2212,
2214, 2216, 2217, 2218, 2219 and 2213 plus the I2247 correction table and the two rows of the unnumbered "Integrated
side marathon" table; thirty-three are four-cell rows in the I2232 table and the two fold tables of 2257 and 2258.
Their cell shapes are recorded in column 3 of the inventory so a later repair does not have to re-derive them.

At least one heading is mis-named, and the inventory names ten (Stage 3). The sharpest is `# Step 2247 — Carlitz rank 2
and the one-variable primaries (gathering)`: its table opens directly under that heading with 20 rows of `I2243-*` and
`I2244-*` and no `##` heading of their own, so a fold that trusts the nearest `#` files all twenty under 2247.

## Stage 2 — classify each reached row (gate)

`scripts/ledger_2312_classify.awk` joins the inventory to a decision map built from the journal result entries and
writes `result_cells.tsv` (id, class, journal heading, clause verbatim, cell count, cell). Every clause and every
heading was re-checked with `grep -F`; `audit.tsv` records the counts, and each heading is found exactly once in
`~/eyeloop/journal.md`. The 121 rows split: 82 live, 16 struck, 5 answered (the I2247 correction rows, whose Change
cell already states the review), 0 merged, 18 ambiguous.

**Repairs: 46 cells, one cell per row, nothing else touched.** `repairs_2312.tsv` prints the before and after cell for
each. Two shapes of repair:

- **Sixteen struck.** Eleven `I2232-*` four-cell rows get the verdict appended to the cost cell, cost text kept
  (`~1 h, archive only. — **Struck** (`## Iteration 2232 result`): a branch-name census whose own prediction.`);
  `I2214-1` and `-3`, `I2216-1` and `I2217-4` (three-cell rows) get it in the status cell, their original words kept;
  `I2230-2` gets it in the Result cell. The clauses are the reviewers' own: "whose nine-length residue test repeats the
  tested length-congruence family", "an adjudication checklist that the note itself says supplies no cipher evidence",
  "is struck as already covered", and so on.
- **Thirty live.** Fourteen `I2239-*`, eleven `I2233-*` and five `I2230-*` Result cells read as an outcome
  ("NOTHING (…)", "UNTESTED (gathering)") and 2310's rule booked every non-`unrun` cell as `answered`, but the
  deciding entries say the opposite: "Ideas: 14 claimed, 14 stand.", "Eleven stand, each with a prediction and a cost",
  "Five ideas stand (I2230-1, -3, -4, -5, -6)". Each cell now begins `unrun` and carries the heading and clause, so the
  mechanical `answered` reading can never recur; the original parenthetical is kept verbatim after it.

No hypothesis, prediction or cost text was altered; no row was deleted; no strike became a keep.

**Continuation re-check (quote hygiene).** The first pass audited the clause column of `result_cells.tsv`, but two
habits there did not survive a cell-by-cell re-grep. Eleven struck `I2232-*` cells carried a decorated quote whose
final period had been added after the journal's text — `a branch-name census whose own prediction.` for the journal's
`a branch-name census whose own prediction is "none"` — so the cell quote itself did not grep. And the per-id clause
column named the entry's group sentence rather than the clause that decides that id: `Struck 11: I2232-1` stood on
`I2232-3`, and `I2233-10 is struck` stood on `I2233-1`. The continuation re-grepped every repaired cell against
`~/eyeloop/journal.md`, replaced the eleven invented periods with the journal's own wording, and rewrote the clause
column of `result_cells.tsv` and `repairs_2312.tsv` so each row names the clause that decides it (for example
`near-duplicate of the provenance census` on `I2232-3`, `Eleven stand, each with a prediction and a cost` on the
eleven standing `I2233-*` rows, and `5 stand (I2232-2, -6, -10, -11, -15)` on the five live ones). All 46 repaired
cells now contain their quoted clause, every clause greps at least once, and every heading greps exactly once. No
verdict, count or ledger cell other than the eleven quote strings changed.

**The eighteen ambiguous rows, named and untouched.** `I2210-1`…`-7`: the entry accepts "9 sources, 34 facts and 6
ideas" while the ledger prints seven, and names none of them. `I2213-4`: "I2213-4 have no row in the note". `I2214-8`,
`I2214-9`: the entry keeps "2, 4, 5, 6 and 7" and strikes 1 and 3, so 8 and 9 are unmentioned. `I2233-13`…`-18`: six
ledger rows beyond the note's eleven standing ideas, with no clause to place them. `I1:` and `I2:`: rows of an
unnumbered "Integrated side marathon 4" table, with no journal result entry to decide them. Each is listed here and in
`result_cells.tsv`; none was edited.

## Stage 3 — the mis-heading map and the fold gate (gate)

`misheaded.tsv` maps ten places where the heading's step differs from the rows' step: eight at `#` level (2274, 2268,
2265, 2262, 2256, 2250, "Folds from steps 2248, 2249, 2251 and 2252", 2247) and two at `##` level (the 2302 fold of the
2297 and 2298 rows, and the 2299 fold of the 2294 and 2295 rows). Nine of the ten are ordinary fold wrappers whose own
paragraph, or whose `##` subsection, names the rows' step; the tenth is the 2247 case above, where nothing between the
heading and the table names 2243 or 2244 except the prose. The 2248 wrapper also omits one step it contains: its
heading lists "2248, 2249, 2251 and 2252" while a `## From step 2253` subsection holds eight `I2253-*` rows.

**Zero headings repaired, and the ground for each.** The rule permits a repair only where a heading demonstrably
belongs to another step and the same paragraph states the right one. Every one of the ten is the heading of a step that
did a fold; renaming it to the folded step's number would erase which step folded the row and would contradict the
section's own opening sentence ("Folded by lane 1 at step 2302 …"). They are listed, and the fold gate tells a later
fold to file by id.

`fold_gate.tsv` is that gate: eleven checks (G0–G10) over the next fold, per id — refuse a pending file whose step has
no journal result entry, take the owning step from the id not the heading, record the pending file and the source note,
record the `##` heading the row will sit under, copy the verdict with a `grep -F`-verifiable clause, run a duplicate
count against the ledger's existing row for that id, record the destination table's column count (a four-cell table
cannot carry a status cell), never file by the nearest `#`, and re-run the gate over the result before the commit.
**Nothing was folded:** `notes/pending/step2309_IDEAS_ROWS.md` and `notes/pending/step2311_IDEAS_ROWS.md` were not
opened, read, edited or quoted, because neither step has a journal result entry and the prefix's blanket fold
instruction does not apply to them.

## Stage 4 — re-certify the twenty (gate)

`shortlist_recert_2312.tsv` records all twenty current rows from `notes/GATHER_SHORTLIST.md` with the three checks:
the status cell begins `unrun`, the row's own section verdict is live (2310's section reading), and the row is **not**
in the new classes — not a no-status row and not a Result cell. All twenty pass, and none of them is even in the
blind-spot inventory, which is the expected result stated as a measurement rather than assumed: the twenty were drawn
from five-cell tables whose cells 2310 already read. Twenty before, twenty after; nothing removed, nothing entered.

## Stage 5 — lane 1's 2310 note, checks, note

Two sentences of `notes/gather/LEDGER_2310.md` were corrected, nothing else. Its Stage 4 line cited the journal as
"lines 39767–39781", a line number that rots; it now names `## Iteration 2306 result`. Its Limits paragraph still
named `notes/pending/step2307_IDEAS_ROWS.md`, which no longer exists; it now names the two files the folder actually
holds, `step2309_IDEAS_ROWS.md` and `step2311_IDEAS_ROWS.md`.

Checks: `python scripts/check_artifact_budget.py` on the staged changes, `python scripts/build_research_map.py` and
`node tests/test_research_map.cjs`. Receipts in `results/gather_2312_20261208/`: `blind_spot_inventory.tsv`,
`result_cells.tsv`, `repairs_2312.tsv`, `misheaded.tsv`, `fold_gate.tsv`, `shortlist_recert_2312.tsv`, `audit.tsv`,
`COUNTS.txt`.

## Limits

Nothing was read, fetched, run or evaluated. No Eye input was opened, hashed, searched or measured; no test, score,
fit, formula, statistic or arithmetic at 83, 1,027, the window lengths or the panel counts; no image read, no network
fetch, no game, login or download. Only `grep`, `sort`, `comm`, `wc` and `awk` were used for every count, join and
check over files already in the clone and the local journal; the cell and receipt edits were literal text
substitutions made with the editor, not a program. Counts for this step are 0 sources, 0 information items and 0 ideas: a ledger repair
proposes no idea. `notes/pending/` was not touched and neither of its two files was opened. The eighteen ambiguous
rows are named above and in `result_cells.tsv`, not silently changed; the ten mis-headed places are listed in
`misheaded.tsv`, none renamed.
