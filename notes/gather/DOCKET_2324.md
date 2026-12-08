# Step 2324: the alignment receipt applied to the test docket

Lane 2. `date -u` at the start **18:40:34 UTC**, 2026-12-08; two-hour wall limit, so a hard stop at
20:40 UTC. Record step: nothing is fitted, tested or evaluated, no formula is evaluated, no Eye-derived
file is opened, read or counted, and no reading floor applies. What this step does is apply lane 2's
own finished receipt from step 2320 (`results/gather_2320_20261208/docket_align.tsv`, sha256
`7ccfd278…`) to the owner-facing docket, `notes/gather/TEST_DOCKET_20261208.md`, in place, so that the
two docketed tests struck in the journal stop reading `live` and eleven cost cells stop printing
figures their own gather rows contradict.

Nothing here re-derives a test, a price or a verdict: every new figure is the receipt's
`authoritative_figure` column, and every one of them greps verbatim in the gather row the receipt
names. Step 2321 (`notes/gather/MENUS_2321.md`) and step 2323 (`notes/IDEAS.md`) were not read, as the
task directs; `notes/IDEAS.md` was not opened or edited at all.

## Positive controls, all read before any edit

Read at HEAD `7a207ef16`; the working tree was clean except for this step's own new files.

| control | expected | observed | verdict |
|---|---|---|---|
| (a) receipt rows and actions | 40 rows; 11 update / 23 keep / 2 unresolved / 2 not a ledger idea / 2 strike | 40 rows; 11 / 23 / 2 / 2 / 2 | pass |
| (b) `docket.tsv` | 40 data rows, sha256 `256e25b3…` | 40 rows, `256e25b3da889e85…` | pass |
| (b) `docket_after.tsv` | 43 data rows, 12 columns, sha256 `e1e5a915…` | 43 rows, 12 columns, `e1e5a915e58533ed…` | pass |
| (c) rows 13 and 25 | `I2237-10` and `I2244-17` read `live`; strikes name 2237 and 2244 | both read `live`; the receipt's two strike actions name 2237 and 2244 | pass |
| (d) unresolved ids | `I2294-2` and `I2277-10`, no printed figure | same two ids; authoritative figure column reads `no figure printed` | pass |
| (e) `notes/pending/` | does not exist | did not exist before the first edit | pass |

No control failed, so the edit went ahead. `notes/pending/` was recreated only at the end, for this
step's ledger rows, under the housekeeping rule that makes this lane write there and not in
`notes/IDEAS.md`.

## Stage 1 — the map, before any edit

`results/gather_2324_20261208/apply.tsv` (sha256 `0b401f45…`) has one row per receipt id: docket
number, the cell as the docket printed it, action class, the target cell text, the receipt's source row,
and a fragment quoted verbatim from that row. The script that builds it,
`scripts/build_apply.py`, re-reads each cited gather line and **exits non-zero if a fragment is not a
substring of it**; that is how the two strike phrases were caught as line-wrapped in 2320's note and
joined before matching. Row counts: 40 = 11 update + 23 keep + 2 unresolved + 2 strike + 2 fact, which
is control (a) again, computed from the same file rather than trusted.

Two wording differences between the receipt and the markdown table were found and recorded rather than
smoothed: the receipt's `docket_cell` for rows 33, 36 and 39 is taken from `docket.tsv`
(`unpriced (estimate by 2305)`, `30 min (the IDEAS row says 45)`), while the note's table prints
`not stated`, `30 min (45 in IDEAS)` and `not stated`. The id, not the paraphrase, is what the map
joins on, and the target cell is the receipt's authoritative figure in every case.

## Stage 2 — eleven cost cells

Replaced, and only these, with the receipt's authoritative figure plus
`(2320's receipt, applied at 2324)`:

| row | id | was | now |
|---|---|---|---|
| 1 | `I2237-9` | about 1 h | 20–30 min plus a shuffled-label null |
| 8 | `I2251-4` | 30 min | ~20 min |
| 14 | `I2237-4` | 30 min | 20–30 min, bookkeeping |
| 17 | `I2281-1` | 25 min | 45 min, published positions and counts only |
| 18 | `I2290-10` | 40 min | 1 h |
| 20 | `I2251-2` | 1 h | ~30 min |
| 26 | `I2248-1` | 45 min | ~20–30 min, no key fitting, published text only |
| 33 | `I2240-16` | not stated | 30 min, linear |
| 34 | `I2247-8` | bookkeeping | 30 min, no naming |
| 36 | `I2274-19` | 30 min (45 in IDEAS) | 45 min, positions only, deferred |
| 39 | `I2274-18` | not stated | 45 min, positions only |

The 23 `keep` cost cells are byte-identical, as are the 3 rows 2322 added, so 30 of the 43 cost cells
are untouched. Note the direction of travel: seven of the eleven get cheaper or clearer, but row 18
goes from 40 min to 1 h and rows 33 and 39 acquire a price where the docket printed none, because the
ledger row is the authority and 2305's estimate is not.

`cost_owner` in `docket_final.tsv` is retained byte-identical, because the stage-2 rule names the cost
cell only. It therefore still records who priced the cell in 2307 (`row states 30 min (est.)`,
`estimate by 2305`) and no longer describes the price it sits beside. That residue is recorded here and
in `audit.tsv` rather than fixed silently; a later step may retire the column, but this one is not
allowed to.

## Stage 3 — two strikes

Rows 13 and 25 stay exactly where they are, with their numbers, ids and questions, and their status
cell becomes:

- **13** `I2237-10`: `struck at 2237: a pooling audit of our own record, not a test of the eyes; kept
  for numbering, do not run`
- **25** `I2244-17`: `struck at 2244: an audit of how the record states fact 11, predicting a wording
  correction rather than anything about the glyphs; kept for numbering, do not run`

Both phrases are the receipt's (it quotes `## Iteration 2237 result` and `## Iteration 2244 result`);
each greps twice in `notes/gather/DOCKET_2320.md` and neither exists in the gather notes, so the strike
lives in the journal and the receipt is where it is recorded. **The numbers are not reused**: rows 13
and 25 keep their places so no later step renumbers the table, and the status block says so in the
live text. Their cost cells are left as printed (`30–45 min`, `about 1 h`) because the stage-2 rule is
about `update` rows; the status, not the price, is what says they are not to be run.

## Stage 4 — two unresolved costs

Rows 3 (`I2294-2`) and 12 (`I2277-10`) now read `10 min (ledger only); cost unresolved: its own note
prints no figure` and `30 min (docket only); cost unresolved: its own note prints no figure`. No
estimate was invented and no figure was moved: `GATHER_2294.md:519` and `GATHER_2277.md:220` have no
cost column at all, which is why the receipt calls them unresolved and left the ledger cell alone.

## Stage 5 — two ledger facts

Rows 19 (`F2229-17`) and 27 (`F2288-26`) now read `ledger fact, not an idea; pointer
GATHER_2229.md:289` and `ledger fact, not an idea; pointer GATHER_2288.md:271 (fact table)`. Both are
fact rows in their notes, not idea rows, and neither prints a cost.

The consequence the task names — a fact "must not appear in a sitting" — bites once. Row 19 was
sitting 6's only test. Sitting 6's `tests` cell now reads `none: 19 is a ledger fact, not a test
(2324)`, its cost cell `— (no test)`, and its stopping rule `not runnable: its only row is a fact, not
a test`. The seventh sitting's own tests (41–43) and the three absorbed rows are untouched. Row 27 was
in no sitting, so nothing else moved.

## Stage 6 — the counts the strikes falsify

Four live count sentences were re-derived, once each:

1. **five-line summary, item 2** — `43 rows are docketed: 39 live tests (35 priced, two with a cost
   unknown, 2 blocked by the image rule), 2 ledger facts and 2 struck rows kept for numbering`, plus
   the clause that seven sitting rows still cover the top twenty and the seventh sitting's six tests
   but sitting 6 carries no test.
2. **five-line summary, item 3** — `the docket contains no struck id` replaced by the two ids, their
   steps, and the fact that both stay for numbering marked do not run.
3. **the Answer's parenthetical** — `43 rows are docketed: 39 live tests (35 priced, two with a cost
   unknown, 2 image-blocked), 2 ledger facts that are not tests, and 2 struck rows kept for
   numbering`.
4. **the closed-on-completion line** — a new live section, "Live status after 2324 (supersedes every
   dated count below)", states `43 rows = 39 live tests (35 priced, 2 cost-unknown, 2 image-blocked) +
   2 ledger facts + 2 struck`, that row numbers are not reused, and that the dated 2307 continuation
   logs which still say `40 docketed (38 runnable, 2 image-blocked)` are history and stay as printed.

Two further clauses follow from stages 4 and 5 and were changed because they contradicted the table:
summary item 5's "cheapest entry point is I2294-2 at 10 minutes" (row 3 no longer carries a sourced
price, so it now names `I2258-1` at ~15 min and `I2237-11` at 15–20 min), and the paragraph above the
sitting table, which now records that row 13 is struck so sitting 1's "about 4.5 h" over-counts by
that row's printed 30–45 min. One changelog line names 2324.

The dated continuation logs keep their 2307 numbers: they are the record of what was true then, and
the new status section says so. That is why `40 docketed (38 runnable` still greps twice in the note —
once per dated log — while `41 runnable` and `contains no struck id` grep zero.

## Stage 7 — receipt and audit

`results/gather_2324_20261208/docket_final.tsv` (sha256 `adbdf205…`) has 43 data rows in 12 columns:
the eleven of `docket.tsv` plus `status_after`, which holds the status as it now stands (so `status`
and `status_after` can be compared row by row). Cost is the after value; `source_row_2322` is dropped
because it belongs to 2322's own receipt, which still holds it.

`audit.tsv` (sha256 `2616b311…`) has 23 rows, all `PASS`, each a string, hash or row-count comparison:
the five controls; 40/40 apply rows with a verbatim fragment; 43 markdown rows with numbers 1–43 in
place and every question, id and settle cell byte-identical to HEAD; exactly 17 changed cells (11 cost
update, 2 cost unresolved, 2 status strike, 2 status fact) and 30 untouched cost cells; 8 identity
columns of `docket_final.tsv` byte-identical to `docket_after.tsv`, with 30/43 cost cells and 39/43
statuses identical; 11/11 new figures present in the receipt's `authoritative_figure` column and both
strike phrases present in 2320's note; the decomposition by row counting
`43 = 39 (35 + 2 + 2) + 2 + 2`; zero stale `41 runnable`; sitting 6 carrying no test; and a `git
status` check that no ledger, shortlist, synthesis or other lane's note was touched.

The audit's one honest gap is the `cost_owner` residue recorded above; it is a read-only column this
step is not allowed to edit, and it is named rather than hidden.

## Limits

Nothing was run, computed or fetched: no test, no key fit, no formula, no solver, no network request,
and no Eye-derived file opened or counted. The only arithmetic is row counting and the 43/39/35 split
it produces; nothing was summed at 83, 1,027, the window lengths or the panel counts. Sources 0,
information items 0, ideas 0: two accepted rows read together (a struck pooling audit and a struck
no-double-filter audit) predict nothing new about the published glyphs, so the two-row idea test fails
as usual. The docket is not a menu verdict: no sitting was chosen, no sitting was declared lawful, and
the seventh sitting's barred T3/T4 build is still barred.

**Changelog pointer.** The docket's own changelog carries one 2324 line; this note is the step's state
file. `notes/gather/GATHER_2324.md` does not exist, as in earlier steps.

## Files

- `notes/gather/TEST_DOCKET_20261208.md` — 17 table cells, 4 count sentences, 2 clauses, 1 sitting
  cell and 1 changelog line
- `results/gather_2324_20261208/apply.tsv`, `docket_final.tsv`, `audit.tsv`, `counts.txt`
- `results/gather_2324_20261208/scripts/build_apply.py`, `apply_edits.py`, `build_final.py`,
  `build_audit.py`
- `notes/pending/step2324_IDEAS_ROWS.md` — this step's ledger rows for lane 1
