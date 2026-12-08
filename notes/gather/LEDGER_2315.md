# LEDGER_2315 — the owed fold: 2309's two preflights, the panel test, and three ledger rulings

Five-line summary. This step did the fold that 2312's gate was written for: it ran G0–G10 over the three pending
files, found 2309 foldable and 2313 refused, and copied `I2309-1` and `I2309-2` verbatim into a new section of
`notes/IDEAS.md` with their printed costs and `unrun` status, opening one new row `I2309-TC` for the 246-pair panel
colouring at 2–4 h. It then applied three rulings on cells the 2309 entry decided: one pointer sentence each on the
two struck rows `I2228-3` and `I2230-2`, and the cost repair that turns `I2298-4` from `unpriced (positions only)`
into `2 h`, with a one-sentence amendment to the two out-of-ledger sentences that had called that row unschedulable.
The zero-row pending file owed for 2311 was already gone (deleted at `4648e4a92` by lane 2), so the lane duty here was
the deletion of 2309's file after its fold, and `notes/pending/` now holds only the 2313 file, untouched. Three folded
rows joined the shortlist tail at their own costs and the ranked twenty were re-stated unchanged. Nothing was read,
fetched, run, fitted or counted on the eyes: counts are 0 sources, 0 information items and 0 ideas.

## Stage 1 — gate preflight (gate for everything after)

`results/gather_2315_20261208/fold_gate_2315.tsv` runs G0–G10's checks per file, by id, with `grep`/`awk` only.

- **2309 — foldable.** `grep -cF '## Iteration 2309 result' ~/eyeloop/journal.md` = 1. The pending file declares
  two rows, both with ids in the 2309 range, so the owning step comes from the id and from no heading. G4: the file
  names `notes/gather/SPEC_2309_twoclass.md` as its full specification and that file exists; there is no
  `GATHER_2309.md`, so the spec is the source note. G7: `grep -cE '^\| *I2309-(1|2|-TC) *\|'` = 0, 0, 0 before the
  fold. G8: destination table is five-cell.
- **2311 — foldable, zero rows, file already absent.** `## Iteration 2311 result` greps once. The file that once sat at
  `notes/pending/step2311_IDEAS_ROWS.md` was removed in `4648e4a92` ("Step 2314 stage 6 … lane duty"); `git log
  --diff-filter=D` names that commit, and the 2311 entry says its own first session removed the earlier zero-row file
  under the same duty. There is nothing to delete and nothing to fold; recorded, not repeated.
- **2313 — refused.** `grep -cF '## Iteration 2313 result'` = 0. The file declares zero rows and waits for its entry;
  its first twelve lines were read only to confirm that declaration, and nothing in it was folded, edited or deleted.

Positive controls, all checked before any edit: `grep -c 'I2309-' notes/IDEAS.md` = 0; `I2298-4`'s cost cell read
`unpriced (positions only)`; `I2230-2`'s Result cell already carried the 2312 strike; `## Iteration 2313 result`
grepped 0 and the 2313 file's sha256 was `e5cfde6c…5209` before and after this step.

## Stage 2 — the 2309 fold (gate on stage 1)

One new section, `## Step 2315 fold of step2309_IDEAS_ROWS.md — two preflights kept, the panel test opened, none run`
(line 26), with one new five-cell table. `I2309-1` and `I2309-2` are copied verbatim: each hypothesis and each
prediction greps exactly once in `notes/IDEAS.md`, cost as printed (`30–45 min`, `15–30 min`), status `unrun`.

`I2309-TC` is the row the 2309 planner ruling orders: the 246 aligned-pair colouring with **swap** as the operative
predicate and **preserve** as a second arm (`c(G) ≥ 2`), frozen by `notes/gather/SPEC_2309_twoclass.md`, cost `2–4 h`,
status `unrun`. Its prediction cell quotes the row it replaces: `I2228-3`'s "No 2-colouring satisfies all 246 aligned
pairs unless the generator has such a pairing; if one exists it is unique up to the swap."

The fold paragraph names the pending file, the journal heading `## Iteration 2309 result`, and the entry's own clause
"Two claimed, two stand, both preflights for the specification and neither tested", which greps once in the journal.

## Stage 3 — the two rulings, pointers only (gate on stage 2)

One cell changed per row; `results/gather_2315_20261208/rulings.tsv` holds the before and after.

- **`I2228-3` (line 2738 after the fold).** The status cell keeps `unrun` and now carries `**Struck** (## Iteration 2228
  result)` with the corrected ground: as written the row says every aligned map "preserves" the classes, which a
  constant colouring satisfies, and its "unique up to swap" clause is false without connectivity evidence. C07 was the
  within-body adjacency graph of consecutive labels; this row and `I2230-2` both propose the 246 cross-window
  aligned-pair check; `I2309-TC` is the live carrier of that check; the three graphs — adjacency, aligned-pair
  colouring, `I2298-4`'s window-phase system — are distinct. The clause "**I2228-3** is struck as already covered"
  greps once.
- **`I2230-2` (line 46104).** The Result cell keeps its 2312 strike verbatim and gains one pointer sentence naming
  `## Iteration 2230 result`, the same corrected ground and the same live carrier; the trailing `none` cell is
  untouched, and the row still parses as a six-column row with its Result cell in the same place.

**One transcription, disclosed.** `I2228-3`'s strike exists on record — `results/gather_2306_20261208/acceptance.tsv` marks it `struck` against the
2228 entry, and that entry says "**I2228-3** is struck as already covered" — but its own status cell still read
`unrun`, because the 2228 fold states the strike only in the journal and its table carries no strike paragraph (which
is why 2310's section-based audit could not see it). Writing the existing strike into the cell is a transcription of a
recorded verdict, not a new decision: no verdict was reversed and nothing was reinstated. It is called out here so a
later audit does not read it as a 2315 strike.

## Stage 4 — the `I2298-4` cost repair (gate on stage 3)

Its cost cell (line 157) reads `2 h` and cites its own gather row's printed cost, "2 (equations over published
positions; no key, no search)", which greps in `notes/gather/GATHER_2298.md`; a pointer sentence says the row tests
window phases, not a label colouring, and is not the carrier of the panel check (that is `I2309-TC`).

The two out-of-ledger sentences, one sentence each, nothing else in either file:

- `notes/gather/SYNTHESIS_windows_sets.md`, the "cannot be scheduled" sentence: "and it has no stated cost, so it
  cannot be scheduled as it stands" became "its own gather row prices it at 2 h (amendment, step 2315: the earlier
  reading that it had no stated cost is superseded), so it can be scheduled as it stands".
- `notes/gather/SPEC_2309_twoclass.md`, item 33's quotation of that sentence: one added sentence records that the row
  is priced at 2 h by its own gather row and that the quoted "cannot be scheduled" clause is superseded.

`results/gather_2303_20261208/ranking.tsv` was **not** touched: it is an immutable snapshot receipt. Its rank 66 row
(`cost_minutes` = "unstated", `cost_basis` = "row gives no cost") is **superseded** by the cell repair above, and that
is recorded here rather than written into the receipt.

## Stage 5 — the 2311 zero-row file (gate on stage 4)

The 2311 file declares no rows, so it is deleted rather than folded; it had already been deleted at `4648e4a92`, which
discharges the duty without a second deletion. This step then deleted `notes/pending/step2309_IDEAS_ROWS.md` once its
rows were folded, which is the same lane duty. `notes/pending/` now holds only `step2313_IDEAS_ROWS.md`, unopened for
content and unedited; its sha256 is unchanged.

## Stage 6 — shortlist (gate on stage 5)

`notes/GATHER_SHORTLIST.md` gains a tail-additions block (13 added lines, 0 removed). `I2309-TC` joins the tail at
2–4 h with one line on why: it is the only live carrier of the panel test. `I2309-1` (30–45 min) and `I2309-2`
(15–30 min) both price **under one hour**; they are placed in the tail at their own costs, not in the twenty, because
2312 re-certified the twenty and no 2315 rule allows a re-rank, and because their use is conditional on the panel test
running. The ranked twenty stand exactly as printed, same ids, same order, same text.

## Stage 7 — audit and close (gate on stage 6)

`results/gather_2315_20261208/audit.tsv` holds the checks; the load-bearing ones:

- Every new or edited id appears once as a row: `I2309-1`, `I2309-2`, `I2309-TC`, `I2228-3`, `I2298-4`, `I2230-2`
  all grep 1 as row starts.
- Every quoted clause greps verbatim in `~/eyeloop/journal.md`: the 2309 fold clause 1, "**I2228-3** is struck as
  already covered" 1, "is struck as already covered" 3, "C07 is the within-body adjacency graph" 1.
- Headings: `## Iteration 2309 result` 1, `## Iteration 2311 result` 1, `## Iteration 2230 result` 1,
  `## Iteration 2228 result` **2** — the journal itself holds two genuine entries under that heading (lines 37565 and
  37605), one of them the finished-step entry. No 2315 edit caused the duplication and nothing here may merge them;
  the row's pointer names the heading, and both occurrences carry the strike language.
- The `notes/IDEAS.md` diff is +15/−3 lines: three new rows, their table header, the section heading and paragraph,
  and the new daily summary; the three removed lines are `I2298-4`, `I2228-3` and `I2230-2`, each re-added with
  exactly one pipe field changed (field 5 cost, field 6 status, field 6 Result). No row deleted, no verdict reversed,
  row total 601 → 604.
- `python scripts/check_artifact_budget.py`, `python scripts/build_research_map.py` and
  `node tests/test_research_map.cjs` were run on the staged changes; their output is appended to `COUNTS.txt` when it
  differs from the expected PASS/332-node/11-test result.

## Continuation (17) verification — the committed fold re-audited, nothing added

The earlier session's fold was already committed at `aeee99ffa` and present on `origin/main` when this continuation
began at 14:59 UTC (the artifact the continuation calls `GATHER_2315.md` is this `LEDGER_2315.md`), so this session
re-read only that session's output — this note and `results/gather_2315_20261208/` — and `git log`, as ordered, and did
not start over. Every acceptance check was re-run against the commit rather than trusted: controls (a)–(d), the
per-file gate receipt, the two folded rows cell-by-cell against the deleted pending file at `aeee99ffa^` (8/8 content
cells byte-identical), the six ids at one row start each, the journal clause greps, the heading counts, the 604-row
inventory (601 + 3) and the `notes/IDEAS.md` 15/3 diff shape. All pass. Two receipt details were corrected without
touching any ledger row: the strike's source receipt is now named in full
(`results/gather_2306_20261208/acceptance.tsv`, not a bare `acceptance.tsv`), and `audit.tsv`'s out-of-ledger line now
states the measured diff (+6/−3 across the two files; it had said "4 lines replaced / 3 added net"). The
continuation's reading list names no source absent from this note — 2312's gate, the three pending files, the
synthesis, the spec, the research state and the 2309 entry are all already summarised above — and this is a record
step with no reading floor and a count of 0 sources / 0 information items / 0 ideas, so nothing new was read. Lane 3's
2313 sheet and its pending rows file were not opened.

## Continuation (18) — new-source pass requested; none remains, checks re-run

This session resumed at 15:05 UTC, read this note and `results/gather_2315_20261208/` and `git log -3` first, and did
not redo the fold. The continuation ordered a new-source pass in three places. All three are empty of material:

- **The places named in the task not already in the note.** `notes/gather/LEDGER_2312.md` (its G0–G10 gate and the
  ten mis-headed places) and `results/gather_2312_20261208/fold_gate.tsv` are read here for the first time in this
  session and add nothing to Stage 1: the gate's G7 count and G0 test are exactly what stage 1 applied, and the
  mis-headed mapping is a 2312 finding, not a 2315 fold input. The synthesis, the spec, the two pending files and the
  2309 entry are already summarised above.
- **Lane 1's not-yet-visited list** (`~/eyeloop/RESEARCH_STATE.md`, "Not yet visited", lines 52–56) says every
  territory is read out and no outside corner remains on a named property; lane 1's next reading is the delta sweep
  not before **2026-12-11 03:30 UTC**. There is no named source for this step to open.
- **The most promising references met so far** are the ones already folded: this is a record step and the fold
  transcribed them.

So the reading pass found no new source, and the step's counts remain **0 sources, 0 information items, 0 ideas** for
the fold. Nothing was fitted, run, measured or counted on the eyes. All stage-7 acceptance checks were re-run against
the commit rather than trusted and all pass: controls (b) `I2298-4` costs `2 h`, (c) `I2230-2`'s Result cell keeps its
2312 strike and adds the 2315 pointer, (d) `## Iteration 2313 result` greps 0 and `notes/pending/` holds only the 2313
file; each of `I2309-1`, `I2309-2`, `I2309-TC`, `I2228-3`, `I2298-4` and `I2230-2` appears once as a row start; the
journal clause greps and heading counts are unchanged (2309 ×1, 2311 ×1, 2230 ×1, 2228 ×2 genuine entries); the
`notes/IDEAS.md` diff is +15/−3. Lane 2's 2314 pack and lane 3's 2313 sheet were not opened.

## Limits

Nothing was read, fetched, run, fitted or evaluated. No Eye input was opened, hashed, searched or measured; no
statistic, formula or arithmetic at 83, 1,027, the window lengths or the panel counts; no image read, no network, no
game, login or download. Only `grep`, `awk`, `sed`, `sort`, `wc` and `diff` over files already in the clone and the
local journal. The task allowed one new idea only if two accepted rows read together force a prediction about the
published glyphs: they do not — `I2309-1`/`-2` are preflights of `I2309-TC` and `I2309-TC` restates a prediction its
predecessor already carries — so no idea was claimed and the read-only `grep -i` was not needed. Counts: 0 sources,
0 information items, 0 ideas. Lane 2's 2314 pack and lane 3's 2313 sheet were not opened; only the 2313 *pending rows*
header was read, to confirm its zero-row declaration. Nothing outside this repository was written.

Receipts: `results/gather_2315_20261208/` — `fold_gate_2315.tsv`, `fold_receipts.tsv`, `rulings.tsv`,
`shortlist_2315.tsv`, `audit.tsv`, `COUNTS.txt`.
