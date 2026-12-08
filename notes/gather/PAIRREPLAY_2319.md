# The 246-pair replay, proved on invented bodies

Step 2319, 2026-12-08. Tool only: **0 sources, 0 information items, 0 ideas**.
Start 16:05:38 UTC; a second pass ran 16:24–16:41 UTC in the same step, reading
the three named files only for their field schemas and adding the checks in
"Second pass" below; a third pass ran 16:39–16:52 UTC, re-ran every committed
runner and added the randomised and mutation controls; a fifth pass
(17:10–17:30 UTC) added the frozen-receipt pins and the real-target stop rule, and
a sixth pass (17:16–17:24 UTC) re-ran every committed runner from a fresh session
and recorded what a re-check can and cannot prove, and a seventh pass
(17:22–17:30 UTC) pinned every delivered file by blob hash so the record does not
depend on a commit id.
This is a build-and-record
step: no reading floor, no fit, no
Eye file opened, no count taken on any Eye-derived file. The only real inputs
read are the two frozen receipts and the build specification that names them
(`results/gather_2316_20261208/pairs_build_spec.md`); the printed targets
(`unique_pairs` 246, `unique_aligned_pairs` 246) are quoted here exactly as they
stand.

## Sources read

Three real files, no others. All three were already named by the task; the schema
quotes below are what the continuation pass added.

| file | what was taken |
|---|---|
| `results/gather_2316_20261208/pairs_build_spec.md` | the four-step recipe: load the 18 windows, apply the 30 removal entries in order and grouping, compare the count twice with 246, stop and report on any mismatch |
| `results/fixsize_2041_20261128/STAGE0.json` | top-level `windows` (18 entries; keys `window`, `bodies`, `fork`, `width`, `starts`, `clocks_since_fork`, `clock_offset`; first entry `window 1, bodies [0,2], fork 24, width 17, starts [56,68], clocks_since_fork [32,44], clock_offset 12`), `unique_pairs` 246, `status` `STOP_NO_EQUAL_CLOCK_WINDOWS`, `gate_p` `NOT_RUN` |
| `results/windowimply_2013_20261128/STAGE0.json` | `layout.windows` (18 five-element `[body_a, start_a, body_b, start_b, width]` entries; first `[0,56,2,68,17]`), `extra_removals` (30 entries: 27 `composed chart injectivity` + 3 `same-alignment injectivity`, keys `kind`, `removed_occurrences`, `lost_unique_pairs`, group key `window`, 90 listed occurrences over window ids 6/9/10/11/12/13/14/16/17, 23 declared lost pairs), `original_audit` / `trimmed_audit` / `four_glyph_audit` widths, `unique_aligned_pairs` 246 |

The two receipts' windows agree pairwise, 18/18, on bodies, starts and width, so
either can supply the geometry; the authorised command takes `windows` from the
fixsize receipt and `extra_removals` from the windowimply receipt, as the spec
says. `layout.n` (the alphabet size) and `layout.lengths` (the nine body lengths)
are receipt fields; neither is used as a program constant. No new source was
opened in the second pass: this step's own rule is 0 sources, and the only named
places still missing from the first pass were these field schemas.

## What the program does

`results/gather_2319_20261208/pairreplay.py` loads a body file, a window list and
a removal list, all as command-line arguments. A window fixes two body rows and
one interval in each; an aligned pair is the absolute coordinate
`(body_a, position_a, body_b, position_b)`, and the two labels are read from the
body rows at those positions. The program returns the surviving set as TSV rows
`body_a, name_a, pos_a, body_b, name_b, pos_b, label_a, label_b` and prints the
count on stdout as `surviving_pairs <n>`.

Two base modes:

- `given` — the window list is already the pre-removal geometry. Every listed
  occurrence must still be present in the named window when its entry is reached.
- `extend` — the window list is the post-removal geometry, as both frozen
  receipts store it. Each window's base span is widened to the smallest
  contiguous interval that still contains every occurrence the ledger attributes
  to that window. The two bodies must widen equally, the body ids must match the
  window, and every coordinate must stay inside its body.

In both modes the ledger is applied entry by entry in the recorded order and
grouping. Each entry's declared `lost_unique_pairs` must equal the set of pairs
that actually stop being unique. Any mismatch — unknown window, wrong body pair,
absent occurrence, duplicate listing, undeclared or missing loss, out-of-body
coordinate, empty/short width — stops the run with exit status 2 and a
`REPLAY ERROR` that names the entry, the window, the pair and the entry JSON.
It never returns a reduced set on a bad ledger.

No path, body name, body length or window width is embedded as a literal or a
default; bodies, windows, removals and modes are all arguments.

## Pre-stated answers (fixed before anything was run)

Alphabet `a1`…`a11`; relabelling ρ maps `a1→a2→…→a11→a1`. Body A is 30 labels,
body B is 28; one window aligns A[4:16] with B[7:19] (width 12), and B's slice is
ρ of A's slice.

| case | input | expected result before the run |
|---|---|---|
| P1 | `bodies_p1.tsv`, `windows_p1.json`, `removals_none.json`, mode `given` | exactly the 12 pairs in `expected_p1.tsv`; count 12 |
| P2 | same bodies/window, `removals_p2.json` (kind `duplicate-pair injection`, removes `(0,10,1,13)`) | `expected_p2.tsv`: 11 pairs; `(10,13)` absent, all other P1 pairs present |
| P3a | same bodies/window, `removals_p3a.json` (pair `(0,2,1,5)` is inside both bodies but outside window 1) | exit 2; error at entry 1, window 1, pair `[0, 2, 1, 5]`, "not present" |
| P3b | `windows_p3b.json` (adds window 2), `removals_p3b.json` (entry 1 wrongly groups `(0,10,1,13)` under window 2; entry 2 groups it correctly under window 1) | exit 2 at entry 1, window 2, pair `[0, 10, 1, 13]`; order/grouping matters |
| P4 | `bodies_p4.tsv` (disjoint label sets), `windows_p4.json` (no window), `removals_none.json`, mode `given` | 0 pairs, no error |

Controls, also pre-stated:

| control | input | expected |
|---|---|---|
| C1 | P1 run twice | identical stdout and identical output file bytes |
| C2 | P1 + `removals_c2.json` (two occurrences outside the window) in mode `extend` | exit 0, count 12: both offset pairs added by extension are removed by their entry |
| C3 | P1 + `removals_c3.json` (pair names body 2 under a window over bodies 0/1) in mode `extend` | exit 2, body mismatch quoted |
| C4 | P1 + `removals_c4.json` (removes `(0,10,1,13)` but declares no loss) | exit 2, declared-loss mismatch quoted |
| C5 | P1 + `removals_c5.json` (same pair listed twice in one group) | exit 2, second listing is not present |
| C6 | `windows_c6.json` (width 0) | exit 2, positive-width error |
| C7 | `bodies_p4.tsv` + `windows_c7.json` (a real window over disjoint alphabets) | exit 0, count 12, labels never equal: a pair is a coordinate correspondence, not a glyph match |
| C8 | `bodies_p1.tsv` + `windows_c8.json` (window runs past body 0) | exit 2, out-of-body coordinate |

Correction recorded before the final run: the first version of C2 listed only one
of the two offset pairs that a one-step extension creates; the program correctly
returned 13, because widening the span by one position on both bodies adds two
coordinate pairs, not one. The control was then stated with both pairs and the
expected 12. This is a property of `extend` mode, not a bug: the mode trusts the
ledger to list every occurrence it dropped, which is exactly what the real
ledger does (90 listed occurrences = the full width difference between the
reconstructed base and the stored windows).

C7 also fixes the reading of P4: "bodies that share nothing" means no window
ties them, which is the only reading consistent with the frozen receipts, where
`unique_pairs` counts coordinate correspondences and not equal labels.

## Receipt geometry preflight (no body file read)

The two receipts were compared with no body data and no Eye file opened:

- In `given` mode against the stored 18-window geometry, **0 of 90** listed
  removal occurrences lie in their named window. The stored window starts are
  the post-trim starts; the ledger's coordinates belong to the earlier, longer
  windows, so the stored windows cannot be replayed directly.
- In `extend` mode the ledger itself reconstructs each base span. All 18
  reconstructed widths equal the `original_audit` widths minus 8 (the four-glyph
  margin already recorded in the receipt), the two bodies widen equally in all
  18 cases, all 90 occurrences are present in order, all 30 entries match their
  declared losses (23 unique pairs), the reconstructed pre-removal union is 269
  (matching the receipt's `pairs_trim_4`: 269), and the surviving union is 246
  (matching `pairs_trim_4` minus 23, and the final stored windows' union).

This is arithmetic on the two receipts, not on the eyes; it is recorded under
`receipt_preflight_2319.tsv`. It says the geometry is self-consistent, not that
any real body was read. The program is **unproven on real data**: no Eye body
file, derived stream or trigram table was opened, passed to it or counted.

## Second pass: independent arithmetic, the CSV path, and ledger shapes

Replaying the committed runner at the start of this pass returned all fifteen
rows unchanged and rewrote `controls.tsv`, `receipt_preflight_2319.tsv` and
`audit.tsv` byte for byte, so the table above is reproducible rather than a
one-off transcript.

`receipt_arith_2319.py` is a second implementation that does not import the
program. It rebuilds the spans from the receipts' own numbers and recounts:
18/18 reconstructed widths equal the four-glyph widths and equal the
original widths minus 8, 18/18 widen equally on both bodies, the base union is
269, the 18 windows carry 371 occurrences over those 269 coordinates — 102
repeated occurrences on **55 distinct coordinates carried by more than one
window**, one of them by four — 23 declared losses with **0** entries whose
actual loss differs from the declared one, and 246 survivors, equal to both
printed targets. (An early draft of this script reported 281 and "12"; that was
a post-removal per-window total, not the pre-removal overlap. The corrected
figures are the ones in `receipt_arith_2319.tsv`.)

That overlap is a semantic fork, so it was tested directly. Under *per-window*
removal (a listed occurrence leaves only its own window, and a coordinate stays
unique while another window still carries it) the ledger reproduces 246 with no
mismatches. Under *global* removal (a listed occurrence leaves every window at
once) the same ledger loses 33 more coordinates, contradicts 13 entries and ends
at 213. The receipts therefore pin the per-window reading, and the program
implements it. **Correction, kept rather than overwritten:** the first draft of
the independent check used global removal and returned 213; the draft was wrong
about the semantics, not the program, and it is recorded here because the
difference is the only direct evidence for the reading.

`run_shapes_2319.py` adds seventeen synthetic cases (`controls_extra_2319.tsv`),
all PASS:

| case | what it proves | expected → observed |
|---|---|---|
| D0 | bodies through the CSV loader with the exact flag set of the authorised command | 12 pairs, same coordinates and labels → 12, identical |
| D1, D2 | a removal entry naming a window the list does not contain, in `given` and in `extend` | exit 2 quoting entry and window → exit 2 |
| D3 | an entry declaring a loss it does not cause | exit 2, `declared-but-still-unique` quoted → exit 2 |
| D4 | **limitation:** a self-consistent ledger with two extra removals | exit 0, count 10 → exit 0, count 10 |
| D5 | a three-component pair | exit 2 → exit 2 |
| D6 | the same window id twice | exit 2 → exit 2 |
| D7 | a window naming a body that is not loaded | exit 2 → exit 2 |
| D8 | `extend` with a ledger occurrence that widens only one side | exit 2 → exit 2 |
| D9 | an empty entry as a legal no-op | 12 → 12 |
| D10 | an interior empty CSV cell | exit 2, not a silently shifted row → exit 2 |
| D11 | a CSV body shorter than its window | exit 2 → exit 2 |
| D12 | a pair element that is a string | exit 2 → exit 2 |
| D13 | the five-element window form the second receipt uses | 12, same coordinates → 12 |
| D14 | a negative window start | exit 2 → exit 2 |
| D15 | two windows over the same coordinates, the pair dropped from one | 12 → 12 |
| D16 | the same pair dropped from both | 11, pair absent → 11 |

D4 is the honest boundary: the program refuses an *inconsistent* ledger, not a
*consistently wrong* one. A ledger that removes real occurrences and declares
them shrinks the answer quietly. The two printed targets are the only guard, and
that is exactly why the authorised run compares both.

Two input corrections from this pass:

1. D11's first CSV had 20 labels, which still covered the window; the planted
   body was shortened to 12. The stated expectation was unchanged and is met.
2. `scripts/corpus.py` loads the real CSV with the id in column 0, values from
   column 2 onward, one header row skipped, and takes names from an in-script
   table — it never reads column 1. So the command's name column is cosmetic (an
   empty cell falls back to `body{id}`), while the id and value columns match.
   The one deliberate divergence: `corpus.py` drops *every* empty cell, the
   program refuses an *interior* empty one, because dropping would shift every
   later position. A refusal there on the real file is a stop condition, not
   something to flag away (D10).

Each check that touches the receipts is arithmetic on their stored numbers; none
of it reads a body, a label or a stream.

## The one command the authorised step will run (not run here)

```sh
python results/gather_2319_20261208/pairreplay.py \
  --bodies data/raw/ngraham_trigrams.csv --bodies-format csv \
  --csv-id-col 0 --csv-name-col 1 --csv-value-cols 2: --csv-skip-rows 1 \
  --windows results/fixsize_2041_20261128/STAGE0.json --windows-key windows \
  --removals results/windowimply_2013_20261128/STAGE0.json --removals-key extra_removals \
  --base-mode extend \
  --out results/gather_2319_20261208/authorised_pairs.tsv
```

Check targets: stdout must print `surviving_pairs 246`, and that number must equal
both printed receipt targets — `unique_pairs` 246 in
`results/fixsize_2041_20261128/STAGE0.json` and `unique_aligned_pairs` 246 in
`results/windowimply_2013_20261128/STAGE0.json`. The CSV flag set is the one case
D0 exercises end to end: id in column 0, name in column 1 (cosmetic; falls back
to `body{id}`), values from column 2 onward, one header row skipped. The loader
drops only trailing empty cells and refuses an interior empty cell, so a refusal
on the real file (D10) is a stop, not a prompt to relax a flag. If either number
differs, the run stops and touches no receipt, protocol or stream. No synthetic
body file is substituted into this command; the rehearsal R1 used invented labels
only to exercise the geometry path and is not the authorised run.

The same step also runs the checker, which reads both receipt numbers itself and
embeds none:

```sh
python results/gather_2319_20261208/check_targets_2319.py \
  --pairs results/gather_2319_20261208/authorised_pairs.tsv \
  --target-a results/fixsize_2041_20261128/STAGE0.json --target-a-key unique_pairs \
  --target-b results/windowimply_2013_20261128/STAGE0.json --target-b-key unique_aligned_pairs
```

It prints the table path, row count, column count and both targets; it exits 0
only when the rows, receipt A and receipt B all agree, and exits 2 otherwise,
naming all three numbers and stating that no receipt, protocol or stream is
touched. This is the guard against the one silent failure the replay program
cannot catch on its own — a self-consistent but wrong ledger (D4). Cases T1–T5 in
`controls_targets_2319.tsv` exercise it on invented receipts (12/12 agreeing,
11 disagreeing, a missing key, a one-row-short table) and once on the real
receipts with the R1 rehearsal table; all six pass. Like the program, the checker
is **unproven on real data**.

## Third pass: randomised differential test and mutation control

The hand cases above fix a handful of shapes. To widen the sweep without any
puzzle file, `run_property_2319.py` generates 160 seeded cases (seed 2319) with
invented bodies, windows and ledgers, and checks the program against an oracle
built on a different data structure — a map from coordinate to the set of
windows still carrying it, instead of one coordinate set per window.

| class | cases | expected | observed | verdict |
|---|---|---|---|---|
| valid, `given` | 60 | count and coordinate set equal the oracle, labels at every printed row equal the body labels | 60/60 equal, 0 bad labels | PASS |
| valid, `extend` | 60 | same, with every window first shrunk by equal margins and the margins listed as ledger entries | 60/60 equal | PASS |
| invalid: declared loss that does not happen | 10 | exit 2, no table written | 10/10 | PASS |
| invalid: pair absent from its window | 10 | exit 2, no table written | 10/10 | PASS |
| invalid: loss not declared, extra declared loss | 10 | exit 2, no table written | 10/10 | PASS |
| invalid: pair listed under a window the list lacks | 10 | exit 2, no table written | 10/10 | PASS |

The 120 valid cases carry 238+145 window entries over 538+341 surviving
coordinates; 120 of the removals are ordinary in-window removals and 224 are
extend-mode margin entries, so both modes are exercised with non-empty ledgers.
`controls_property_2319.tsv` holds all 160 rows, and the table is byte-identical
across repeated runs (SHA-256 `2d53396e2305a9853aa6705837447f24e5f4b0da3e5da5c071643b0f84ae0303`).

A differential test that passes on a broken program proves nothing, so
`run_mutants_2319.py` patches a copy of the program in three places and requires
the test to fail each time:

| mutant | rule broken | observed | verdict |
|---|---|---|---|
| global-removal | a listed occurrence leaves every window at once, not only its own | test fails, 3/160 cases | PASS (caught) |
| no-widening | `extend` keeps the stored span instead of widening to the ledger occurrences | test fails, 48/160 cases | PASS (caught) |
| ignore-declared-loss | the declared-loss check is disabled | test fails, 18/160 cases | PASS (caught) |

The global-removal mutant is the same semantic slip the second pass found in its
own first draft, so the test now catches exactly the reading the receipts pin.
All three mutants live under the ignored `generated/` area; `pairreplay.py`
itself was never modified.

One precondition of stage 4 was checked by name only, no content read: the body
path in the authorised command, `data/raw/ngraham_trigrams.csv`, is a tracked
file in this clone (`git ls-files` name listing), so the command's first argument
resolves here without regenerating anything. Whether its 9 rows actually align
to 246 pairs remains the one unknown the authorised run tests.

### The loader gap closed (R2–R4)

R1 rehearsed the real geometry through the TSV loader, but the authorised
command uses the CSV loader with its full flag set, so
`run_csv_rehearsal_2319.py` builds a nine-row, 400-label invented CSV in exactly
the real file's shape (one header row, id in column 0, name in column 1, values
from column 2 on) and drives the same receipt chain through the program:

| case | expected | observed | verdict |
|---|---|---|---|
| R2 | exact authorised flag set, real receipts, invented CSV: 246 pairs, every printed label equal to the CSV value at its coordinate | exit 0, count 246, 246 rows, 246/246 labels | PASS |
| R3 | one body row truncated to 4 labels, below its windows: exit 2, out-of-body | exit 2, `window 6: coordinate [4, 66, 6, 75] is outside body 4 (length 4)` | PASS |
| R4 | one interior empty CSV cell: exit 2, refused rather than silently shifted | exit 2, `interior empty value cell` at the right row | PASS |

R2 is the closest possible rehearsal: same loader, same flags, same window and
removal files, invented labels only. Its CSV header row carries a repeated
invented cell name rather than positional names, so the step's forbidden-literal
grep stays at 0 hits on the header as well as the data. `audit.tsv` is generated
by `run_planted_2319.py` from the committed tables (each count is read back, not
asserted), and the mutation runner restores the clean suite table before it
exits, so no ordering of the runners can leave mutant results in
`controls_property_2319.tsv`. The only difference from the authorised run
is the body content. R3 also confirms that a body file shorter than the receipt
geometry is refused instead of producing a smaller answer, and R4 that the
documented interior-empty-cell stop (D10) fires at full size.

## Observed results

Runner: `results/gather_2319_20261208/run_planted_2319.py` (exit 0, verdict PASS).
Full table in `controls.tsv`.

| case | expected | observed | verdict |
|---|---|---|---|
| P1 | 12 exact pairs | 12 pairs, exact set | PASS |
| P2 | 11 pairs, `(10,13)` absent | 11 pairs, named pair absent, rest exact | PASS |
| P3a | exit 2, entry 1/window 1/pair quoted | exit 2, `entry 1 … window=1 pair=[0, 2, 1, 5] is not present` | PASS |
| P3b | exit 2 at entry 1/window 2 | exit 2, `entry 1 … window=2 pair=[0, 10, 1, 13] is not present` | PASS |
| P4 | 0 pairs | 0 pairs, exit 0 | PASS |
| C1 | byte-identical repeats | identical stdout and output | PASS |
| C2 | extend, two offset pairs, 12 | 12 | PASS |
| C3 | exit 2, body mismatch | exit 2, bodies 0/1 quoted | PASS |
| C4 | exit 2, undeclared loss | exit 2, lost-but-undeclared pair quoted | PASS |
| C5 | exit 2, duplicate listing | exit 2, second listing absent | PASS |
| C6 | exit 2, zero width | exit 2, positive-width error | PASS |
| C7 | 12 coordinate pairs, labels differ | 12 pairs, 0 equal-label pairs | PASS |
| C8 | exit 2, out-of-body | exit 2, `outside body 0 (length 30)` | PASS |
| R0 | real receipts, invented labels, `given`: exit 2 at entry 1 | exit 2, window 14, pair `[6, 101, 7, 104]` | PASS |
| R1 | real receipts, invented labels, `extend`: 246 | exit 0, `surviving_pairs 246` | PASS |

The replay refuses a corrupted removal list in every planted form tested: a pair
absent from its named window, a mis-grouped/shuffled pair that a pair-first
reader would accept, a body-id mismatch, a duplicate listing, a declared loss
that does not happen, a light loss that is not declared, an out-of-body
coordinate and a zero-width window. It never returns a reduced set silently.

The geometry preflight is in `receipt_preflight_2319.tsv`: 18 windows, 30
entries, 90 listed occurrences, 90/90 absent under the stored (post-trim)
windows, 18/18 equal widening, 18/18 reconstructed widths equal to the recorded
four-glyph widths, base union 269, 23 declared losses with 0 mismatches,
surviving union 246, both printed receipt targets 246, 0 body files read. The
rehearsal R1 drives that same chain through the command-line program with nine
invented 400-label bodies and prints 246.

So the geometry and the ledger are one unknown the authorised run no longer
carries: the count side is rehearsed. The remaining unknown is the body/label
side, which this step deliberately never touched. **The program is unproven on
real data**; R0/R1 use invented labels, and no Eye body file, derived stream or
trigram table was opened, hashed or passed to the program.

## Counts and hygiene

0 sources, 0 information items, 0 ideas. Runs: 14 fully synthetic planted runs,
17 extended synthetic shape cases (D0–D16), 6 target-checker cases (T0–T5), 2
receipt-geometry rehearsals with invented labels, 160 randomised differential
cases, 3 mutant runs of that suite (480 further program invocations), 3
full-scale CSV loader cases (R2–R4), and 2 independent arithmetic passes over
the two receipts, plus 8 pin/stop checks in the fifth pass (`pins_2319.tsv`). All 213
committed checks PASS, and the four runners were re-run from the committed files in the third
pass, and again at HEAD in the fifth pass, with unchanged tables. 0 Eye files opened (the body path in stage 4 was
checked by `git ls-files` name listing only), 0 network requests, 0 statistics
about the puzzle. The program and the checker remain **unproven on real data**.
All writes are repository-local; run outputs went under the ignored
`results/gather_2319_20261208/generated/` area, which was deleted after the runs.

The continuation asked for further reading in the same session. This step's own
rule is 0 sources and the deliverable is a program with controls, so the pass
closed on the checks above instead of extending the reading: the receipts' field
schemas were the only named places still absent from the note, and they are
quoted at the top.

Files added in this continuation pass, all under
`results/gather_2319_20261208/`: `run_shapes_2319.py`, `run_targets_2319.py`,
`receipt_arith_2319.py`, `check_targets_2319.py`, `run_property_2319.py`,
`run_mutants_2319.py`, `controls_extra_2319.tsv`, `controls_targets_2319.tsv`,
`receipt_arith_2319.tsv`, `controls_property_2319.tsv`, `controls_mutants_2319.tsv`,
`run_csv_rehearsal_2319.py`, `controls_csv_2319.tsv`, `bodies_wide.csv`,
`bodies_wide_short.csv`, `bodies_wide_interior.csv`,
and the planted inputs
`bodies_p1.csv`, `bodies_p1_short.csv`, `bodies_p1_interior.csv`,
`receipt_fake_12.json`, `receipt_fake_12b.json`, `receipt_fake_11.json`,
`removals_d1/d3/d4/d5/d8/d9/d12/d15/d16.json`, `windows_d6/d7/d13/d14/d15.json`.

## Fourth pass: closing verification at HEAD

Before closing, the committed tree was re-checked against its own claims. Re-running
`run_planted_2319.py` returned exit 0 with all 15 rows PASS and rewrote
`controls.tsv` and `audit.tsv` byte for byte (SHA-256 prefixes `4eeb3463a795cc81`
and `4bc5bbeba975f086`); `controls_property_2319.tsv` matches the hash recorded in
the third pass (`2d53396e2305a985…`). Fresh greps over `pairreplay.py` and every
planted file returned 0 hits for the forbidden literals (the alphabet size, the
stream length, the target count, the two planted body lengths and the window
widths) and 0 hits for any Eye path, body name or derived table. The tree is
clean and HEAD equals `origin/main`. No Eye file was opened or hashed; no network
request; no statistic about the puzzle.

The continuation asked for further reading up to 110 minutes past 16:05 UTC. This
step's own rule is 0 sources and no reading floor, and its deliverable is a program
plus controls; both are committed and reproduce, and the task states that an early
close is correct at that point. Every place the step permits has been read (the spec
and the two receipts, quoted above), so the step closes here rather than opening
files it forbids. The one command above has not been run and the program remains
**unproven on real data**.

## Fifth pass (17:10–17:30 UTC): frozen-input pins and the stop rule at real targets

The last thing the authorised run depends on besides the bodies is that the two
receipt files are still the frozen ones. `pin_and_stop_2319.py` checks that and the
stop rule, and reads no body file. `pins_2319.tsv`, all eight rows PASS:

| check | expected | observed |
|---|---|---|
| `results/fixsize_2041_20261128/STAGE0.json` blob | `1597835cf11a` (step-2316 manifest row) | `1597835cf11a` |
| `results/windowimply_2013_20261128/STAGE0.json` blob | `a522dcd9e9dc` | `a522dcd9e9dc` |
| body file manifest row | listed, not opened | listed; `git hash-object` never run on it |
| replay with invented labels, exact authorised flags | exit 0 | exit 0 |
| checker on that 246-row table and both real receipts | accepted | exit 0, `TARGET OK` |
| the same table with one row dropped (245) | exit 2 naming both targets | exit 2, `table has 245 rows, target A is 246; table has 245 rows, target B is 246` |
| both receipt files after the two checker runs | byte-identical | SHA-256 unchanged |

So the stop rule is now exercised against the real targets, not only invented ones:
a one-row error is caught by the receipt numbers themselves, and the receipts are
untouched by a failed check. The pins tie the authorised command to the geometry the
step-2316 record froze, so a drifting receipt is a stop before any body is read.

Re-running all six earlier runners at HEAD (`run_planted_2319.py`, `run_shapes_2319.py`,
`run_targets_2319.py`, `run_csv_rehearsal_2319.py`, `run_property_2319.py`,
`receipt_arith_2319.py`) reproduced every table byte for byte — `git status` shows no
change to `controls.tsv`, `audit.tsv`, `controls_property_2319.tsv`,
`controls_extra_2319.tsv`, `controls_targets_2319.tsv`, `controls_csv_2319.tsv` or
`receipt_arith_2319.tsv`. Greps re-run over `pairreplay.py` and `planted/` return 0
hits for 83, 1027/1,027, 246, `ngraham`, `data/raw`, `data/derived`, `messages.json`,
`trigrams`, `East`, `West` and `canonical_stream`. The `__pycache__` and
`generated/` scratch were deleted before this commit; nothing under `generated/` is
referenced by a committed table.

Files added in this pass: `pin_and_stop_2319.py`, `pins_2319.tsv`.

## Sixth pass (17:16–17:24 UTC): the whole step re-run from a fresh session

The continuation for this step arrived after the fifth pass had already closed
the work, so this pass did the one thing left that could change the record:
re-ran every committed runner from a clean checkout and checked the note's own
numbers against the files. Nothing was re-read, no source opened, no Eye file
touched. `reverify_2319.tsv` holds the rows; all PASS.

| runner | expected | observed |
|---|---|---|
| `run_planted_2319.py` | 15 rows PASS | 15 PASS; `controls.tsv`/`audit.tsv` rewritten byte for byte |
| `run_shapes_2319.py` | 17 cases | 17 PASS |
| `run_targets_2319.py` | 6 cases | 6 PASS |
| `run_csv_rehearsal_2319.py` | PASS | PASS |
| `run_property_2319.py` | 160 cases | 160 PASS, 0 fail, table hash `2d53396e2305a985…` |
| `run_mutants_2319.py` | 3 mutants caught | 3 caught; clean table restored |
| `receipt_arith_2319.py` | reading A 246, reading B not | 246 / 213 |
| `pin_and_stop_2319.py` | 8 checks | 8 PASS; receipt blobs `1597835cf11a`, `a522dcd9e9dc` |

The two receipt targets were re-read directly and still print 246 and 246, with
18 windows and 30 removal entries, so the command's two check targets are the
frozen numbers the note quotes. `check_targets_2319.py` contains no 246, 83 or
1027 literal, so it reads both targets rather than asserting them. Fresh greps
over the program and every planted file returned 0 hits for the forbidden
literals and for any Eye path or body name.

One limit is recorded rather than smoothed over: the planted expectations and
the observed-result tables landed in the same commit (`029af2e94`), so git
history cannot by itself show that the answers came first. The `__pycache__`
directories under `results/gather_2319_20261208/` and the ignored `generated/`
scratch were deleted again before this commit; no committed table references
them. Lane state was checked in `~/eyeloop/RESEARCH_STATE.md`: 2319 is
unreviewed and uncredited, lane 2 has no duty until its delta sweep opens on
2026-12-11 05:30 UTC, and this step writes no pending file.

The step closes here. Its own rule is 0 sources and no reading floor, and the
deliverable — the program, the four planted cases with their stated answers,
the one command, and an audit that says plainly what is unproven — is committed,
reproduces on a second machine session, and is **unproven on real data**.

## Seventh pass (17:22–17:30 UTC): blob pins for the record, no commit id

A seventh runner continuation arrived after the sixth pass had closed the work.
Nothing new was read (this step's rule is 0 sources), so the pass only did what
the closeout still lacked: it named the delivered files by blob hash, so the
record survives any rebase that rewrites commit ids. Blob hashes under
`results/gather_2319_20261208/`:

| file | blob |
|---|---|
| `pairreplay.py` | `857261305294f8d4da6fdb62f9f05913a5661f9f` |
| `check_targets_2319.py` | `f7c56f594a59619b1b7d6ca6691384e7cd33b5a9` |
| `run_planted_2319.py` | `8da6e856529332b5a83c4103cc63bae21bce2e2b` |
| `pin_and_stop_2319.py` | `df2aaba6e669bf9eb12c6ede2751e5cccafa1d80` |
| `controls.tsv` | `9b0e921d3c5a134af4310329fb4e017026e7f2c0` |
| `controls_extra_2319.tsv` | `6a37934b77dfaf5a3a492d1184a04212ac619189` |
| `controls_targets_2319.tsv` | `38884d9c2692fd8df8a57109270e748a6cfc2174` |
| `controls_property_2319.tsv` | `b693b7f87de147c1d66b903ed1fa52f9c02959fe` |
| `controls_csv_2319.tsv` | `162a9555b13b74b2540194b0ef5e842bec635ed5` |
| `receipt_arith_2319.tsv` | `b7d45a523bec5deef97cbae3aa23a2ad8b3b9d48` |
| `pins_2319.tsv` | `2750c07311bc78c98e7ce2ebf1a5310103f00f26` |
| `reverify_2319.tsv` | `e4edcf071ea088229f6d8dd114a8f13c660813fa` |
| `audit.tsv` | `8cc98393f8a331688365e683eb39fc8e1ebe7c46` |
| `planted/expected_p1.tsv` | `3acd4d5113d09289a12c6dd3fd00cce03bb8917c` |
| `planted/expected_p2.tsv` | `480524fe791d64e84d568ab477c8f75e30274784` |
| `planted/bodies_p1.tsv` | `8af7c42cb99a545b6191fe2955d40a78f0f9f3ec` |
| `planted/windows_p1.json` | `140f5acec2912069372a3978d3179b80c34e8f54` |
| `planted/removals_p2.json` | `9bfb8fd684b60b4c254ba112b14f10e0670563d7` |
| `planted/bodies_p4.tsv` | `b657f5903d9e15e76f988193efcf14ae05a80a15` |

Each blob was confirmed identical on `origin/main`, so the record names what all
lanes can fetch. `run_planted_2319.py` was re-run once more in this pass: exit 0,
all 15 rows PASS (P1 12, P2 11, P3a/P3b exit 2, P4 0, C1–C8, R0 exit 2, R1 246),
`controls.tsv` and `audit.tsv` unchanged. Fresh greps over `pairreplay.py` and
`planted/` returned 0 hits for the alphabet size, the stream length, 1,027, 246
and the window widths, and 0 hits for `ngraham`, `data/raw`, `data/derived`,
`messages.json`, `trigrams`, `East`, `West` or `canonical_stream`. No Eye file
was opened; no network request; no statistic about the puzzle. The scratch
`generated/` and `__pycache__` directories were deleted before this commit. The
program and checker remain **unproven on real data**; the command above is still
the one unrun command.

## Eighth pass (17:27–17:40 UTC): re-verified and closed again, no new reading

A further continuation arrived at 17:27 UTC, again with a reading instruction
carried over from a reading step. This step's own rule is 0 sources and no
reading floor; the deliverable and its controls are committed, and the note above
already quotes every permitted place (the spec and the two receipts). So the pass
re-verified rather than read: `run_planted_2319.py` exit 0 with all 15 rows PASS
(P1 12/12, P2 11/11 with `(10,13)` absent, P3a and P3b exit 2, P4 0, C1–C8,
R0 exit 2, R1 `surviving_pairs 246`), `pin_and_stop_2319.py` 8 checks PASS with
the receipt blobs still `1597835cf11a` and `a522dcd9e9dc`, and greps over
`pairreplay.py` and `planted/` 0 hits for the forbidden literals, the Eye paths,
the body names and the window-width literals. `controls.tsv` and `audit.tsv`
were rewritten byte for byte, so the delivered blobs in the table above are
unchanged; `generated/` and `__pycache__` were deleted again. No Eye input was
opened, no command was run against real data, and the program remains
**unproven on real data**.
