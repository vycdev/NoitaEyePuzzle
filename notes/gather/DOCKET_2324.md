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

## Continuation check, 18:55–19:10 UTC

The step had already closed in the earlier session: commit `c146d0b7e` at 18:51:22 UTC held the
docket edit, this note, the four receipts and the pending rows, and `main` was level with
`origin/main`. The continuation therefore restarted nothing. It re-verified the committed result
against the edit's pinned parent with a new independent script,
`results/gather_2324_20261208/scripts/verify_after_commit.py` (its `BASE_REF`/`COMMIT_REF` default
to `c146d0b7e^` and `c146d0b7e`, so a re-run reproduces the receipt after later commits land), which
parses the markdown table it finds rather than reading the receipt back.

`results/gather_2324_20261208/audit_after_commit.tsv` has 29 checks, **29/29 PASS**: 43 rows numbered
1–43 with ids, questions and settle cells unchanged; cost changed at exactly
`[1, 3, 8, 12, 14, 17, 18, 20, 26, 33, 34, 36, 39]` and status at exactly `[13, 19, 25, 27]`; all 11
update figures matched to their receipt id and carrying the applied tag; both strike texts and both
fact pointers present; `docket_final.tsv` 43 rows in 12 columns with `status_after`; zero stale
`41 runnable` and zero live `contains no struck id`; the commit touching no shared owner file and 11
files in all. (The first pass printed 28/29 because the check itself expected the phrase
`43 rows are docketed:` three times; it occurs twice, correctly, and the check was fixed before the
recorded run.) One observational correction: the control preamble above says the files were read at
HEAD `7a207ef16`, while the commit's parent is `2b2123abe`; the docket file is byte-identical between
those two commits (`git diff --stat` empty), so no check is affected.

No new sources were read. The continuation's instruction to keep reading until 110 minutes had
passed presupposes a reading step; this is a record step whose fixed output is 0 sources, 0
information items and 0 ideas, and the task says an early close is correct once the edit, the
receipts and the audit are committed. `~/eyeloop/RESEARCH_STATE.md` was consulted only to confirm
that 2324 is lane 2's task and that no lane-2 reading item is outstanding; its own line 58 says the
lane's "Found, not read" backlog is not a substitute for a sweep. Nothing was added to Sources,
Information or Ideas because nothing was read for them. The empty scratch directory
`generated/2324/` was removed, and `python scripts/check_artifact_budget.py` passes on the staged
continuation changes.

## Continuation check 2, 19:02 UTC

A later continuation session pulled `main` to `8d6c803ef` (three other-lane commits on top of the edit,
including 2323's twelfth continuation) and re-ran `verify_after_commit.py` against its pinned
`c146d0b7e^`/`c146d0b7e` pair: **29/29 PASS again**. The docket file is byte-identical at the new tip
(sha256 `dd387a3b…`, unchanged since the edit), so no later lane touched the table. `~/eyeloop/RESEARCH_STATE.md`
was re-read only to confirm the orchestration state already recorded above: 2324 is a record step with
no reading due, and lane 2's next sweep is not before 2026-12-11 05:30 UTC. No new source was read, so
the counts stay 0 sources / 0 information items / 0 ideas; nothing was re-edited and no second commit of
content was needed.

## Continuation check 3, 19:04 UTC

`date -u` 19:04:32, one hour before the 20:40 hard stop; `HEAD` = `origin/main` =
`d4f195d27`. The applied docket is byte-identical to the edit (sha256 `dd387a3b…`), the
four receipts and `audit_after_commit.tsv` (29/29 PASS) are in place, and the working tree
holds only this note's own uncommitted line. No new source was read, because the record
step's fixed output is 0 sources and the orchestration state read at 19:01–19:05 UTC says
the same from the other side: `~/eyeloop/RESEARCH_STATE.md` records the seventh-pass review
of 19:05 UTC — "record steps are over", the docket frozen as 2324 leaves it — and puts
lane 2's next sweep no earlier than 2026-12-11 05:30 UTC. Reading new material now would
contradict both the step's own scope and that review, so no Source, Information or Idea row
was added and the counts stay **0 / 0 / 0**. Nothing was re-run, re-edited or fetched; this
entry and the artifact-budget pass are the continuation's only changes, committed once.

## Continuation check 4, 19:06 UTC

`date -u` 19:05:41, still an hour and a half inside the 20:40 hard stop. `HEAD` = `origin/main` =
`7b741a94c`, working tree clean; the applied docket is byte-identical to the edit (sha256 `dd387a3b…`)
and the three primary receipts carry the same hashes the note records (`0b401f45…`, `adbdf205…`,
`2616b311…`). `verify_after_commit.py` re-run at this tip: 30 checks, 30 PASS, none failing, so the
row numbers, questions and settle cells are still untouched and the 13 cost / 4 status cells are still
the only table changes. No source was read and nothing was run, computed or fetched: the record step's
fixed output stays **0 sources / 0 information items / 0 ideas**, and lane 2's next sweep is not before
2026-12-11 05:30 UTC. This entry and the artifact-budget pass are the continuation's only changes.

## Continuation check 5, 19:07–19:10 UTC

`date -u` 19:07:12; `HEAD` = `origin/main` = `f9ded2784`, working tree clean, so this continuation
restarted nothing. The committed result was re-checked by hand as well as by script, using greps
rather than reading either receipt back into itself: the docket still prints exactly **43 numbered
test rows** (1–43, plus the separate 1–7 sitting table), the file hash is unchanged since the edit
(`dd387a3b…`), the three primary receipts carry the hashes this note records (`0b401f45…`,
`adbdf205…`, `2616b311…`), and 2320's receipt still splits its 40 data rows **11 update / 23 keep /
2 unresolved / 2 not a ledger idea / 2 strike**. Control (d) re-reads verbatim at the tip: both
`I2294-2` (`GATHER_2294.md:519`) and `I2277-10` (`GATHER_2277.md:220`) carry `no figure printed` and
the ledger cell left byte-identical. The string `41 runnable` occurs zero times in the docket;
`applied at 2324` occurs twelve times (the eleven cost cells plus the one live-status sentence); rows
13 and 25 still carry their strike phrases and rows 19 and 27 their fact pointers. `verify_after_commit.py`
re-run at this tip: **30 checks, 30/30 PASS**.

No source was read, so **0 sources / 0 information items / 0 ideas** stand unchanged. The
continuation's instruction to keep reading does not transfer to this step: the task fixes the output
at zero sources and says an early close is correct once the edit, the receipts and the audit are
committed, and the seventh-pass review in `~/eyeloop/RESEARCH_STATE.md` (19:05 UTC) records that
record steps are over, that the docket is frozen as 2324 leaves it, and that lane 2's next sweep is
not before 2026-12-11 05:30 UTC. The only two sources the task names that are not already summarised
here, `notes/gather/MENUS_2321.md` and `notes/IDEAS.md`, are the two it forbids reading. Nothing was
fetched, fitted, run or computed, and no arithmetic was done at 83, 1,027, the window lengths or the
panel counts; the 43/39/35 decomposition remains row counting. The two-row idea test still fails: a
struck pooling audit and a struck no-double filter, read together, predict nothing new about the
published glyphs.

## Continuation check 6, 19:11–19:20 UTC

`date -u` 19:11:42; `HEAD` = `origin/main` = `ab6f7ecff` (lane 1's ledger 2323 continuation 16), working
tree clean apart from this entry. Re-checked the four controls the task fixes without re-reading either
receipt back into itself: `docket_align.tsv` (sha256 `7ccfd278…`) splits **11 update / 23 keep /
2 unresolved / 2 not a ledger idea / 2 strike** over 40 data rows; `docket_final.tsv` is 43 rows in 12
columns; the applied docket is byte-identical to the edit (`dd387a3b…`); `41 runnable` greps zero times
and `applied at 2324` twelve times.

One **new** check was added, independent of the committed verifier and of the receipts: the docket table
was parsed out of the markdown at both `c146d0b7e^` and the working tree and compared cell by cell across
all 43 rows and five editable columns. Exactly **17 cells differ**, at exactly the rows the stage rules
name — cost at `1, 3, 8, 12, 14, 17, 18, 20, 26, 33, 34, 36, 39`, status at `13, 19, 25, 27` — and no
id, question or settle cell moved in either direction. `verify_after_commit.py` re-run at this tip:
30 checks, **30/30 PASS**.

The same parse surfaced a **pre-existing** wording residue worth recording rather than fixing: 2322's
TSV paraphrases three cells that the markdown spells longer — row 41's cost (`15 min` in the TSV versus
`15 min (2317's estimate; the idea row gives no time)` in the note), row 31's status (`live (calibration
half struck)` versus `… struck by 2304)`), and the id column, where the markdown appends sitting tags
such as `(sitting 7, T1)` that `docket_final.tsv` keeps in `other_ids`/`source`. None of these is a 2324
change (the cell diff above shows those cells untouched), and stage 2 names the cost cell only, so they
are named here and left alone.

No source was read and nothing was run, computed or fetched. The two places the continuation names as
"not yet in the note" are `notes/gather/MENUS_2321.md` and `notes/IDEAS.md`, which this task forbids
reading; `~/eyeloop/RESEARCH_STATE.md` (19:06 UTC line) records that record steps are over, that the
docket is frozen as 2324 leaves it, and that lane 2's next delta sweep is not before 2026-12-11 05:30
UTC, so the lane's not-yet-visited backlog is not due here. Counts stay **0 sources / 0 information
items / 0 ideas**; the two-row idea test still fails. `python scripts/check_artifact_budget.py` passes on
this commit's staged files.

## Continuation check 7, 19:18 UTC

`date -u` 19:18:07; local `HEAD` `7bc252e23`, `origin/main` `bc3dde92d` (other lanes ahead, so this
continuation rebases before pushing). Working tree clean apart from this entry. Re-confirmed at the tip
by one pass each, not by reading any receipt back into itself: the four action classes of 2320's
receipt still split **11 update / 23 keep / 2 unresolved / 2 not a ledger idea / 2 strike** over 40
data rows (`awk` over its `action` column, first word); `docket_final.tsv` is **43 rows, 12 columns**;
the applied docket is byte-identical to the edit (sha256 `dd387a3b…`); the three primary receipts still
hash `0b401f45…` / `adbdf205…` / `2616b311…`. Nothing was re-run, re-edited, fitted or fetched.

The continuation again asks for new sources read to the 110-minute mark. That does not apply here and
is declined on three grounds recorded rather than assumed: the step fixes its own output at **0
sources, 0 information items, 0 ideas** and says an early close is correct once the edit, receipts and
audit are committed; the two named unread places are the two the task forbids (`notes/gather/
MENUS_2321.md`, `notes/IDEAS.md`); and `~/eyeloop/RESEARCH_STATE.md:54` (19:05 UTC, seventh pass)
records "record steps are over", with the docket frozen as 2324 leaves it and lane 2's next delta sweep
"not before 2026-12-11 05:30 UTC" (line 60). The lane's not-yet-visited backlog is therefore not due,
and reading it now would contradict both the step's scope and the orchestration record. Counts stand at
**0 / 0 / 0**; the two-row idea test still fails, because a struck pooling audit and a struck
no-double filter read together predict nothing about the published glyphs.

## Files

- `notes/gather/TEST_DOCKET_20261208.md` — 17 table cells, 4 count sentences, 2 clauses, 1 sitting
  cell and 1 changelog line
- `results/gather_2324_20261208/apply.tsv`, `docket_final.tsv`, `audit.tsv`,
  `audit_after_commit.tsv`, `counts.txt`
- `results/gather_2324_20261208/scripts/build_apply.py`, `apply_edits.py`, `build_final.py`,
  `build_audit.py`, `verify_after_commit.py`
- `notes/pending/step2324_IDEAS_ROWS.md` — this step's ledger rows for lane 1
