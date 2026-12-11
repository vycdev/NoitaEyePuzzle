# W462 — Decide how numbering affects the 83-label inventory (Codex worker, GPT-6, 2026-12-11 21:59:51–22:15:23 UTC)

## Result

Each raw orientation already contains 83 distinct triples. Matching their vertex orders gives 83 pooled labels in six ways. Only the canonical order gives an interval with the published digits.
East 1’s 27th triangle breaks the tie by maximum. The losing chart produces 87 labels, nine gaps and 14 adjacent doubles in both frames.
All six minimum-size orders preserve the same equality patterns. The other 30 lose all 18 published window matches.
The conclusion depends on the allowed numbering. A West 2 exception survives the windows but breaks the shared openings.
This settles a representation question. The intended cipher alphabet and plaintext remain unknown.

## Test as fixed before running

Frozen before opening the two derived inputs. W462 only, in worker 3's checkout.
Use data/derived/messages.json and trigrams.csv in natural order, preserving physical
membership, serial order and orientation. Raw includes all 1,036 triangles. Body
drops only index zero on each panel, leaving 1,027. Count adjacent equalities
across row pairs but never across panels. No cipher or recovery test.

- Reference is the complete finite menu. Number pupils by a common permutation
  of 01234 (entry i is the new digit of old i). Independently permute the
  clockwise vertices of each orientation (123 means the order in data/README.md).
  Read most significant first. For all 120 × 6 × 6 charts, record minimum
  attainable maximum, its ties and also count maxima ≤82 at every raw East 1
  prefix. Test the F2291-21 prediction of two at 26, 312 vs 321 (82 vs 86)
  at 27 with a unique minimizer and next maximum 83. Distinguish the two
  criteria if necessary. Replay both charts on all panels in both frames.
- Census all 36 identity-digit orders for union size, extremes, internal holes,
  orientation intersection and doubles in both frames. Count exactly 83, any
  interval and exactly 0..82 separately. Reproduce the six-fit claim only as
  a proxy via largest intersection and separately least total variation between
  normalized orientation histograms. CodeWarrior0 (data/raw/codewarrior_analytical.txt
  lines 34–64, F2205-37, F2245-38) supplies no precise statistic.
  Report uniqueness only for singleton winner sets. A count change between
  tied charts refutes stability at that join. A gap without change separates
  count from contiguity. Multiple interval orders refute interval uniqueness.
- Require exact CSV agreement with JSON and independent row geometry, ordered
  coordinates, every packed value and both orientation supports. A physical
  toy with distinct vertices must switch 312 to 321 when the last two are
  exchanged and leave the other orientation alone. Disagreement blocks inference.
- SITTING7_2317 T3/T4 and GATHER_2291 document earlier prefix work
  (S2291-33). I2304-4 in notes/IDEAS.md leaves the census unrun. Targeted
  searches there and in data/research-map.json found no paired census.
  1740-G2S concerns per-coordinate copy maps. New comparison joins prefix
  rivals to both full frames and separates the fit, size and range tests.
  GATHER_2226 F2226-6 through -8 gives inconsistent direction instructions
  and no complete corner schedule. Leave Luc's withdrawn 0..84 traversal
  UNCLEAR unless fully specified. Do not substitute ComfyFish's regrouping.
  All claims are exposed. No new blind prediction, significance or design
  inference from fractions of charts.

### Follow-up 1 — shared versus orientation-specific digits

The 36 orders give six minimum-size ties but only one interval. Extend the
full census to all 4,320 common-digit charts, then to all (120 × 6)²
independent orientation charts, including the W011 control (Part 18's
125/41 union/intersection). Count 83, any interval by endpoints, 0..82,
0..84, and joint survival with no doubles for raw and body. Compare
chart counts to distinct partitions of positions by equality. Two readings
with the same partition cannot be distinguished by equality patterns,
including isomorphs in fixed serial order. A noncanonical partition meeting
both 0..82 and no doubles would defeat that joint criterion. Independently
check the primary files by row weave and direct sequence scans. For the
extended menu check relative permutations against explicit pair intersections
and cross-orientation adjacency. No assumed random distribution.

### Follow-up 2 — can adjacency choose the relative chart unaided?

Follow-up 1 found only one clean equality partition even with separate digit
numberings. Check this by directly replaying all 720 relative actions on
sequences with the up chart fixed. Pin all independent 0..84 and all
shared interval examples by a second set-based scan and give doubles.
These are chart controls, never reconstructions of Luc. Test whether no
doubles by itself forces that partition on every leave-one-panel-out set,
which smallest panel subsets suffice, and how many individual edges
separate the nearest competitors. Use all 511 nonempty subsets and both
frames. Report the exact subset census, no extrapolation.

Control for whether this alignment is simply a consequence of sample
density once canonical doubles have been forbidden. Generate 256
independent seeded controls per frame by shuffling each panel within
orientation uniformly, rejecting each panel until it has no canonical
doubles. Preserve panel sizes, values, orientation supports and order of
orientations. Use seed 46202, Python random, raw then body. Count clean
relative actions and the minimum number of doubles over the 719 wrong
actions. This is a conditional sensitivity check with a known answer
inserted, no discovery test or significance claim. Replay the first
control of each frame directly. Report any difference descriptively.

### Follow-up 3 — break the common pupil convention at each corner

GATHER_2291 already reports 432 equally compact per-corner names. Test
whether *different* such names on the two orientations survive the count
and the adjacency constraint jointly. Allow each side all 6 × 120³
permutations of places with independent pupil permutations per place.
Normalize by the inverse of the down map, a common relabelling, to test
all 10,368,000 relative actions of up. For both frames count those with
no doubles, those giving exactly 83, and those satisfying both. Compute
the number of absolute pairs giving 0..82 with and without doubles.
A surviving nonidentity matching on observed types defeats the joint
alignment criterion. Use the complete family as reference. Verify with a
separate implementation of the clean set, a structural count of the
83-support subgroup, and direct sequence scans for every compact case.
Report exact nearest wrong compact cases by doubles, including a witness.

### Follow-up 4 — test gap-freeness without assuming 83

The corner test leaves thousands of clean relative actions. Does *any*
interval with no doubles imply 83 in this larger class? For each frame,
use every clean relative support from Follow-up 3. Count all common
post-compositions mapping it to each of the 946 intervals of length
83–125 in 0..124 (sum of 1..43). These account for every clean absolute
pair in (6 × 120³)². Grade 0..84 and all zero-based intervals separately.
Record a replayable example for each attainable size. Any clean larger
interval refutes sufficiency of contiguity for that class. Verify by a
second orbit count for zero-based intervals, direct scans of witnesses,
and checks on known 0..82 and on a smaller exhaustive synthetic cube.
This is a numbering comparison with fixed position order throughout.

### Follow-up 5 — the docket's isomorph criterion

The unique 84-label clean relative action exchanges 2 and 3 only at
the last up corner. Test it and all clean relative actions from Follow-up
3 against the 18 exposed body windows (only the windows and lengths in
results/coreskel3_1225_20261109/SKELETON1225.json, cited in EYE_FACTS
7). Require exactly the same equality partition between the two spans
of every pair under the candidate, including non-ties. Also record
whether each original tie pattern itself stays fixed. Test both frames
with unchanged body coordinates. Cross-check via first occurrence
coding and bijective mapping, plus a common permutation positive control
and a broken tie negative. Count raw and body survivors by size.
Report a concrete failure or alternative. Also check the 36 original
orders with no adjacency filter. These windows were chosen on the
canonical reading, so the comparison is conditional and cannot establish
intent. Do not select new windows or infer plaintext.

### Follow-up 6 — isolate the fixed-window condition

Remove both size and no-double requirements. Evaluate the 18 same
coordinates on all 10,368,000 relative actions by exact Boolean masks
for every within-span pair comparison. Cross-check all survivors by
direct sequence patterns and reproduce the previous clean histograms
independently. Count exactly how many actions pass all 18 and all but
each single clause, their sizes and whether they preserve the original
patterns. Find the smallest subset giving the same intersection as all
18 and its multiplicity. Distinguish the relative action from the common
post-composition, which these tests cannot see. These are sensitivity
counts over published choices, never independent samples.

### Follow-up 7 — check the shared-chart assumption

Instead allow each panel its own pair of vertex orders under one common
pupil bijection. This changes neither triangles nor traversal. Enumerate
all 120 × 36^9 assignments with pooled size ≤85 by monotone union
pruning. Count sizes, exact 0..82 and 0..84, and survival with no doubles
and/or all 18 fixed pairs. Test whether a panel-dependent chart can tie
or beat 83, or preserve 0..82 and both ancillary constraints with a
different equality partition. Independently enumerate zero-based ranges by
panel containment and union, and verify counts through 85 by changing
panel order. This tests where the fixed-chart conclusion stops, without
interpreting the unspecified traversal. Also replay the five-window
certificate by an independent necessary-equality filter and full scans.

### Follow-up 8 — test the panel exception against shared openings

Follow-up 7 isolates a West 2 up-order change. Repack directly from rows
and compare all 36 pairwise body longest common prefix lengths with the
canonical reading. Require exact agreement. Check the original 18
windows and whether West 2 occurs in them. Then drop the last shared
numbering assumption across panels. Allow each panel any of 4,320
charts (one pupil permutation per panel). Count exact 0..82 charts
with no doubles, all 18 windows and the prefix matrix together in both
frames. Pre-filter by containment, then enforce pair compatibility and
full coverage. Cross-check using a second panel order and explicit
replay. A second assignment would defeat this stronger joint criterion.
No interpretation of variant openings as plaintext.

### Follow-up 9 — what part of the range is already in support margins?

As a final selection check, hold all equality information fixed. Substitute
an arbitrary common injection of the 83 observed types into the 125
triples. This leaves every double, opening, frequency and fixed isomorph
unchanged. Count distinct 83-subsets admitting exactly 0..82 or any
length-83 interval after one common pupil/vertex chart (720 actions),
using inverse images of all 43 intervals. Count these among C(125,83)
possible images. The down support alone has 83 in both frames, so it
bounds the answer even for separate orientation charts. Check attainment
using identical actions on both sides. Replay by sorting support orbits.
Contrast this free choice with fixing the unweighted digit counts by
place in each observed orientation support. Count all 0/1 supports with
those three margins and test uniqueness using constrained slice enumeration,
then verify via independent exhaustive completion after fixing full/empty
planes. This isolates what prior information already determines compactness.
No random-design model, p-value or fresh evidence about intent.

### Follow-up 10 — boundary at free type numbering

The fixed windows identify a relative corner chart. Test the smallest
departure toward independent whole-type numbering. Keep down canonical
and exchange two of the 83 up names (3,403 possibilities). Count those
preserving 0..82, no doubles, the 36 body prefix lengths, and all 18
window comparisons. Separately require the original equality patterns
inside each span. Count moved names among survivors. Any survivor
refutes unique relative naming in the unrestricted bijection family.
Replay using changed equality edges only. Do not infer the full number
of unrestricted solutions from transpositions. This ends the enlargement
at the boundary where base-five place structure is discarded.

## What was run

Run from the root with Python 3.9.6, assertions enabled, no downloads.
Each row gives a script in [scripts/work/W462](../../scripts/work/W462),
first successful runtime in seconds and files under
[results/work/W462](../../results/work/W462). Scripts use the outputs
of earlier rows. Run in this order.

```sh
for name in census extend alignment corners intervals windows isolate panels check margins free
do
  python3 -B "scripts/work/W462/$name.py" || exit 1
done
```

| Script | Seconds | Receipt |
|---|---:|---|
| census | 5.62 | prefix.csv, orders.csv, rivals.csv |
| extend | 36.46 | extended.json |
| alignment | 6.56 | alignment.json |
| corners | 5.81 | corners.json |
| intervals | 12.33 | intervals.json |
| windows | 16.29 | windows.json |
| isolate | 20.05 | isolate.json |
| panels | 2.35 | panels.json |
| check | 11.10 | check.json |
| margins | 13.99 | margins.json |
| free | 4.82 | free.json |

A full second run regenerated all 13 receipts byte for byte (116,764 bytes combined).

The first corner preflight assumed that the missing body-up value was
East 1's first label 50. The support assertion caught this. The nine
dropped labels differ, and only 27 disappears from up. The interval
solver's toy also caught an axis-index error before its Eye scan.
Both fixes precede the respective reported counts. No rule changed.

## Results

### Prefix and physical replay

Sorted half-spacing coordinates within each row pair give 1,036 triples
using every one of the 3,108 eyes exactly once. Ordered coordinates,
orientation, indices, digits and packed values agree with the JSON,
CSV and the independent row weave in scripts/corpus.py. Switched toy
strips pass in both orientations. Weighting physical vertices directly
reproduces string packing across all 427,680 East 1 prefix cells.
The independent decimal decomposition replay checks every prefix count,
all 72 order rows and all 40 rival rows including support bitsets,
holes and locations of doubles. CSV masks use bit v for value v.
Left indices of doubles are zero-based raw indices in both frames.

At lengths 20–26 exactly two charts minimize the maximum at 81 and
exactly those two fit under 82. They already disagree at triangle 3
(010 versus 001). At triangle 27, row/column coordinates (2,0), (2,1),
(3,0) give 312 or 321. Now only the former fits. The next best maximum
of 83 comes from a different chart than the losing rival at 86. This
reproduces F2291-21's selection, conditional on that criterion.

| Digits 01234, up/down | Raw up/down types | Body up/down types | Intersection raw/body | Union | Range | Holes | Doubles |
|---|---|---|---|---:|---|---:|---:|
| 123/123 | 83/83 | 82/83 | 83/82 | 83 | 0–82 | 0 | 0 |
| 132/123 | 83/83 | 82/83 | 79/78 | 87 | 0–95 | 9 | 14 |

The latter adds 85, 86, 90 and 95 to 0–82. It misses 83, 84,
87–89 and 91–94. The down support by itself gives the lower bound
83 in both frames. Raw has 520 up and 516 down, body 511 and 516.

### Census under published digits

For any pair of orders, undo the up permutation on both outputs.
This is a bijection on 125 values, so it preserves sizes, equality,
overlap and total variation (TV), while possibly moving the endpoints.
The table gives the six representatives with up 123, each accounting
for six orders. TV is half the sum of absolute differences between
normalized up and down frequencies.

| Down | Size | Overlap raw/body | Doubles | TV raw/body | Valid windows |
|---|---:|---|---:|---|---:|
| 123 | 83 | 83/82 | 0 | .2780/.2839 | 18 |
| 132 | 87 | 79/78 | 14 | .3243/.3251 | 0 |
| 213 | 105 | 61/60 | 5 | .4694/.4783 | 0 |
| 231 | 107 | 59/58 | 7 | .5175/.5232 | 0 |
| 312 | 107 | 59/58 | 5 | .5015/.5062 | 0 |
| 321 | 108 | 58/57 | 4 | .5176/.5193 | 0 |

Both fit proxies pick exactly the six equal-order charts. For common
123, 132, 213, 231, 312, 321 their maxima are 82, 95, 114, 122,
115, 122 respectively, all minima zero. Thus 6/36 reach 83 types
and 1/36 has no gaps. This resolves I2304-4's proposed 82/84/85
variation in this menu. Counting alone cannot pick the canonical
chart. No common renaming of a fixed set of triples changes its size.

### Follow-ups 1–2 — digit choices and alignment

| Menu | Charts | Size 83 | Any interval raw/body | 0–82 | 0–84 | No doubles |
|---|---:|---:|---|---:|---:|---:|
| Shared digits | 4,320 | 720 | 2/2 | 1 | 0 | 720 |
| Separate digits | 518,400 | 720 | 55,538/23,402 | 1 | 2 | 720 |

The two shared intervals are canonical and its digit complement
43210 giving 42–124. In the separate menu all 720 clean charts
have the same equality partition. Only those two intervals remain
clean. The 0–84 examples use orders 123/123 and swap pupil names
0 and 1 on just one side. Each has eight doubles. These examples
do not reproduce Luc. A pure permutation of serial positions cannot
change raw support. F2226-6 through -8 leaves the separate traversal
**UNCLEAR**. No reading direction or digit schedule was guessed.

Step W011's Part 18 control reproduces union 125 and overlap 41.
Direct scans and edge collision masks agree. In both frames four
wrong relative charts have just one double. Three seven-panel sets
suffice for unique clean alignment, no smaller set does. Removing
East 2, East 3, West 4 or East 5 individually breaks uniqueness.
The conditioned shuffles also give uniqueness in 161/256 raw and
153/256 body controls. The alignment is fragile and unsurprising
under that conditioning.

### Follow-ups 3–4 — separate digits at every place

Each side has 10,368,000 actions. Apply the inverse down action to
both sides. Down now covers 0–82. A relative up action gives size
83 precisely when it maps every observed up type inside that set.
Two independent bit layouts agree for every clean action. One uses
120 possible final digit permutations at a time, the other marks
the full 120³ product at once for each vertex order.

| Relative actions | Raw | Body |
|---|---:|---:|
| No doubles | 10,666 | 11,865 |
| Size 83 | 432 | 432 |
| Both | 1 | 1 |
| Size 84 and no doubles | 1 | 1 |
| Size 85 and no doubles | 0 | 0 |

For 0–82 the first, second and third places have different sorted
slice sizes (see margins below). Preserving the set fixes the places,
permits the first three first-place digits to permute, the last three
second-place digits to permute, and the last place to permute within
{0,1,2} and {3,4}. This gives 6 × 6 × 12 = 432, as in GATHER_2291.
The body inclusion scan returns exactly the same group. The closest
wrong compact alignment swaps final digits 0 and 2 on up, with doubles
starting at raw East 1 index 25, East 4 index 51 and East 5 index 54.
Of 186,624 absolute pairs giving 0–82, exactly 432 are clean. All
apply one common map.

For gaps, restore all common actions. Group clean relative supports
(1,940 raw, 3,154 body) by sorted plane sizes. Match planes, then
within-plane line counts, then entire columns, including factorial
multiplicities of identical slices. This covers 107,495,424,000,000
absolute pairs by factorization. All 255 nonempty binary-cube toys
match brute force. Descending plane sizes independently check every
initial interval because initial intervals have nested parallel slices.
There are 1,728 clean pairs giving an 83-long interval (starts 0,
17, 25, 42), and 3,456 giving an 84-long interval in either frame.
Of the latter 864 give 0–83. An example swaps final digits 2 and 3
only on up. Thus contiguity plus no doubles alone can admit 84.
See intervals.json for all sizes and verified examples, using
zero-based place indices and applying the common action last.

### Follow-ups 5–6 — how much the fixed windows determine

The 84-type example loses all 18 matches. In clause 0, offsets 12
and 19 give 5 and 4 on one side versus 22 twice on the other.
Among clean actions only identity preserves all 18 matches. Even
without either the count or adjacency filter, the 18 matches alone
force identity among all 10,368,000 relative actions. This conclusion
uses equality of each pair's internal repeat pattern, without requiring
the old pattern as input. Each individual window admits 216,730 to
950,248 actions. Dropping clause 17 leaves two, dropping any other
single clause leaves one.

All-pairs Boolean masks reproduce the two clean-window histograms
from first-occurrence codes and bijection scans. Two five-window
subsets suffice and none smaller does. For zero-based clauses
2, 3, 5, 10, 17 an independent CSV replay reduces the comparisons
to 1,118 nontrivial equality tests. Indexing on two digit images and
checking the remaining permutation again leaves only identity.
A common permutation and a deliberately broken tie behave as expected.
Selection of the coordinates on the published reading matters here.

### Follow-ups 7–8 — panel-specific exception

The shared-pupil, panel-specific order search fixes East 1 up to 123
by a common place permutation and restores 720 common names. At
most 85 labels leaves 1,520 distinct equality partitions in both
frames. Of these 16 have 83 labels, 144 have 84, 1,360 have 85,
and none has fewer. Only 16 absolute assignments give 0–82 and none
gives 0–84. Reordering panel joins and independently counting
containment by union both agree.

Two of the 16 give zero doubles and all 18 matches. The alternative
uses 132 instead of 123 on West 2 up only. It changes 42 body values.
No fixed window involves West 2. Its shared body prefixes shrink from
two symbols with the first three panels and five with the other five
panels to just one with all eight. Even allowing 4,320 choices per
panel, local containment and no doubles leave only these two assignments,
and exact prefix lengths leave only canonical. Independent physical
repacking and reverse-order joins agree in both frames.

### Follow-ups 9–10 — selection and its limits

Of C(125,83) possible image sets under unrestricted common injections,
720 can be numbered 0–82 by a common digit and place choice, and
13,740 can give some 83-long interval. Direct inverse images and 22
distinct orbits agree. Separate orientation numbering in the 720²
menu cannot enlarge these counts because down already exhausts the
image, and the same map always suffices for up.

Counting distinct triples once, both raw orientations and body down
have digit margins (25,25,25,8,0), (20,18,15,15,15), (17,17,17,16,16).
These force the entire support. Three full planes leave eight triples
starting with 3. Five start with 30 and three with 31. The three
last digits for 31 must be 0,1,2. Body up loses 102 in base five,
leaving 126 supports consistent with its margins alone. Line filling
and independent partial-plane enumeration agree. A null preserving
the full raw support margins would assume the range in advance.

With free names for whole types, 794/3,403 raw and 799/3,403 body up
transpositions preserve the range, no doubles, opening lengths and
all window matches. All but one in each frame even keep all original
span patterns. Examples include 0 ↔ 2 and 0 ↔ 5. Direct scans agree
with masks of which equalities can change. Survivors move 58 names
collectively. This already defeats arbitrary relative uniqueness.

## Limits

All findings concern the published triangles and fixed serial order.
The menus are exhaustive within their stated assumptions. They do
not reveal which property, if any, motivated the makers. The known
windows, opening lengths and no-double rule are exposed constraints.
No decryption, fitted recovery, plaintext selection or gate was run.
The negative verdict refers to new cipher evidence. Luc's traversal
alone remains unresolved.

## Next

No further fixed-chart screen proposed. The requested menus, larger
digit families and sensitivity to panel and type renaming are settled
at the stated boundaries. Further traversal testing would require
an unambiguous schedule or a different geometry, outside W462.

WORK_SUMMARY id=W462 verdict=NOTHING readable=no gate=none eye_data=yes minutes=16
