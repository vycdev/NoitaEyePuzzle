# The 246-pair replay, proved on invented bodies

Step 2319, 2026-12-08. Tool only: **0 sources, 0 information items, 0 ideas**.
Start 16:05:38 UTC. This is a build-and-record step: no reading floor, no fit, no
Eye file opened, no count taken on any Eye-derived file. The only real inputs
read are the two frozen receipts named by `results/gather_2316_20261208/pairs_build_spec.md`
and their printed targets (`unique_pairs` 246, `unique_aligned_pairs` 246), which
are quoted here exactly as they stand.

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
`results/windowimply_2013_20261128/STAGE0.json`. The CSV loader takes the body id
from the first column, the name from the second and the values from the third
onwards, matching the loader already used by `scripts/corpus.py`; it drops only
trailing empty cells and refuses an interior empty cell. If either number differs,
the run stops and touches no receipt, protocol or stream. No synthetic body file
is substituted into this command; the rehearsal below used invented labels only
to exercise the geometry path and is not the authorised run.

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
2 receipt-geometry rehearsals with invented labels, 0 network requests, 0
statistics about the puzzle. All writes are repository-local; the runner writes
run outputs under the ignored `results/gather_2319_20261208/generated/` area,
which was deleted after the run.
