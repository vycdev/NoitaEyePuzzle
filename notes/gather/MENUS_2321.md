# The two quoted menus: what the four bodies actually print

Step 2321, lane 3. Transcription only, on record and synthetic material: no Eye
digit was opened, no chart or order was measured, and nothing was fitted to the
eyes. Start `date -u` **2026-12-08 17:05:09 UTC**; body reads 17:09:32 UTC; close
`date -u` **2026-12-08 17:20 UTC** (about 15 minutes of wall clock, inside the
two-hour limit).

## Answer (five lines)

1. **No: the four named bodies print counts and rules, never the menus.** Neither
   the 36 reading orders nor the 4,320 charts exists as a printed list in the
   bodies this step was allowed to read, so neither menu could be transcribed as
   rows.
2. **T3's 4,320-chart census is rule only, not definitions printed.** Every
   source gives the product 6 × 6 × 120 (three eye orders for even triangles,
   three for odd, and 5! relabellings of the five directions) and the count
   4,320; none prints a chart table or a member name.
3. **T4's 36 reading orders are rule only as well.** The wiki, codewarrior0 and
   the Korean log print "36", "six of 36 schemes fit" and "120 × 36 = 4,320";
   the Korean §4 table prints six named alternatives, which are not the 36-order
   menu; no body prints the 36 definitions.
4. **Seventeen accepted rows were collected verbatim, and every one greps on its
   own source line**; the four body reads added eight transcript rows, two
   verdicts and two statuses, and **zero** new sources, information items or
   ideas.
5. **Both statuses remain quote-only but are now buildable at a stated, still
   unevaluated cost**; the "read later" branch of sitting 7 is closed, and the
   two build recipes are written down without running them.

## Stage 1 — what the record holds

`results/gather_2321_20261208/held_rows.tsv` holds **17 rows**, one per accepted
line, from the five gather notes and the synthesis:

- `GATHER_2205.md`: F2205-22 (the 36-orders sentence and ~86,000), F2205-37
  (the 0–4 numbering, 36 schemes, six fit, one chosen).
- `GATHER_2219.md`: F2219-12 (6 × 6 × 120 = 4,320 maps), F2219-13 (the ~86,000
  does not match the loop counts), F2219-46 (the script's loops enumerate 4,320).
- `GATHER_2245.md`: F2245-4 ("36 possible reading orders", 2022-12-30), F2245-8
  (the three counts; 4,320 = 36 × 5!), F2245-38 (36 schemes, six fit best, one
  chosen).
- `GATHER_2248.md`: F2248-13 (the two triangle orders and the 0–4 numberings),
  F2248-15 (120 direction numberings × 36 reading orders = 4,320; the §4
  alternatives).
- `GATHER_2226.md`: F2226-6, -7, -9, -11 (the 0–84 order, its withdrawal and the
  script's search).
- `GATHER_2291.md`: F2291-21 (the 4,320-chart tie sentence).
- `SYNTHESIS_norepeat_labels.md`: M12 (the 0–84 rival) and M14 (the numbering
  chosen from 36 schemes).

Each phrase was checked against the line that carries its own id, not merely the
file: **17/17 pass**, all links present. No phrase failed, so the stage did not
stop.

## Stage 2 — verdicts from the record alone

`verdicts.tsv` gives one row per test:

- **T3, the 4,320-chart census — rule only.** The rows name the count and the
  generator rule (F2291-21, F2219-12, F2245-8, F2248-15) and print no chart list.
- **T4, the 36 reading orders — rule only.** The rows name 36, the six-fit
  selection and the 0–84 rival (F2205-22, F2205-37, F2245-4, F2245-8, F2245-38,
  F2248-15) and print no definitions.

Nothing was opened to reach these verdicts; they follow from the record.

## Stage 3 — the four named bodies re-read

Only the four bodies the task allows were fetched, on 2026-12-08, and only their
reading-order text was read. Verbatim extracts are in `transcripts.tsv` (8 rows).

- **wiki.gg `Eye Messages`** (S2245-1, wikitext). "Out of the 36 possible
  standard reading orders, only one order produces an unbroken range of base 10
  values, from 0-82 …". The accepted order is an **image**
  (`Orthodoxtrigramreading.png`), and the page prints no list.
- **Toboter's script** (S2219-19, lines 26-44). Three nested
  `permutations(range(3))` / `permutations(range(5))` loops generate the space and
  print only surviving tuples with their distinct-value counts. It is a
  generator, not a printed census.
- **The Korean log** (S2248-2, `RESEARCH.md` §1 and §4). §1 states "방향 번호
  120가지 × 읽는 순서 36가지 = 4,320조합 중 … 하나뿐 (`alt1.py`)" and cites a local
  script that is not in the tree; §4 prints a six-row table of alternative
  reading orders (standard, group-swap, all-▽-then-△, right-to-left, reversed
  row-pairs, boustrophedon) with adjacent-double and isomorph counts. Six named
  alternatives are not the 36 definitions.
- **codewarrior0's overview** (S2205-32 / S2245-52). "Out of 36 possible
  schemes, six of them give the best statistical fit between the upward and
  downward triangles. Out of those six, this scheme is the only one that produces
  every number in the range 0-82 when read as base-5." The scheme is an image.

No body adds a member of either menu. The Korean §4 descriptions and counts are
already summarised in F2248-15 / M34, so an unread section yielded **no fact the
record lacks**.

## Stage 4 — menus written only where printed

- `orders36.tsv` was **not** written: no source prints the 36 definitions.
  The gap line, and nothing else, is: *the 36 reading-order definitions are
  printed in no body; F2205-22, F2205-37, F2245-4, F2245-8, F2245-38, F2248-15
  print only counts and selection outcomes; the six alternatives in Korean §4
  are not the menu.*
- `charts4320_spec.md` was written: it records what the census **is**, quoted per
  source, and states explicitly that it is a rule, not a list. No chart was
  built or named.

## Stage 5 — restated statuses

`status.tsv`:

- **T3**: still quote-only for the menu; **buildable at a stated cost**.
  Recipe: enumerate 3! even-triangle orders × 3! odd-triangle orders × 5!
  direction relabellings = 4,320 charts, mapping the 1,036 groups through each.
  Cost left unevaluated: about 10 minutes to write a ~20-line enumerator, under
  a minute to emit 4,320 actions; the printed 20-minute measurement is untouched.
- **T4**: still quote-only for the menu; **buildable at a stated cost**.
  Recipe: enumerate 3! upward-triangle orders × 3! downward-triangle orders = 36
  reading orders, applied to the published grouping. Cost left unevaluated:
  about 10 minutes to write the enumerator, under a minute to emit 36 actions;
  the printed 40-minute measurement is untouched.
- **Lane 2 docket line**: T3/T4 costs are unchanged; no menu rows were added; the
  "read later" path in `sitting7_checklist.tsv` is now closed by four negative
  body reads.

## Stage 6 — audit

`audit.tsv` records twelve checks, all passing: 17/17 phrases on their own lines;
all links present; the four fixed controls (a)-(d) re-verified; no count, range,
frequency or gap evaluated; no digit build; no arithmetic at 83, 1,027, the window
lengths or the panel counts; network confined to the four named bodies; nothing
written outside this note and its receipts; the private fixture untouched.

Control (d) needed a careful read. `git grep` finds many **prose** mentions of
4,320 and the 36, and it finds **runtime generators** — `scripts/digitmap_1740.py`
holds the six digit orders, `scripts/work/W180/digit_charts.py` builds a 720-chart
menu, and the October 1 scan is described in `REPORT.md` — but no committed file
holds a 36-order list or a 4,320-member list. The only text hit for "36 reading
orders" is `GATHER_2248.md`'s prose. Control (d) therefore passes, and 2317's
quote-only verdict stands.

## What changed, and what did not

- **Changed:** the menus are no longer "unread community numbers"; they are
  **unprinted community rules**, with the four bodies checked and the gap named.
  The sitting's "must be rebuilt from the digits or read later" is now only the
  rebuild branch.
- **Not changed:** no test was run, no statistic computed, no key fitted, no
  plaintext sought. Nothing readable appeared. No RECOVERY-gate or Tier-2 credit
  is claimed.

## Receipts

Paths under `results/gather_2321_20261208/`; SHA-256 recorded in `RECEIPTS.sha256`
at close. Fetched bodies stayed under ignored `generated/gather2321/` and were
deleted after the transcripts were written.
