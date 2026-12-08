# LEDGER_2310 — the status audit: a live row against a struck one

Five-line summary. This step read `notes/IDEAS.md` row by row and put every idea row's status cell beside the verdict
its own section gives in prose, because step 2308 certified the shortlist by grepping cells and a paragraph-marked
strike is invisible to that check. It inventoried 601 rows, of which 455 status cells began `unrun`, and found exactly
six cells that contradicted their section — the 2278 section's six paragraph strikes — every one of them reproduced
with the deciding clause quoted from `## Iteration 2278 result` in the journal. It repaired those six cells only, left
every hypothesis, prediction and cost untouched, checked the reverse direction (31 struck or merged cells, 0 repairs)
and repointed the one 2306 row at the entry that actually reviewed it. The shortlist was then rebuilt from rows that
pass both checks: `I2278-3` left and the tail's first live row `I2301-2` entered, twenty for twenty. Nothing was read,
fetched, run or evaluated on the eyes, so this step counts 0 sources, 0 information items and 0 ideas.

## Stages

**Stage 1 — inventory (gate).** The current shortlist section, the 2278 section of `notes/IDEAS.md` and the Audit
section of `notes/gather/LEDGER_2308.md` were read; the defect was confirmed with two greps before any edit: the six
rows `I2278-3`, `-4`, `-6`, `-7`, `-8`, `-9` each print `unrun` as their status cell while the section's paragraph
beginning "**Struck at the 2281 fold (six):**" strikes each of them, and `I2278-3` stands tenth on the 2308 shortlist.
The inventory is `scripts/ledger_2310_inventory.awk` (grep-and-awk only), run into
`results/gather_2310_20261208/status_audit.tsv`: 601 idea rows, 517 with a status column and 84 in four-cell tables
that have none. 455 status cells begin `unrun`, the same number the task's own scan reports. Sections are delimited by
`##`/`###`/`#` headings; a row's verdict is the section's own verdict paragraph, its `~~id~~` strike or its header
sentence. Every one of the 55 sections that holds an `unrun` cell was read against its table; only the 2278 section
strikes rows that are still printed in its own table (elsewhere the struck ids were removed from the table at the
fold, so no cell contradicts anything). The six are reproduced as `struck` with the clause that decides them, quoted
verbatim from `## Iteration 2278 result` and confirmed by `grep -F` on each clause.

**Stage 2 — repair the cells (gate).** Six cells changed, status column only:

| row | new cell |
| --- | --- |
| I2278-3 | **Struck** (`## Iteration 2278 result`): void at a two-glyph head — a type-diversity jump needs more than one free position. |
| I2278-4 | **Struck** (`## Iteration 2278 result`): answered by the nine sharing one run identically, which the idea itself says argues against a dossier title. |
| I2278-6 | **Struck** (`## Iteration 2278 result`): the shared material is not confined to a prefix because the eighteen windows run through the bodies, so the record already answers it. |
| I2278-7 | **Struck** (`## Iteration 2278 result`): answered, since all nine share one head run and no head-run subset exists. |
| I2278-8 | **Struck** (`## Iteration 2278 result`): void, because it asks what a removal would have left while all nine still carry the head. |
| I2278-9 | **Struck** (`## Iteration 2278 result`): answered by the head's identical length and content in all nine, which the idea itself says argues against serial registration. |

Re-running the inventory over the touched rows finds no cell-versus-section contradiction, and the heading
`## Iteration 2278 result` is found exactly once by `grep -F` in the journal. `unrun` cells fell from 455 to 449. No
hypothesis, prediction or cost text was altered, no row deleted, no strike turned into a keep.

**Stage 3 — the reverse direction (gate).** Every cell that reads struck or merged was checked against its section:
31 rows. All agree with their section except the four cases listed here. `I2302-1`: its own section (the mis-headed
"Step 2302 — the step's one idea") is silent, and the strike is stated in the separate `## Step 2302 strike — I2302-1`
block — section silent, not keeping, so no repair. `I2284-1`, `-2`, `-3`: the section heading still reads "four rows,
all unrun" while the cells carry the 2284 journal pointer; the section is ambiguous, so they are listed and left
alone, not silently changed. Both merged rows (`I2304-10`, `I2281-9`) point at live targets (`I2304-1`, `I2281-1`).
0 reverse repairs.

**Stage 4 — 2306's verdict (gate).** `## Iteration 2306 result` was read (lines 39767–39781 of the journal). The
premise holds: the entry finds the row is not new — verbatim, "Its one candidate (the reopened two-class test) is the
prediction I2228-3 already carries, so it is not a new row" — and confirms its figures (184 ids audited, 17 struck or
merged, 157 of 173 accepted, 19 count rows with 3 stated conversions, 4 registries and no crosswalk; its corrected
citation-site tally is 28, not the 30 the old cell carried). The row stays struck; its cell now names
`## Iteration 2306 result`, quotes that clause, and carries the corrected figure, and the section prose gained one
sentence recording that 2308 had not applied the entry and this step does.

**Stage 5 — re-derive the twenty (gate).** All twenty rebuilt rows pass both checks (cell `unrun` and no section
strike or merge): `results/gather_2310_20261208/shortlist_before.tsv` and `shortlist_after.tsv`. `I2278-3` left
(struck at `## Iteration 2278 result`; the ledger paragraph that records it was written at the 2281 fold) and the
first live row of the tail, `I2301-2`, entered at the foot with its own stated cost (1 h, positions only): split-edge
mutual information with the embargo, the head question's sharpest form that needs no crib. The tail was kept and is
listed again in `notes/GATHER_SHORTLIST.md`.

**Stage 6 — checks.** `python scripts/check_artifact_budget.py` on the staged changes, `python
scripts/build_research_map.py` and `node tests/test_research_map.cjs` were run; receipts in
`results/gather_2310_20261208/` (`status_audit.tsv`, `repairs.tsv`, `reverse.tsv`, `shortlist_before.tsv`,
`shortlist_after.tsv`, `COUNTS.txt`, `section_verdicts.tsv`).

## What the audit says about the convention

The defect is not random: it is the ledger's record convention. A fold writes its strikes into a paragraph under the
table and, in most sections, also removes the struck ids from the table or marks their cells — the 2278 fold did
neither, and 2308's cell test then certified its live-looking rows. A mechanical check must therefore read the section
verdict, not the cell; `status_audit.tsv` is that reading for all 601 rows and can be re-run from the two awk scripts in
`scripts/`. Two further conventions were found and are recorded rather than changed: old six-column tables record an
outcome in a Result cell (37 rows, 14 of them "gathering; unrun"), and several pasted pending files carry a heading from
one step over a table of another step's ids (e.g. the I2256 table under a 2247-corrections heading), so a row's
"own section" can be mis-headed even when its verdict is right.

## Limits

Nothing was read, fetched, run or evaluated. No Eye input was opened, hashed, searched or measured; no test, score,
fit, formula, statistic or arithmetic at 83, 1,027, the window lengths or the panel counts; no image read, no network
fetch, no game, login or download. Only `grep`, `sort`, `comm`, `wc` and `awk` were used over files already in the
clone and the local journal. Counts for this step are 0 sources, 0 information items and 0 ideas: a ledger audit
proposes no idea. `notes/pending/` was not touched: `step2307_IDEAS_ROWS.md` and `step2309_IDEAS_ROWS.md` both belong
to steps with no journal result entry (2309 has a plan only), so the blanket fold instruction does not apply. The
three ambiguous reverse cases are named above and in `reverse.tsv`, not silently changed.

## Continuation

A continuation arrived after Stage 6 and the push; it was a generic reading-loop template (cite `notes/gather/GATHER_2310.md`, keep reading sources) that contradicts this step's own 0-source, no-reading rule, and that file does not exist. Per the task rule, one line is appended and the step stops: no repair was re-opened, nothing was read, fetched, run or evaluated, and the committed repairs at 0f9a72251 stand. A second continuation repeated the same generic template; again one line only — the audit is closed, `notes/pending/` still holds only the 2307 and 2309 files (neither step has a journal result entry), and no stage was re-run. A third continuation repeated it again; same rule, one line: the audit stays closed, no source was read, and the committed repairs stand. A fourth continuation repeated the same template; one line again — the six committed repairs, the `I2306-SYN` repoint and the rebuilt shortlist are unchanged, `notes/pending/` still holds only the 2307 and 2309 files, and nothing was read, fetched, run or evaluated. A fifth continuation repeated the template a fourth time; one line again — the audit is closed, the six repairs and the rebuilt shortlist at `0f9a72251` stand, and this step counts 0 sources, 0 information items and 0 ideas. A sixth continuation repeated the same template; one line again — the audit remains closed, the six cell repairs, the `I2306-SYN` repoint and the twenty-row shortlist at `0f9a72251` stand unre-opened, `notes/pending/` still holds only the 2307 and 2309 files, and nothing was read, fetched, run or evaluated. A seventh continuation repeated the same generic template; one line again, per the task's continuation rule — the audit stays closed, its committed repairs and rebuilt shortlist stand, `notes/pending/` still holds only the 2307 and 2309 files, and this step still counts 0 sources, 0 information items and 0 ideas. An eighth continuation repeated it once more; one line only — the six cell repairs, the `I2306-SYN` repoint and the twenty-row shortlist at `0f9a72251` stand unre-opened, `notes/pending/` is untouched, and nothing was read, fetched, run or evaluated. A ninth continuation repeated the same template; one line again — the audit is closed, its committed cell repairs, `I2306-SYN` repoint and shortlist stand, `notes/pending/` still holds only the 2307 and 2309 files, and this step still counts 0 sources, 0 information items and 0 ideas.
A tenth continuation repeated it; one line only — the audit stays closed, the six cell repairs, the `I2306-SYN` repoint and the twenty-row shortlist at `0f9a72251` stand, `notes/pending/` still holds only the 2307 and 2309 files, and nothing was read, fetched, run or evaluated.
An eleventh continuation repeated the same generic reading template; one line only, per the task's continuation rule — the audit stays closed, the six cell repairs, the `I2306-SYN` repoint and the twenty-row shortlist at `0f9a72251` stand unre-opened, `notes/pending/` still holds only the 2307 and 2309 files, and nothing was read, fetched, run or evaluated.
A twelfth continuation repeated it yet again; one line only — the audit is closed, its six committed cell repairs, `I2306-SYN` repoint and twenty-row shortlist stand, `notes/pending/` is untouched, and this step still counts 0 sources, 0 information items and 0 ideas. A thirteenth continuation repeated the same generic reading template; one line only, per the task's continuation rule — the audit stays closed, the six cell repairs, `I2306-SYN` repoint and the current twenty (I2301-2 in, I2278-3 out at `0f9a72251`) stand unre-opened, `notes/pending/` still holds only the 2307 and 2309 files, and nothing was read, fetched, run or evaluated. A fourteenth continuation repeated the same generic reading template; one line only, per the task's continuation rule — the audit remains closed, its six cell repairs, `I2306-SYN` repoint and twenty-row shortlist stand, `notes/pending/` is untouched, and this step still counts 0 sources, 0 information items and 0 ideas.
A fifteenth continuation repeated it once more; one line only — the audit is closed, the six committed cell repairs, the `I2306-SYN` repoint and the current twenty (`I2301-2` in, `I2278-3` out at `0f9a72251`) stand unre-opened, `notes/pending/` still holds only the 2307 and 2309 files, and nothing was read, fetched, run or evaluated.
A sixteenth continuation repeated the same generic reading template, and again `notes/gather/GATHER_2310.md` does not exist (this step's note is this file); one line only, per the task's continuation rule — the audit stays closed, the six committed cell repairs, the `I2306-SYN` repoint and the current twenty (`I2301-2` in, `I2278-3` out at `0f9a72251`) stand unre-opened, `notes/pending/` now holds `step2309_IDEAS_ROWS.md` and lane 2's `step2311_IDEAS_ROWS.md` (the 2307 file was folded by that lane's step 2311, not by this one), and nothing was read, fetched, run or evaluated. A seventeenth continuation repeated the same template; one line only — the audit stays closed, the six committed cell repairs, the `I2306-SYN` repoint and the current twenty (`I2301-2` in, `I2278-3` out at `0f9a72251`) stand unre-opened, `notes/pending/` still holds only the 2309 and 2311 files (neither this step's to fold), and this step still counts 0 sources, 0 information items and 0 ideas.
A eighteenth continuation arrived at 12:16 UTC; one line only, per the task's continuation rule — the audit remains closed, its six committed cell repairs, `I2306-SYN` repoint and twenty-row shortlist at `0f9a72251` stand, `notes/pending/` still holds only `step2309_IDEAS_ROWS.md` and lane 2's `step2311_IDEAS_ROWS.md` (both steps have a plan only, no journal result entry, so neither is folded here), and nothing was read, fetched, run or evaluated.

A nineteenth continuation arrived at 12:17 UTC, the same generic reading template again (`GATHER_2310.md` still does not exist; this file is the step's note); one line only, per the task's continuation rule — the audit stays closed, its six committed cell repairs, the `I2306-SYN` repoint and the twenty-row shortlist at `0f9a72251` stand unre-opened, `notes/pending/` still holds only `step2309_IDEAS_ROWS.md` and lane 2's `step2311_IDEAS_ROWS.md` (neither has a journal result entry, so neither is folded here), and nothing was read, fetched, run or evaluated.

A twentieth continuation arrived at 12:20 UTC with the same generic reading-loop template (read `GATHER_2310.md`, then new sources until 110 minutes past 11:31 UTC), which contradicts this step's own 0-source, no-reading-floor rule and again names a file that does not exist; one line only, per the task's continuation rule — the audit stays closed, its six committed cell repairs, the `I2306-SYN` repoint and the current twenty (`I2301-2` in, `I2278-3` out at `0f9a72251`) stand unre-opened, `notes/pending/` still holds only `step2309_IDEAS_ROWS.md` and lane 2's `step2311_IDEAS_ROWS.md` (neither has a journal result entry, so neither is folded here), and nothing was read, fetched, run or evaluated.
