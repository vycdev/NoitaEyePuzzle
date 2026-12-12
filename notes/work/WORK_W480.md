# W480 — Check the shared openings for a divided alphabet inscription (Codex worker, GPT-6, 2026-12-12 01:12:05–2026-12-12 01:24:28 UTC)

## Result

E1, W1 and E2 share 24 body cells. Four labels repeat there, and every tested 12+12 interleave also repeats a label.
The longest ordered head has three cells. The longest ordered interleave has five, a result reached or beaten in 1,013 of 1,999 common relabellings.
Even distinguishing up and down triangles leaves a direct digit-order contradiction for the one surviving alternating pair.
This closes the stated visible alphabet test. It gives no evidence that the head is a phrase and says nothing about a series hidden by a changing cipher.

## Test as fixed before running

I2284-4 in notes/gather/GATHER_2284.md and notes/IDEAS.md suggests successive letters or alternate letters like B D F H. WORK_W452 treats E1/W1/E2 as sharing 24 cells and examines later agreement and fork entropy. Targeted searches of the idea ledger and research map for divided/half alphabets, ordered openings, interleaved branches and alphabet runs found no equivalent trial. Membership and length are exposed, not held out. Reconstruct them from scratch.

Use canonical messages.json, natural order, remove raw index 0 only. Build every branching trie node, including nested branches. For each node test its entire common prefix starting at body 0 and 1 (skip initial 66). Need at least 12 cells, all distinct and ordered through the end. Also interleave the next 12 cells starting at each fork clock from each unordered pair of children in both orders. Begin with the first natural panel per child. Require all 24 distinct and ordered and the same test to pass for every cross-child choice. Head trim never shifts the fork. Repeated canonical labels violate distinctness even across orientations.

Charts are canonical 0–82 and the dense rank of the three pupil digits sorted by physical x2 left to right, among the 83 legal values for that triangle orientation. Thus abc gives acb up and bca down. Both ascending and descending, each strict, exact step one and exact step two separately, no wrap. Record first failing cell, counting the valid leading cells up to it. Score the maximum over nodes, starts or ordered pairs, both charts, signs and three rules, taking minimum length over sibling choices first. Include even short heads for the length statistic. Also record first-panel-only maximum as a diagnostic.

Require a full hit and upper inclusive plus-one p ≤ .05 for the menu maximum against 1,999 common uniform permutations of 0–82 (NumPy default_rng seed 20261203480, successive permutation(83), same substitution everywhere before both charts). Hold all coordinates, trims and copies fixed. Otherwise negative for these visible orders only. Replay all scores using CSV, pairwise longest common prefixes, inversion and tie counts and endpoint spans/exact progressions. Plant complete and alternating alphabets and a single transposition in each, check strict and step rules and sibling veto. Failed checks leave results unclear. No key inference or language trial.

### Follow-up 1 — the literal length of the Volken example and possible margins

Fixed after the primary maximum of five. F2284-46 actually gives ABCDEFGH split into four per side. Test windows of eight anywhere inside a shared head, and take four from each side starting at a common offset 0–8 in the original twelve. Test either strip reversed independently and either first, requiring replication as above. Also test the surviving lone half as an exact ±2 run of four, all offsets and all panels of each child. Count nominal settings even if windows coincide. Use numeric, dense physical and actual physical base-5 triples 0–124. For physical sequences define identity by the visible digit tuple itself, so a canonical repeat may now separate. Full eight must be strictly ordered, with exact ±1 and ±2 recorded separately. A lone half is weak and cannot establish a divided pair.

Use three binary endpoints (any replicated strict eight, any replicated exact unit or double step eight, any replicated lone half). Compare each to 1,999 fresh common permutations, then 1,999 permutations fixing 66 and 5, the two shared opening values, shuffling the remaining labels within body frequency bins 1–9,10–14,15+. Use consecutive draws from default_rng(20261203481), bins low to high, values ascending before shuffling. Require a hit and both inclusive plus-one tails ≤ .05/3 for an unusual endpoint. Protect against low resolution by reporting null hits even when no eye hits. Replay with direct tuple comparisons, endpoint differences and all-pair inversions. Plant each form including reversed strip and sibling vetoes. Diagnostic only, no regrading.

### Follow-up 2 — chart-independent obstruction and damage tolerance

Fixed after primary screen. For each eligible 12-cell leading head, entire eligible head and full interleave, record all repeat offsets under (i) canonical label, (ii) physical tuple, (iii) finest identity (orientation, canonical label). Count how many of the 72 ordered cross-panel choices and 22 ordered groups fail distinctness alone. Any collision in (iii) rules out every deterministic order on these symbols even allowing a different reading by orientation. For (i) and (ii), compute the minimum number of deletions required for distinctness and for strict order (length minus longest strictly increasing or decreasing subsequence). For (iii) report distinctness bound only. Require zero for a perfect series, ≤1 for compatibility with one bad cell. Check the deletion costs by independent dynamic programming and patience sorting, and repeat positions by a pair scan. Test exact one-transposition repair by enumeration plus comparison with sorted order. These are deterministic necessary conditions, no new statistical claim.

### Follow-up 3 — can triangle orientation rescue a written order?

Fixed after only W1/E2 at 24 survived the finest full-fork collision check. Test necessary conditions for all surviving full strips and 12-cell leading heads (including the trimmed ones). Even with arbitrary merging of up and down ranks, each orientation subsequence must itself be ordered. For each, allow an independent permutation of the five digit values at each of three coordinates. Test all 120³ local orders per orientation for compatibility with any strictly coordinatewise increasing score, including all positive positional weights and lexicographic orders. A later triple weakly smaller in every coordinate, with at least one strict inequality, contradicts order. A tie also fails. Descending order is covered by reversing all digit priorities. Separately count viable lexicographic priorities for all six slot sequences and arbitrary per-slot digit orders. Verify zero counts with short subsets of pair constraints, cross-check with a second implementation. Test generated perfect series and a conflicting cycle. No attempt to estimate a decoder or significance from a surviving priority. A positive compatibility count only limits the scope of the obstruction.

### Follow-up 4 — reversed and uneven cuts

F2284-10 and -37 motivate reading the second strip backwards. Retain the same full 12+12 cells. Reordering cannot cure a duplicate. On each finest-identity survivor, test both relative directions, first either, and relax alternation all the way to any shuffle preserving order on each strip. Global reversal is equivalent to reversing all priorities. Check for local digit conflicts and lexicographic obstructions as above. For arbitrary merges, first count slots and digit orders consistent with all comparisons within each strip and orientation. If any survive for both orientations, require acyclicity of their union with the strip chains (one topological ordering gives a compatible merge). For the coordinatewise relaxation report only necessary within-strip counts if not settled by local conflicts. Independently test merge feasibility for lexicographic orders by enumeration of all order-preserving interleavings if within-strip checks pass, or verify zero with a conflicting digit comparison for every priority. Test perfect, reversed and deliberately uneven controls. A surviving possibility means the previous obstruction cannot be extended to that case, with no evidence credit.

### Follow-up 5 — settle the remaining arbitrary-merge relaxation

The free merge test left nonzero local coordinatewise counts for both orientations. Decide existence exactly by projecting all shuffles onto the two orientation subsequences. For each projection intersect the local order sets enforcing all earlier/later comparisons. Keep a full merge iff both projections survive. This is sufficient because each strict extension on the observed triples extends to the full product order by a topological sort, and orientation orders may merge arbitrarily. For each relative direction count compatible merges and their minimum number of adjacent same-strip pairs (zero means alternating). Check by a second route, combining locally viable sequences as chains with the original strips and counting their linear extensions on a 13×13 grid. Validate counts on small plants by brute force. No inference of a cipher or score for the eyes.

### Follow-up 6 — rank relabelling and physical-chart sensitivity

The primary null permuted canonical labels before rendering, which can change physical ties. Check the other convention by applying one common permutation *after* dense ranking in each chart. Use the same 1,999 permutations for paired comparisons. Cross two identity conventions (require distinct canonical labels too, or just strict chart ranks) with both nulls. Score the same replicated maximum and summarize heads and forks separately as diagnostics. Also compare physical raw base-5 values with dense step lengths on the observed data. For controls check alternating up/down glyphs with constant physical steps but a gap in dense ranks or vice versa, and a canonical repeat that is not a physical repeat. Include a calibration of the full-hit requirement by the bound 2/n! for any fixed n distinct chart cells increasing or decreasing after a uniform rank permutation, unioned over all eligible leading heads and first-child interleaves. Replay the post-chart statistic by a direct early-stop scan. No change to the original test.

### Follow-up 7 — displaced starts, reversed reading and wraparound

Final boundary check. A series might begin under a heading, break at the end of the alphabet, or be offset differently on two copies. Scan all 12-cell windows inside each maximal common prefix and all independent pairs of 12-cell windows in the first 24 cells at each fork (offset 0–12). Use both strip directions independently, both lead choices and the two primary charts, identity by chart rank. Check forward and reverse circular strict order, step 1 and step 2 on 83 ranks. A strict circular series has total forward modular distance <83, every distance positive. Test all siblings as before. Record a 12-cell solitary ordered half separately. No full circular hit implies no corresponding linear hit. For any full hit require both sets of 1,999 pre- and post-chart nulls from Follow-up 6 to give a plus-one tail ≤.05 for any hit anywhere including lone strips. No new promotion. Prune a pair only if a strip alone cannot be circularly ordered. Replay losslessly by cyclic descents, including the closing edge, and check a synthesis with displaced reversed halves, a wrap, transposition and duplicate. Stop here because this includes every contiguous full-length alignment in a head or within a further head-length of a fork. Searching interiors beyond the opening, fitting a hidden alphabet or testing a language would change the question.

## What was run

From the repository root, use `~/eyeloop/venv/bin/python -B scripts/work/W480/NAME.py` with OPENBLAS_NUM_THREADS=1. The shell's system Python lacked NumPy. No installation. Receipts in `results/work/W480/` share the script stems. Elapsed script seconds exclude interpreter startup. The final replay prints its checks.

| Script | Scope | Seconds |
|---|---|---:|
| screen | 32 windows × 12 tests, 82 rows including siblings, 2,000 inputs including identity | 3.37 |
| short | 824 × 18 plus 117 × 6 settings, 3,999 inputs | 47.41 |
| damage | 8 head spans and 72 ordered panel pairs | 0.25 |
| order | 4 distinct oriented windows, two subsequences each | 1.83 |
| cuts | 2 relative directions × 3 merge conditions × 2 orientations | 4.24 |
| merge | 2 × 2,704,156 shuffles | 40.77 |
| sensitivity | 2 permutation conventions × 2 identity conventions on primary menu | 2.23 |
| margins | 15,063 windows × 12 tests, 3,999 inputs | 6.13 |
| verify | CSV-only unpruned alignment check | 0.86 |

The primary synthetic check initially expected the same break for strict and exact order after swapping offsets 6 and 7. Exact step fails at 6, strict at 7. Corrected that assertion before opening the data. A length-one trimmed head also required a base case before the first full run. No score, cutoff or menu changed. In all 2 charts × 2 directions × 2 steps, full heads and divided plants passed, the swap broke both, and damaging only a nonrepresentative sibling vetoed a perfect representative. All adjacent comparisons matched all-pairs inversion and exact-distance replay over 1,968,000 rule scores. CSV pairwise longest common prefixes reproduced the physical-row trie and every tested sequence.

## Results

### Branches reconstructed from the nine body sequences

The number in front of each child is the label at the fork, excluded from its shared head. Each unordered panel pair separates exactly once.

| Body clock | Children |
|---:|---|
| 2 | 48 E1/W1/E2 · 49 W2/E3/W3/E4/W4/E5 |
| 5 | 69 W2 · 2 E3/E4/W4/E5 · 23 W3 |
| 9 | 78 E3 · 2 E4/W4/E5 |
| 20 | 77 E4 · 60 W4 · 33 E5 |
| 24 | 80 E1 · 29 W1 · 69 E2 |

For the 24-cell head the repeated labels and zero-based body clocks are 66 (0,11), 62 (3,12), 29 (6,20) and 13 (4,21). Skipping 66 still leaves a repeat by the twelfth retained cell. At depth 20 they are 2 (5,9) and 5 (1,18). Depths 2, 5 and 9 are too short.

All heads start 66,5. Ascending breaks at offset 1 and descending at 2 if present, in both charts. After skipping 66, the depth-2 head ends after one cell. Every other trimmed head starts 5,48,62,13 or 5,49,75,54. Numeric ascending breaks at retained offset 3, physical ascending at 2 (1,78,62 or 1,81,75), descending at 1. No head has an initial step of magnitude one or two.

### Exact interleave breaks

Entries are zero-based offsets of the first invalid cell, equivalently leading valid lengths. Each order column gives increasing/decreasing. Last column is the earliest canonical repeat, irrespective of order. Panel names stand for the corresponding child groups, with the worst sibling choice for each test. The complete first-panel and sibling sequences and six lengths per chart are in `screen.json`.

| Fork | Lead then other | Numeric | Physical | Repeat |
|---:|---|---:|---:|---:|
| 2 | E1-W2 | 4/1 | 2/1 | 6 |
| 2 | W2-E1 | 1/2 | 1/5 | 7 |
| 5 | W2-E3 | 1/2 | 1/2 | 9 |
| 5 | W2-W3 | 1/2 | 1/2 | 12 |
| 5 | E3-W2 | 2/1 | 2/1 | 8 |
| 5 | E3-W3 | 4/1 | 4/1 | 8 |
| 5 | W3-W2 | 3/1 | 3/1 | 13 |
| 5 | W3-E3 | 1/2 | 1/2 | 9 |
| 9 | E3-E4 | 1/2 | 1/2 | 12 |
| 9 | E4-E3 | 2/1 | 2/1 | 13 |
| 20 | E4-W4 | 1/4 | 3/1 | 7 |
| 20 | E4-E5 | 1/2 | 3/1 | 7 |
| 20 | W4-E4 | 2/1 | 1/3 | 7 |
| 20 | W4-E5 | 1/3 | 1/3 | 3 |
| 20 | E5-E4 | 2/1 | 1/3 | 6 |
| 20 | E5-W4 | 2/1 | 2/1 | 3 |
| 24 | E1-W1 | 1/2 | 1/2 | 9 |
| 24 | E1-E2 | 1/2 | 3/1 | 13 |
| 24 | W1-E1 | 2/1 | 2/1 | 9 |
| 24 | W1-E2 | 2/1 | 2/1 | 6 |
| 24 | E2-E1 | 2/1 | 1/2 | 12 |
| 24 | E2-W1 | 1/2 | 1/2 | 7 |

Only the numeric 48,49 and 49,48 starts at fork 2 sustain an exact unit step, both breaking at 2. All other exact tests break at 1. The longest strict sequence is the descending physical W2/E1 interleave at 2, ranks **81,78,75,62,18** then 47. The first failing cell is E1 body clock 4. All 18 sibling choices reproduce that break.

The replicated null maximum counts at lengths 3 through 9 are 41,945,782,197,32,1,1 respectively. The inclusive plus-one tail is **1,014/2,000 = .507**. Representatives alone give the same tail, with one null maximum rising from 6 to 7. Exact step tests are nested within strict order. No full hit and no significant maximum.

### Follow-up findings

1. **Short historical example.** No strict eight, exact eight or lone step-two four in 15,534 nominal settings. In that order the null counts were 40/0/1 unrestricted and 39/0/2 conditional (24,36,21 movable labels per bin), each out of 1,999. All three observed binary endpoints are zero, hence their upper tails are one. The zeros for exact eights give limited empirical resolution. All 3,763,059 window/draw combinations passed inversion, span and parity replay. Synthetic runs passed both step sizes, both signs, four strip orientations and a wrong sibling.
2. **Damage.** Every ordered panel pair fails both canonical and physical-tuple distinctness, including both orders of all 11 child pairs. The 12-cell leading heads require at least six deletions for strict order even taking the better chart and direction. Entire depth-20 heads require 13 or 12 deletions (untrimmed or trimmed), depth-24 heads 15 or 14. Even the best individual 24-cell fork requires 14. With one common direction per group the best worst-sibling cost is 16 numeric or 15 physical. No single swap suffices. Distinctness and order are different obstacles.
3. **Orientation.** Even giving each orientation a separate alphabet, clocks 5 and 9 at depth 20 and 6 and 20 at depth 24 still repeat. Among just the leading 12, depth 24 survives this repeat check at both starts. Its untrimmed down subsequence admits no lexicographic priority. Its trimmed leading 12 do allow separate orientation-specific lexicographic priorities with a free merge, outside the two public charts. Of 72 ordered fork choices only W1/E2 and E2/W1 survive oriented distinctness. In both, down triples 69 before 54 (234 before 204 in base five) require middle digit 3 before 0. But 25 before 40 (100 before 130) require 0 before 3. This two-comparison certificate defeats even arbitrary coordinatewise increasing scores with independently ordered digits. Dense enumeration and bitset intersections agreed on all 1,728,000 orders per subsequence. The zero cases replayed on just their conflicting comparisons.
4. **Reversed reading.** Reversing E2 still gives zero compatible down orders for both leads. With any uneven merge, both relative readings give zero lexicographic orders for each orientation even using only comparisons internal to the strips. The six slot orders each have an explicit digit cycle in `cuts.json`. Thus the lexicographic acyclicity step was unnecessary. Perfect, reversed and uneven controls passed.
5. **How far the obstruction extends.** Relaxing lexicographic order to coordinatewise monotonicity and allowing arbitrary merges together does admit 428,311/2,704,156 shuffles in forward reading and 151,637 with E2 reversed. At least four or five adjacent same-strip pairs respectively are necessary, versus zero for an alternating cut. Binary shuffle enumeration and grid counts agree in every bin. The small distinct control allows six merges, duplicate and contradictory controls zero. These flexible arrangements are compatibility counts only.
6. **Relabelling.** Permuting ranks after chart construction gives 1,011/2,000 = .5055 for the same maximum. Dropping canonical distinctness in the physical chart changes neither tail. Raw physical base-five steps and dense steps both stop at one on these observations, though the mixed-orientation plant distinguishes them. The canonical-repeat control also distinguished the identity rules. For the post-chart null even the loose union bound for any full hit is 4(4/12! + 22/24!) = 3.34 × 10⁻⁸, since each distinct first-panel window has two monotonic orders per chart. This is a design bound, not an observed significance.
7. **Margins.** Zero circular hits among 22 heads, 169 lone strips and 14,872 pair alignments. Both null batches also gave zero, so these simulations cannot estimate a small positive hit rate. The strip filter pruned every pair. An unpruned CSV replay rotated to the least rank and checked all 97,344 ordered panel-pair/chart alignments (72 × 13² × 4 × 2), with no hits. Wrap, duplicate, transposition and reversed controls passed, including 36 offset/direction combinations checked without pruning.

## Limits

The negative applies to visible ordered inscriptions in the specified frames. A fixed bijective renaming cannot remove a canonical repeat. Context-dependent signs, hidden text, fragments outside these windows and arbitrary nonmonotone orders remain unresolved. The digit-order contradiction assumes a consistent priority per coordinate within each orientation. The shuffles preserve copies, so they measure order conditional on the observed repeats. No plaintext was selected or read, no unknown key was fitted and no recovery gate was run.

## Next

None within W480. The exact collisions, orientation certificate, shorter historical length and full opening-margin scan exhaust the useful variants of this prediction. Extending to unrelated body windows would leave the shared-opening question. Stopped early on that basis.

WORK_SUMMARY id=W480 verdict=NOTHING readable=no gate=none eye_data=yes minutes=12
