# The two quoted menus: what the six bodies actually print

Step 2321, lane 3. Transcription only, on record and synthetic material: no Eye
digit was opened, no chart or order was measured, and nothing was fitted to the
eyes. Timings by `date -u`: step began **2026-12-08 17:04 UTC** (orchestrator
clock); first session 17:05:09 → 17:20; this continuation session started
**17:23:11**, re-fetched the bodies at 17:24:50, re-read the two Lymm wiki pages
at **17:39**, and closed at **17:48**; a third session opened **17:50:31** and
closed at **18:02** without fetching any body; a fourth session verified at
**18:03–18:12**, also without fetching. Step wall clock **68 minutes**, inside
the two-hour limit. Reading stopped because no body left in the task's
allowlist carries either menu (see the continuation sections), and the lane's
next delta sweep is not due until 2026-12-11 06:58 UTC.

## Answer (five lines)

1. **No: none of the six bodies prints either menu.** The 36 reading-order
   definitions and the 4,320-chart census exist only as rules and counts, so
   neither menu could be transcribed as rows.
2. **T3's 4,320-chart census is rule only.** Every source gives the product
   6 × 6 × 120 (one order for the even triangles, one for the odd, and 5!
   relabellings of the five directions) and the count 4,320; Lymm's own
   `Reading Orders` page states the generator in words. None prints a chart
   table or a member name.
3. **T4's 36 reading orders are rule only as well.** The wiki, codewarrior0,
   Lymm and the Korean log print "36", "six of 36 schemes fit" and
   "120 × 36 = 4,320"; the Korean §4 table prints six named alternatives,
   which are not the 36-order menu.
4. **Twenty-five accepted rows were collected verbatim and all 25 grep on their
   own source line; nine transcript rows verify verbatim** after one correction
   (the Korean △ bullet had lost a "+2"). The step added **zero** new sources,
   **one** information item and **zero** ideas.
5. **Both statuses remain quote-only but are buildable at a stated, still
   unevaluated cost**; the "read later" branch of sitting 7 is closed for every
   body named in the task and for the two wiki pages the record holds.

## Stage 1 — what the record holds

`results/gather_2321_20261208/held_rows.tsv` holds **25 rows**, one per accepted
line, from the five gather notes and the synthesis:

- `GATHER_2205.md`: F2205-22 (the 36-orders sentence and ~86,000), F2205-37
  (the 0–4 numbering, 36 schemes, six fit, one chosen).
- `GATHER_2219.md`: F2219-12 (6 × 6 × 120 = 4,320 maps), F2219-13 (the ~86,000
  does not match the loop counts), F2219-25 ("read order" never meant panel
  order), F2219-28 (Lymm's `Reading Orders` page has two revisions), F2219-35
  (the wiki sentence entered in one edit, 2023-01-25), F2219-43 (the wiki's first
  technical content dates to 2022-12-30), F2219-46 (the script's loops
  enumerate 4,320).
- `GATHER_2245.md`: F2245-4 ("36 possible reading orders", 2022-12-30), F2245-8
  (the three counts; 4,320 = 36 × 5!), F2245-38 (36 schemes, six fit best, one
  chosen), F2245-42 (Toboter's Progress document states no reading order gives
  contiguous values).
- `GATHER_2248.md`: F2248-13 (the two triangle orders and the 0–4 numberings),
  F2248-15 (120 direction numberings × 36 reading orders = 4,320; the §4
  alternatives).
- `GATHER_2226.md`: F2226-6, -7, -8, -9, -11 (the 0–84 order, its restatement,
  its withdrawal and the script's search).
- `GATHER_2291.md`: F2291-21 (the 4,320-chart tie sentence), F2291-22 (432
  compact numberings carry 1,728 charts under per-corner digits, so the 120-way
  figure is one numbering choice among several).
- `SYNTHESIS_norepeat_labels.md`: M12 (the 0–84 rival), M14 (the numbering
  chosen from 36 schemes) and M34 (the six-traversal comparison the zero and the
  isomorphs are relative to).

Each phrase was checked against the line that carries its own id, not merely the
file: **25/25 pass**, all links present (`verify_2321.tsv`). The second session
found eight accepted rows the first pass had missed — F2219-25, -28, -35, -43,
F2226-8, F2245-42, M34 and F2291-22 — by re-scanning the same six notes for the nouns
"reading order", "chart", "census" and the number 4,320; nothing outside those
notes was consulted. No phrase failed, so the stage did not stop.

## Stage 2 — verdicts from the record alone

`verdicts.tsv` gives one row per test:

- **T3, the 4,320-chart census — rule only.** The rows name the count and the
  generator rule (F2291-21, F2219-12, F2245-8, F2248-15, F2205-17) and print no
  chart list.
- **T4, the 36 reading orders — rule only.** The rows name 36, the six-fit
  selection and the 0–84 rival (F2205-22, F2205-37, F2245-4, F2245-8,
  F2245-38, F2248-15, F2219-35, F2219-43, M34) and print no definitions.

Nothing was opened to reach these verdicts; they follow from the record.

## Stage 3 — the named bodies re-read

Six bodies were read on 2026-12-08, four named by the task and two that the
record already holds as bodies (so re-reads, not new sources). Verbatim extracts
are in `transcripts.tsv` (**9 rows**), each checked against its cached body by
`scripts/gather_2321_verify.py`.

- **wiki.gg `Eye Messages`** (S2245-1, wikitext, whole page, 154 lines). "Out of
  the 36 possible standard reading orders, only one order produces an unbroken
  range of base 10 values, from 0-82 …". The accepted order is an **image**
  (`Orthodoxtrigramreading.png`), and the page prints no list. Its `Current
  Progress` section points to Toboter's Progress Document and the Emerald Tablet
  index — both outside this step's allowlist and not opened.
- **Toboter's script** (S2219-19, whole file, 47 lines). Three nested
  `permutations(range(3))` / `permutations(range(5))` loops generate the space and
  print only surviving tuples with their distinct-value counts; it is a
  generator, not a printed census, and it embeds the nine messages inline.
- **The Korean log** (S2248-2, whole `RESEARCH.md`, 1,144 lines). §1 states
  "방향 번호 120가지 × 읽는 순서 36가지 = 4,320조합 중 … 하나뿐 (`alt1.py`)";
  §4 prints a six-row table of alternative reading orders. A grep of the whole
  file finds the number 4,320 twice (both rule sentences) and never a list; the
  script it cites (`alt1.py`) is not in the tree read here.
- **codewarrior0's overview** (S2205-32 / S2245-52, plain-text export, 57 KB).
  "Out of 36 possible schemes, six of them give the best statistical fit …".
  A whole-file grep finds exactly one paragraph about ordering. The scheme is an
  image.
- **Lymm, `Reading Orders`** (S2205-17; the record already holds this body, and
  it is the wiki page whose subject *is* reading orders; 1,678 bytes, three
  paragraphs). "… every reading order is technically a substitution of every
  other, on the set of even and odd position trigrams." That sentence is the
  rule that generates the 36; the page prints no orders.
- **Lymm, `Trigrams`** (S2205-18; also a held body; 622 bytes, one paragraph).
  No list, no permutation, no count.

**One correction.** The first session's transcript of the Korean §1 triangle
bullets read "△: 아랫줄 g+1, g+2 + 윗줄 g"; the body reads "윗줄 g+2". The
re-check caught the dropped "+2" and `transcripts.tsv` now carries the body's
text with the correction dated. It matters because that sentence fixes which
three eyes each triangle uses, i.e. the input the 36 orders permute.

**One information item** (the step's only new fact, from a section not
summarised in the record): the Korean log's triangle index arithmetic —
down-pointing triangles take upper-row *g* and *g+1* plus lower-row *g*;
up-pointing triangles take lower-row *g+1* and *g+2* plus upper-row *g+2*. No
held row carries that arithmetic (`grep` for 윗줄/아랫줄 across `notes/gather/`
returns nothing). It is a quoted definition, not a menu, and it is what makes
the T4 recipe below concrete.

**Second-order checks** (does the ledger quote the body correctly?): the
sentences the rows quote from the wiki page ("Out of the 36 possible standard
reading orders…", "~86,000 reading order possibilities"), from Lymm's page
("Each eye has one of 5 possible positions: center, up, right, down, left…",
"every reading order is technically a substitution of every other") and from
Toboter's script (`if len(s)<=83`) all appear in the cached bodies, allowing the
declared bold-markup stripping. No misquote was found beyond the "+2" defect
above.

**The six-row gap, closed from the record alone (continuation 2).** The Korean §4
table prints six traversals with adjacent-double counts 0, 6, 5, 0, 0, 0
(standard first). M34 says "three orders keep the zero", citing PR2291-A, and the
first session could not tell whether PR2291-A's six orders were the Korean
table's six. They are: PR2291-A is the record's id for the prose paragraph at
`GATHER_2291.md:707`, which restates that table row for row — "the standard
order gives **0 adjacent doubles and 13 strong isomorphs**, while swapping the
triangle orientations gives 6 and 3, separating down- from up-triangles gives 5
and 0, reading each row pair right-to-left gives 0 and 1, reversing row-pair
order gives 0 and 1, and boustrophedon gives 0 and 0" — and the cached Korean
body's §4 cells read 표준 0/13, 그룹마다 ▽△ 6/3, ▽ 전부 → △ 전부 5/0,
오른쪽→왼쪽 0/1, 순서 거꾸로 0/1, 지그재그 0/0. Same six traversals, same order,
same two columns. So M34 and the Korean table are one source, not two, and a
sitter may cite either. This is a reconciliation of two held rows, not a new
fact, and it required no body fetch and no digit read.

## Stage 4 — menus written only where printed

- `orders36.tsv` was **not** written: no source prints the 36 definitions.
  The gap line, and nothing else, is: *the 36 reading-order definitions are
  printed in no body read here; F2205-22, F2205-37, F2245-4, F2245-8, F2245-38,
  F2248-15, F2219-35, F2219-43 and M34 print only counts, dates and selection
  outcomes; the six alternatives in Korean §4 are not the menu; Lymm's
  `Reading Orders` and `Trigrams` pages print the rule, not the orders.*
- `charts4320_spec.md` was written: it records what the census **is**, quoted
  per source, and states explicitly that it is a rule, not a list. No chart was
  built or named. It now also names the three possible starting points for a
  build, all unevaluated.

## Stage 5 — restated statuses

`status.tsv`:

- **T3**: still quote-only for the menu; **buildable at a stated cost**.
  Recipe: enumerate 3! even-triangle orders × 3! odd-triangle orders × 5!
  direction relabellings = 4,320 charts, mapping the 1,036 groups through each,
  starting from Toboter's script (self-contained) or the repository's own
  grouping. Cost left unevaluated: about 10 minutes to write the ~20-line
  enumerator, under a minute to emit 4,320 actions; the printed 20-minute
  measurement is untouched.
- **T4**: still quote-only for the menu; **buildable at a stated cost**.
  Recipe: enumerate 3! upward-triangle orders × 3! downward-triangle orders = 36
  reading orders, applied to the published grouping, using the Korean log's
  index arithmetic for which eyes belong to each triangle. Cost left
  unevaluated: about 10 minutes to write the enumerator, under a minute to emit
  36 actions; the printed 40-minute measurement is untouched.
- **Lane 2 docket line**: T3/T4 costs are unchanged; no menu rows were added;
  the "read later" path in `sitting7_checklist.tsv` is closed by six body reads,
  and the two build recipes now name the exact index arithmetic.

## Stage 6 — audit

`audit.tsv` records twenty-three checks (eighteen from the first two sessions,
three from session 3, two from session 4), all passing: 25/25 phrases on their own
lines; 9/9 transcript rows verbatim after the one correction; all links present;
the four fixed controls (a)-(d) re-verified; no count, range, frequency or gap
evaluated; no digit build; no arithmetic at 83, 1,027, the window lengths or the
panel counts; network confined to six URLs (the four named bodies and two
record-held wiki pages); nothing written outside this note and its receipts; the
private fixture untouched.

Control (d) needed a careful read. `git grep` finds many **prose** mentions of
4,320 and the 36, and it finds **runtime generators** — `scripts/digitmap_1740.py`
holds the six digit orders, `scripts/work/W180/digit_charts.py` builds a 720-chart
menu, and the October 1 scan is described in `REPORT.md` — but no committed file
holds a 36-order list or a 4,320-member list. Control (d) therefore passes, and
2317's quote-only verdict stands.

## What the continuation added, and why it opened no new source

`~/eyeloop/RESEARCH_STATE.md` (17:01 UTC) says all three territories are read out
and that no lane has anything due before 11 December; stage 3 nevertheless limits
the network to four named bodies. The continuation therefore read **no new
source**: it re-read the two Lymm wiki pages the record already holds as bodies
(S2205-17, S2205-18), which is a re-read under the task's own counting rule, and
spent the rest of the session on verification — the transcript re-check that
found the "+2" defect, the stage-1 completeness re-scan that found seven missed
accepted rows, and whole-body greps confirming that no fetched body carries a
list.

## What changed, and what did not

- **Changed:** the menus are no longer "unread community numbers"; they are
  **unprinted community rules**, with six bodies checked, the gap named, one
  transcription defect fixed, seven further accepted rows collected, and the
  triangle index arithmetic written down for the T4 recipe.
- **Not changed:** no test was run, no statistic computed, no key fitted, no
  plaintext sought. Nothing readable appeared. No RECOVERY-gate or Tier-2 credit
  is claimed.

## The third session: why it fetched nothing, and what it closed

The continuation instruction was to keep reading new sources until 110 minutes
had passed. That was blocked twice over, and both blocks are external to this
step: (i) stage 3's allowlist names four bodies and says "no other body"; all
four are read, as are the two wiki pages the record holds, so no allowlisted
place remains; (ii) `~/eyeloop/RESEARCH_STATE.md` (17:38 UTC) records "every
territory is read out and no outside corner remains on a named property", with
lane 3's delta sweep "not before 2026-12-11 06:58 UTC" — a sweep today would
break the 72-hour cadence the gathering mode sets. No new body was fetched; the
network log for the whole step stays at six URLs.

The session spent its time on the record instead and produced two changes:

1. **The six-row gap is closed** (Stage 3 above): PR2291-A and the Korean §4
   table are one six-row source, matched cell for cell, so M34's "three orders
   keep the zero" is not a second, unnamed experiment.
2. **One audit row was wrong and is corrected.** The continuation-1 audit row
   "delete of fetched bodies" claimed the cached bodies were deleted; they are
   kept (seven files, about 222 KB) exactly as the note and `RECEIPTS.sha256`
   say. Keeping them is what lets the verbatim check be re-run, so the row is
   now recorded as `kept`, with the reason.

Neither change is a new source, a new fact about the eyes, or an idea: the
step's count stands at **0 new sources, 1 information item** (the triangle index
arithmetic from continuation 1) and **0 ideas**. No menu row was added; both
statuses are unchanged from Stage 5, and the lane-2 docket line gains only the
six-row coincidence.

## The fourth session: one independent enumeration scan, and no body to read

Instruction for this session was to keep reading new sources to the 110-minute
mark. There was nothing to read: stage 3's four named bodies are all read, the
two record-held wiki pages are re-read, `~/eyeloop/RESEARCH_STATE.md` lists no
unvisited corner and forbids a sweep before 2026-12-11, and the one remaining
promising reference — Toboter's Progress document — is outside the allowlist
and is not cached anywhere in the repository, so fetching it would be a new
body. No request was made; the step's network log stays at six URLs.

The session spent its time on a different kind of check, one the earlier
sessions had not done systematically: whether any of the six cached bodies
prints an **enumeration** that a table-shape scan would catch even where the
words "reading order" never appear.

- **Table shapes.** A block scan over the six bodies finds no run of 36 or more
  table rows anywhere: the Korean log's 305 table lines fall into blocks of at
  most 19 rows (its §4 order table is six rows); `wiki.wikitext`'s 14 table
  lines are seed/coordinate cells and image markup; `cw0.txt` and both Lymm
  pages contain no table rows at all; `toboter.py` has no table and its only
  `print` emits the surviving tuple plus a length.
- **Control (d) re-run on machine-readable files.** `git grep -E '4,?320'`
  restricted to `*.tsv`, `*.csv` and `*.json` hits only three kinds of file:
  the two raw message dumps and the `messages.json` derivation (where the four
  digits occur *inside* longer base-5 strings), and manifest/PINS files where
  the number is an unrelated size. No committed data file enumerates 36 orders
  or 4,320 charts.

So the scan produced a negative and no rows: it strengthens Stages 2–4 without
adding a source, a fact about the eyes, or an idea. The step's count is
unchanged at **0 new sources, 1 information item, 0 ideas**, and both statuses
stand as printed in Stage 5.

## Receipts

Paths under `results/gather_2321_20261208/`: `held_rows.tsv` (25 rows),
`verdicts.tsv` (2), `transcripts.tsv` (9), `status.tsv` (4), `audit.tsv` (23),
`verify_2321.tsv` (34 check rows), `charts4320_spec.md`; SHA-256 in
`RECEIPTS.sha256` at close. Checker: `scripts/gather_2321_verify.py`.

The six fetched bodies are **kept** under ignored `generated/gather2321/`
(seven files including the raw wiki JSON, about 222 KB, well under the 1 GiB
scratch limit) so that the verbatim check can be re-run exactly:
`wiki.wikitext` 70d19286…, `toboter.py` 6bb634ca…, `korean.md` c9c29a34…,
`cw0.txt` 8ba36129…, `lymm_orders.md` d202f3a7…, `lymm_trigrams.md` 5a1835e4….
Re-running `python3 scripts/gather_2321_verify.py` reproduces 33 rows, 0
failures; with the cache deleted it would still verify 25/25 held rows and would
report the transcript stage as `NO-BODY-CACHE`.

The mandated `notes/pending/step2321_IDEAS_ROWS.md` was written by the first
session (no Tier 1 rows; two-sentence summary) and cleared upstream by step
2320's fold while this continuation ran; its fold receipt is
`results/gather_2320_20261208/continuation5/pending_2321.tsv`, which records
"0 rows, nothing folded". Session 3 re-checked that nothing had changed and
left the file cleared: it adds no rows, no items and no ideas, so re-creating a
pending file would be noise. No other pending file was touched.
