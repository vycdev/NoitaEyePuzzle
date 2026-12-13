# W588 — Link the maker’s eye aside to the guide’s success message (Codex worker, GPT-6, 2026-12-13 01:26:46–02:41:25 UTC)

## Result

Neither full quotation matched any payload window under the specified sign rule.
All 95,042 placements failed, as did both sets of 999 controls.
The 20 identical four-sign blocks all trace to one shared E1/W1 stretch, and none repeats the E in EYES.
Even allowing multiple signs per letter left no joint fit for the two quotations.
This closes the tested spellings and placements only. The puzzle remains unsolved.

## Test as fixed before running

G2213 F2213-18 and F2213-23 give different speakers in the ESA material.
A = IM NOT SURE WHY THE GAME HAS SO MANY EYES
and B = YOU SHOULD SEE EYES APPEAR WHEN YOU ENTER A CODE CORRECTLY.
The targeted phrase, pattern dictionary and conditional crib searches of
notes/IDEAS.md and data/research-map.json found the facts and I2228-2's
dictionary idea but no joint screen. W117 supplies physical and CSV checks.
This is a conditional compatibility test on published data only.

Use Batch 28 E, C. Rebuild triangles with scripts/corpus.py and reconcile
CSV. Sort the 83 body values, skip marker and 66 head. Payload offset zero
is body clock one. Use natural order E1,W1,E2,W2,E3,W3,E4,W4,E5.
Join uppercase letters within each quote, alternatively first replace
the whole word EYES in both by #. Lowercase every second copy in each
maximal identical run (including across spaces), starting afresh per quote.
Compare first-occurrence codes. Each token must have exactly one rank and
vice versa within the test, including across quotes in a joint placement.
Count separately for each spelling

- all wholly contained A and B windows separately
- all ordered A,B assignments to E and W of the same number, 1–4,
  independently sliding each quote to all legal offsets
- all eight consecutive payload joins with A flush right then B flush left.

Count placements by arm even at overlaps. Verify by direct pairwise
equalities and inequalities, independently testing corresponding EYES
ranks and the cross-quote constraints, and extracting suffix/prefix joins
by slicing the joined stream. Check 24 legal injected placements and 24
binding errors per spelling and layout, including both edges, on synthetic
no-double packets. Require all intended placements accepted and all errors
rejected. Any unresolved check means UNCLEAR for that scope.

Zero hits excludes the corresponding exact template. For the sole statistic
sum all eight counts. Compare with 999 N1 packets (uniform permutation of
each payload independently by rejection including the fixed head adjacency)
and 999 text controls (independently shuffle all other words, fixing EYES at
its word index in each, reuse order for both spellings). Run the same menu.
Use Python Random seeded by big-endian SHA256(W588|arm|replicate), arms
N1, words and plant, zero-based replicates, drawing panels in E order or
quotes A then B. Require both inclusive plus-one upper tails to pass
Holm .05 across two tests and a joint hit for a linkage lead. Individual
fits alone are compatibility. No key, recovery or readability inference.

### Follow-up 1 — all word orders and intermediate EYES spellings

Fixed after the zero primary totals. Test whether the result could change
even under arbitrary rearrangements of the two word multisets, including
moving EYES. Keep C. Use all eight cuts of E|Y|E|S, leaving single letters
literal and mapping each longer block to a distinct reserved token used
only in this word, same cuts in A and B. For each quote and cut, count
distinct word sequences (two YOU copies identical) and all their exact
single hits. Recombine survivors for joint pairs and joins as before,
counting each distinct order/placement once within a cut. This deterministic
extension earns no statistical credit. Use recursive prefix checks with
a second route via exhaustive permutation indexing or a provable upper
bound on token diversity. Require agreement, including legal edge controls
and a broken repeated binding for each quote and cut. Zero closes only
these word orders and spellings.

### Follow-up 2 — keep the wording, relax the sign rule

The diversity bound motivates allowing arbitrarily many ranks per token.
Test only the necessary condition that two equal ranks within the
placement imply the same underlying token. Merge C case flags, retaining
all copies. Use the original order, all eight cuts from Follow-up 1, with
spaces removed or each space one identical token. Scan A and B separately,
same-number pairs and joins. Additionally count linked survivors requiring
identical rank strings for the EYES blocks. No choice or completion of
a key. Independently check all passing and failing windows via direct
pair conflicts and equality-class counts. Quantify robustness by the least
number of positions that would have to be ignored at fixed alignment
(sum over ranks of size minus largest same-token class), including the
minimum on each joint arm. Check by counting other-token occurrences at
each index and taking the smallest per rank, and by brute force erasures
on short controls. Require planted exact and split-token positives and
merged-token negatives. Zero excludes only the specified placement and
format under this relaxation, any survivor is compatibility only.

### Follow-up 3 — variable word boundaries and doubled letters

Fixed while Follow-up 2 was running (first four unspaced masks seen,
no joint hit). Keep both quotes in order and the same eight EYES cuts.
Independently at every word boundary write nothing or one common space
token. At each adjacency of two identical letters in the resulting
stream optionally suppress the later copy (a triple can become one, two
or three). Retain every symbol of EYES itself so it can still be tested
as a shared block. In SEE EYES this allows dropping the second E of SEE
but never the leading E of EYES. One-way rank implications as in
Follow-up 2. Count unique text strings once per mask, all single
survivors, then intersect them for same-number pairs and consecutive
joins, with and without identical EYES rank strings. Replay via independent
text enumeration and equality constraints, with positive and negative
examples at the two edges. No inference from mere compatibility. Zero
closes this finite formatting relaxation even under disjoint homophones.

### Follow-up 4 — arbitrary word order with disjoint homophones

Fixed after Follow-up 3. Combine the two main relaxations. Use the same
eight EYES cuts, original word multisets including movable EYES, letters
only, no suppression. Count distinct orders and offsets satisfying only
equal-rank implies equal token. As in Follow-up 3 require one joint
constraint for both quotes and separately check shared rank spelling
of EYES. Check every window by forward previous-position comparisons
and a reverse search checking independent equalities, verify survivors
directly, and test tiny exhaustive and full-length planted controls.
Zero closes the combination, positives only demonstrate ambiguity in
this expanded control menu. No positive statistical interpretation.

### Follow-up 5 — how informative are the relaxed near misses?

Exploratory calibration of Follow-up 2, fixed after seeing its minima.
Use the full 16 formats, all offsets and assignments again. Count total
single-window compatibilities, take the minimum joint erasures across
all same-number pairs, and take the minimum across all joins. Compare
the first upward and both minima downward against 999 new N1 packets and
999 new word shuffles (same procedures, replicate indices 999–1997).
Report plus-one tails with Holm across the six and two primary tails,
as descriptive checks only. The relaxed statistics were selected after
inspection and cannot promote a lead. Require direct replay of all observed
per-format counts and minima and check representative replicates by
the separate Python erasure formula. This check is about the conditional
crib evidence, not a population test for homophony.

### Follow-up 4 replay — checking the large cross product

While the first mask is still running, add an independent streamed count
of the same menu. Group by window, enumerate B before A, and compare
only rank positions present in both windows after checking local
constraints. Validate exact pair and join counts on tiny packets by
brute force. This changes neither scope nor success rule.

### Follow-up 6 — account for the 20 identical four-rank blocks

Diagnostic only. Using CSV values directly, index every eligible EYES
start in the fixed letter arm. Group identical blocks across opposite
panels of the same number. For each equality check whether positions
one and three agree and whether any other positions coincide. Count
equal-clock cases and those entirely inside the actual common prefix
or within the first 24 body clocks on both panels. Reconcile the 20
with the primary count. Repeat for # to check its 626 equalities.
No signal test or expansion of the placement menu.

## What was run

Run from the root with Python 3.9.6, standard library only, and Apple
Clang 21 for the compiled searches. The first compiler driver reported
a sandbox-denied attempt to create an xcrun cache but produced the binary.
Using the direct compiler with an explicit SDK avoids that warning.
Reproduction commands (the directory for the three executables is ignored)

```sh
mkdir -p generated/work_W588 results/work/W588
export TMPDIR="$PWD/generated/work_W588"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/modules"
for src in permute calibrate join
do
  /Library/Developer/CommandLineTools/usr/bin/clang++ -O3 -std=c++17 \
    -isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk \
    "scripts/work/W588/$src.cpp" -o "$TMPDIR/$src"
done
for name in crib orders relax formatting multiset join calibrate anchors
do
  python3 -B "scripts/work/W588/$name.py"
done
```

All Python scripts live under scripts/work/W588/. Receipts in
results/work/W588/ have matching stems except crib.py writes screen.json.
The latter includes both input SHA256 hashes. Physical reconstruction
via W117's read_eyes and corpus.triangles agreed with CSV, including the
orientations and base-five digits. Payload lengths were
97,101,116,100,135,122,117,118,112 (1,018 cells).
Elapsed seconds including controls, measured separately with overlap
between jobs, were 27.10 for crib, 35.30 for orders, 149.86 for relax
and 27.60 for formatting. Coordinates in receipts count panels and
payload offsets from zero. The primary control stream uses replicate
96 times spelling index plus 24 times layout index plus trial 0–23.

## Results

### Fixed C menu

| Spelling | A windows | B windows | Ordered pair placements | Joins | Full hits in any arm |
|---|---:|---:|---:|---:|---:|
| Letters | 739 | 595 | 44,334 | 8 | 0 |
| Reserved sign | 766 | 622 | 47,970 | 8 | 0 |

All 95,042 arm placements failed. The complete search also gave zero
on every N1 and text replicate (both upper tails 1). All 192 positive
placements passed and all 192 forced mistakes failed at their intended
locations. Joint errors preserved the local partitions. First-occurrence
codes and explicit pair comparisons agreed. No text was decoded or
selected to read. The flagged letter streams were

```
IMNOTSUREWHYTHEGAMEHASsOMANYEYES
YOUSHOULDSEeEYESAPpEARWHENYOUENTERACODECORrECTLY
```

The SS crosses HAS and SO. SEE followed by EYES gives EeE, so the two
occurrences of EYES are identically flagged. In the reserved arm only
the four EYES letters become #. At corresponding word positions, 20
pairs had identical four-rank strings, but zero satisfied the E-Y-E-S
partition. In the reserved arm 626 pairs had equal signs. Neither arm
had any aligned word match across the eight joins. These are counts
of placements, not independent observations. Direct eight-position
(or two-position) comparisons agreed with block counting.

### Follow-up 1

A repeated token cannot introduce a fresh rank under C. Even an
arbitrary word order can add a flagged token only for a double inside
a word or for a letter ending one word and starting another. Counting
every such possibility at once gives a conservative upper bound.

| EYES blocks | A length | A token ceiling / least distinct ranks | B length | B token ceiling / least distinct ranks |
|---|---:|---:|---:|---:|
| EYES as one | 29 | 18 / 20 | 45 | 21 / 30 |
| E + YES | 30 | 19 / 21 | 46 | 21 / 30 |
| EY + ES | 30 | 19 / 21 | 46 | 22 / 30 |
| E + Y + ES | 31 | 19 / 21 | 47 | 21 / 31 |
| EYE + S | 30 | 18 / 21 | 46 | 22 / 30 |
| E + YE + S | 31 | 19 / 21 | 47 | 21 / 31 |
| EY + E + S | 31 | 18 / 21 | 47 | 22 / 31 |
| E + Y + E + S | 32 | 18 / 22 | 48 | 21 / 31 |

Thus no placement can work, even individually. Independent prefix
search agreed. The bound closed every window before a reverse search
was needed on the real data. Forward and reverse searches agreed on
16 planted and 16 corrupted exact-length windows. The order counts
are 10! and 11!/2 because YOU occurs twice, covering 21,845,376,000
and 97,157,491,200 order/window combinations by pruning.

### Follow-up 2

| Formats | Fewest fixed positions to ignore in A | B | Pair | Join |
|---|---:|---:|---:|---:|
| Letters only | 0 | 5 | 15 | 21 |
| One reserved sign, no spaces | 0 | 4 | 13 | 17 |
| Best across all eight with spaces | 1 | 7 | 21 | 28 |

These are separate minima, with no repositioning after erasure.
Across 11,392 A windows, 9,016 B windows, 651,376 pair placements and
128 joins, only A had any exact one-way compatibility. E3 offset 46
passed five unspaced masks (including plain letters), W3 offset 37
only the single reserved sign. No shared-word linkage survives.
For each rank, retaining more than its largest token class forces a
conflict, and retaining that many is possible independently. The
conflict graph replay agreed for every placement. Exhaustion of
3^5 × 2^5 short pairs and 48 positive / 48 corrupted controls passed.

### Follow-up 3

Two enumerations of 6,144 A and 65,536 B strings across cuts agreed.
The previous-occurrence and bit-set scans found 928 A compatibilities
in 4,402,176 windows, many at repeated coordinates, and zero B
compatibilities in 37,814,272 windows. Thus no pair or join reached the
cross check. Both shortest and longest forms passed planted edge tests
and rejected their corrupted copies (64 of each).

### Follow-up 4

The direct search (permute.cpp via multiset.py, 3,996.42 seconds)
compared forward and backward permutation lists on every window.
It checked 24 tiny multisets on random and planted windows, 16 full
positive and 16 negative placements, and eight cross-only errors with
their positive counterparts. Every survivor was verified directly.
All 80 local counts, coordinate counts and joint-stage counts matched
the independent replay. In join.json each row gives A hits and occupied
offsets, B hits and occupied offsets, then local, joint and shared-word
counts for pairs followed by the same three for joins. The rows follow
the table order. A small timing probe of the comparison loop used the
first eight panels only and supplied no additional evidence.

The window-grouped replay (join.cpp via join.py, 172.15 seconds) compared
the first occurrence of each shared rank on both legs. It agreed with
brute force on 24 small packets including planted pairs and joins. The
following counts include different word orders at the same coordinates.

| EYES blocks | A locally compatible | B locally compatible | Same-number combinations passing both local tests | Joint |
|---|---:|---:|---:|---:|
| EYES as one | 3,499,193 | 53 | 46,180,766 | 0 |
| E + YES | 2,357,090 | 41 | 22,568,431 | 0 |
| EY + ES | 1,978,963 | 13 | 5,213,540 | 0 |
| E + Y + ES | 1,229,056 | 6 | 701,496 | 0 |
| EYE + S | 2,259,315 | 22 | 10,461,627 | 0 |
| E + YE + S | 1,261,098 | 10 | 1,686,402 | 0 |
| EY + E + S | 1,275,306 | 10 | 1,692,348 | 0 |
| E + Y + E + S | 720,599 | 12 | 751,155 | 0 |
| Total | 14,580,620 | 167 | 89,255,765 | 0 |

No join passed even the two local tests. No shared-spelling solution is
possible when the weaker joint constraint already fails.

### Follow-up 5

The 16-format replay (calibrate.cpp via calibrate.py, 188.03 seconds)
reproduced every observed single count and all four minima per format.
Eight replicate/format comparisons also matched the direct Python
calculation. For a common rank, merging the two groups costs the sum
of their two separate maximum token counts minus the merged maximum.
This cannot be negative, so a running cost at the current minimum can
stop without affecting that minimum.

| Statistic | Observed | N1 tail | Word tail |
|---|---:|---:|---:|
| Total local hits, upper | 6 | .780 | .355 |
| Minimum pair erasures, lower | 13 | .912 | .985 |
| Minimum join erasures, lower | 17 | .221 | .087 |

The smallest Holm-adjusted value across eight comparisons was .696.
No unusual proximity emerged under either control.

### Follow-up 6

The CSV replay (anchors.py, 0.08 seconds) puts all 20 four-rank matches
inside one E1/W1 shared stretch at body clocks [36,49). Starts 36–45
each occur twice because the two quotes can trade panels. None has the
first rank repeated in third place. Start 41 repeats the first in fourth
place in both assignments. Of 626 one-sign equalities, 38 were at equal
clocks. Neither spelling could fall entirely inside the initial common
prefix because A's EYES starts no earlier than clock 29 and the four
common prefixes have lengths 24, 2, 5 and 20.

## Limits

These tests concern published glyph equality patterns and two stipulated
ESA quotations from separate speakers. Nothing establishes that either
speaker supplied text for Noita. A zero is decisive for a literal
constraint even when all shuffled controls fail too. In that case the
test cannot distinguish the proposed wording from ordinary controls.
The disjoint-homophone extension assumes each rank always means a
single token within a placement. Word permutation and optional spacing
were separate relaxations. Changing rank meanings over time, missing
content, other wordings and different panel framing remain open.
The planted placements check the code and no-double boundaries, without
fixing empirical frequencies. No keys were fitted, no owner recovery
gate was attempted, and no readable passage was obtained.

## Next

No further search proposed for these quotations. Another rearrangement
under C cannot escape the distinct-token bound. A different sign rule
or wording would need its own evidence.

WORK_SUMMARY id=W588 verdict=NOTHING readable=no gate=none eye_data=yes minutes=75
