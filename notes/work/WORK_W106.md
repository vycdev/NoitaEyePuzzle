# W106 — Test bipartite nine-chart layouts for the passage maps (Codex worker, GPT-6.2 Sol, 2026-12-03T13:36:04Z–2026-12-03T14:33:41Z UTC)

## Result

All four bipartite nine-chart layouts fail on the 18 saved passage maps.
Independent graph traversal confirms the exclusion before chart coloring.
Nine bipartite charts reproduce 359 arrows across 15 maps. Seventeen maps are impossible.
The only remaining 16-map layout reached its cap, so the capacity is 15 or 16 maps.
Nine-chart nonbipartite layouts and the plaintext remain open.

## Test as fixed before running

Fixed 2026-12-03T13:37:06Z. Use exactly the 18 forward partial bijections
in `results/passage_map_group_structure_20261029/EYE_STRUCTURE.json` and
`MAPS.json` in the same directory. Reconstruct the path and cycle arrows,
check both files agree, and use labels 0 through 82. The earlier W075 result
excluded eight charts and found a ten-chart witness. It excluded nine-chart
graphs with a K4 and tried local and unconstrained nine-chart searches,
but did not exhaust the bipartite subclass. The passage-map ledger and
research-map entries do not give a four-cycle search for that subclass.

Retain W075's single directed slot per map. A map assigned to chart pair
`i→j` requires `qi(x)=qj(y)` on every arrow `x→y`, with every chart a
bijection. Independently audit all 153 map pairs against each other
and against the inverse, using combined partial-function and inverse-function
buckets. Save both constructive collision witnesses per pair and check them
by direct arrow membership and comparison. Every map must have a nonidentity
arrow. If all checks pass, the 18 maps occupy distinct unordered edges.
No new windows, arrow changes, or constraints from message positions.

The four-topology menu is K3,6 and K4,5 with two edges removed from the
same left vertex, the same right vertex, or disjoint endpoints. Enumerate
deletion sets and verify their classes by side degrees and relabeling.
Allow 300 process CPU seconds per Eye topology, including its catalog and
search. Mark any timed-out topology UNKNOWN. Use at most two heavy processes.

Precompute viable ordered, oriented four-edge tuples with distinct map IDs.
Join all their arrows on four charts and discard exactly when an equality
component contains two labels of a chart. Independently check the table by
direct four-arrow walks, with exhaustive traversal and explicit path replay
on small cases and representative full-size collisions. A shortest walk
between repeated chart vertices advances around the square because adjacent
edges are partial bijections. Testing one lap from each chart therefore
detects every local injectivity collision.

For each template take two full left rows. Each column gives an oriented
two-edge path between those rows. Precomputed four-cycle support makes the
two paths for any pair of columns adjacent in a compatibility graph. Branch
on a clique of the required width, intersecting its support masks and pruning
when the remaining compatible path count is too small. Apply rollback equality
closure across the entire slab as paths are added. Column permutations within
equal-neighborhood classes and swapping the two full rows are graph symmetries.
Enumerate the assignments of clique paths to column classes, retaining one
representative for each symmetry. Complete the other slots by smallest domain
first, using unused maps, all instantiated square constraints, and global
equality closure. Rank ties and values by compatible square support. At
complete assignments use W075's exact component coloring with chart 0 fixed
to identity to decide if all charts can be made bijections.

Before the Eye search, compare the solver with exhaustive direct chart and
oriented-slot assignment oracles on small complete squares and small bipartite
slabs. Check a deliberate same-chart collision with a four-arrow certificate
and a separate collision-free small case requiring the coloring test.
Generate one fresh order-83 planted layout on each topology, seeds
106001–106004, drawing independent chart permutations, map orientations and
domains with the 18 W075 domain sizes. Shuffle the map IDs and verify all
planted arrows. Test both recovery with the maps only and positive controls
with the intended slab supplied if an unseeded plant reaches its cap.
Use up to 30 CPU seconds per blind plant and 5 seconds on any supplied
slab. A template with a failed implementation or table control stays UNKNOWN.

Success requires one explicit nine-chart layout with every arrow independently
verified by both graph traversal and inverse permutation replay. An exclusion
requires exact exhaustion and independent checks of every pruning rule used
for it. A collision-free assignment with unresolved coloring still leaves
feasibility UNKNOWN. If all four exclude, that closes the bipartite subclass.
This deterministic menu has no statistical endpoint or p-value. Planted and
conflicting controls test feasibility and the verifier. The task fits chart
coordinates to saved arrows, and makes no plaintext or cipher-key recovery
claim.

Owned write paths are this note, `scripts/work/W106/`,
`results/work/W106/` and ignored `generated/work_W106/`.

### Follow-up 1 — Independent obstruction by one extra row

Fixed 2026-12-03T13:46:22Z after all four primary searches exhausted.
Read the byte-checked four-cycle catalog and enumerate maximal cliques on
the graph of oriented two-edge paths using pivoted Bron–Kerbosch, leaving
both row orientations in the graph and dropping no branch by the native
rank or remaining-width test. Verify all five-column cliques independently
by physical graph traversal. If the maximum is five, give every such
`K2,5` placement one extra row. Exhaust every selection of up to five of
its columns and every injective oriented assignment of remaining map IDs
on the new row. Use direct arrow traversal for each extension and retain
collision witnesses for sampled rejects. Count extensions by degree. A
K4,5 deletion pattern requires two full rows and at least one other row
of degree four or greater. If any degree-four extension survives, independently
refill all three templates from every five-column slab using W075's explicit
BFS search, pending slots only. A complete collision-free placement must
be colored and replayed before it counts as a witness.

Controls are exact brute clique enumeration on all simple graphs of order
five, direct all-arrow replay on the four independent layout plants,
and BFS checks on the deliberate square conflict before any new Eye
calculation. For any topology that needs its own search, keep its combined
native CPU total within 300 seconds. A cap, a catalog mismatch, or an
unresolved coloring leaves that part UNKNOWN. The new row test has no
statistical endpoint.

### Follow-up 2 — Can nine bipartite charts explain 17 maps?

Fixed 2026-12-03T13:49:36Z after the independent one-row exhaustion found
no extension of degree three. Test the sharp next bound, keeping 17 of the
18 maps intact. A 3-by-6 graph with 17 edges still contains K2,6. A 4-by-5
graph with 17 edges and two full rows would need at least one further row
of degree four. Both are excluded by Follow-up 1. Thus the only candidate
topologies delete one edge from each of three distinct left rows. Enumerate
the three column multiplicity types `3`, `2+1` and `1+1+1` and verify their
coverage by relabeling all deletion sets.

First exhaust one-row extensions of all four-column slabs, whether or
not the slab extends to width five. Use the independent maximal-clique
enumeration for slab coverage and the same physical traversal for each
row extension. The first two 17-edge shapes require a K3,4 in the four
columns that avoid a multiply deleted column. If no degree-four
extension survives, that excludes both shapes. For all remaining shapes
use a fixed-slot exact search with one spare map, anchoring a four-column
slab on the full row and an adjacent degree-four row. The two anchor rows
now have different degrees, so run both orientations. Try every column
assignment modulo permutations of equal neighborhoods, then revise
instantiated squares and apply global equality closure and exact coloring.
Give the common four-column traversal 120 CPU seconds and each remaining
template 300 CPU seconds. If a necessary test caps, the topology is still
eligible for direct search. A verified 17-map witness attains the upper
bound established by the 18-map exclusion, so stop the 17-edge search at
the first witness. Claim a full 17-map exclusion only if every shape
exhausts and its decisive prune has an independent replay.

Controls use the existing complete-clique brute checks, direct order-2
oracles on square and two-row shapes with one extra map available, and
three order-83 plants on the candidate 17-edge shapes. Use seeds
106201–106203, independent chart and slot permutations, domain sizes
in the existing order with the last size omitted for the plant, and a
fresh random size-27 decoy inserted at a seeded index. Exhaust direct
square tests comparing the search against explicitly dropping one of
the maps. For each full-size plant, verify its known 17-edge witness
and re-run with its oriented slab supplied if the blind 30 CPU-second
search caps. Give the supplied control 5 CPU seconds. A new surviving
Eye witness must pass graph traversal and replay all retained arrows,
with the omitted ID reported.

Supplemental control fixed 2026-12-03T13:54:59Z. The order-2 controls
were all feasible with a spare map. Before the final 17-edge slot
search, also compare all order-3 multisets of five full permutations
on the square and 48 seeded order-3 six-slot cases with seven maps.
Require direct-permutation agreement including at least one infeasible
case. The slot budget and decision rules stay fixed.

### Follow-up 3 — Independent join of the remaining 17-edge shape

Fixed 2026-12-03T13:54:59Z after the four-column traversal exhausted with
28 degree-three extensions and no degree-four extensions. Retain every
degree-three extension in a replay of that traversal. On the surviving
disjoint-deletion graph, start with the full row and one deficient row.
Each of the other two rows must use three of their four shared columns,
omitting different columns. Combine every pair of recorded extensions
from the same two-row assignment, keeping distinct maps, then check
their combined arrows by physical traversal. Each survivor must add the
last column, which touches the full row and both extra rows. Exhaust all
three-slot assignments of unused maps and both directions, then color
any fully collision-free leaf and replay it.

Validate the row join and last-column search on the known 17-edge
disjoint-deletion plant at seed 106203. Also compare the emitted
degree-three assignments with an explicit permutation and orientation
loop on its supplied two-row assignment. Allow 90 CPU seconds for
the common four-column replay and at most 60 additional CPU seconds
for the remaining-graph join, within its overall 300-second budget.
Zero survivors at any completely exhausted necessary stage excludes
this shape. Caps and unverified coloring stay UNKNOWN.

### Follow-up 4 — Try to attain the 16-map upper bound

Fixed 2026-12-03T13:58:11Z after the independent 17-edge join exhausted.
First check if any of the retained degree-three rows for a four-column
assignment can coexist in pairs with distinct map IDs, including pairs
missing the same column. Recheck the comparison by map-ID masks. If
none can, a K2,4 subgraph with two extra rows each touching three
shared columns is also forbidden, regardless of which columns the
extra rows miss.

Enumerate the 16-edge graphs for the 3-by-6 and 4-by-5 splits by
deleting two and four edges, respectively. Test the necessary
two-row and three-row obstructions above on both sides, using
explicit subgraph enumeration to check each surviving or rejected
graph. Quotient the survivors by all within-side chart relabelings.
For each template run the fixed-slot solver with two spare maps,
choosing as anchors the two rows with the most common columns.
Verify every claimed witness by traversal and direct permutation
replay, and report both omitted maps. A 16-map witness attains the
upper bound. Stop the 16-edge search at the first witness. Give
each attempted topology 300 CPU seconds. Treat any capped candidate
as UNKNOWN and require independent replay of any new exclusion.

Validate the new spare-map option on seeded three-label square and
six-slot cases using an explicit loop over the two omitted maps
and over chart permutations. Run order-83 plants on the remaining
template menu using seeds starting at 106301 and with two independent
size-27 decoy maps. Use 30 CPU seconds without supplied assignments
and 5 seconds with the known two-row assignment if capped.

### Follow-up 5 — Replay the 16-edge template with four common columns

Fixed 2026-12-03T14:01:27Z after that template exhausted in the
fixed-slot search. Start from the 28 recorded three-edge extensions.
For each, add the other deficient row on exactly two of the four
common columns, including the column omitted by the three-edge row.
This incidence follows because the four deletions lie in different
columns. Try all unused map IDs and both orientations, checking every
set of arrows by independent BFS. Then exhaust the three edges of the
fifth column, which touches the full row and both added rows. Use the
same coloring and all-arrow replay for any collision-free leaf. Verify
the route on the corresponding 16-edge plant at seed 106301 by checking
the planted two-row assignment and all its legal three-edge extensions.
Give the replay 90 CPU seconds within the 300-second template budget.

The original two-spare order-3 samples were all positive. Also
compare 32 random and 16 planted order-6 full-map samples of the
two-row, three-column graph against the independent full-permutation
composition oracle. Use seed 1063021. Its direct exhaustive rule
looks for three disjoint oriented two-edge paths whose products
are the same map between the two rows. Require agreement with both
feasible and infeasible outputs before accepting a new 16-edge
exclusion.

### Follow-up 6 — Seek a 15-map witness on the 3-by-6 split

Fixed 2026-12-03T14:03:41Z while the last 16-edge template was still
running. Use this lower-bound test if there is no 16-map witness yet.
At 15 edges a 3-by-6 graph has three deletions. The existing
obstructions forbid two full rows. They also forbid one full row,
since a degree-five row shares five columns with it and the
remaining row touches at least three of those columns. With
one deletion per row, any repeated deleted column has the same
forbidden five-column configuration. The only candidate deletes
three edges at distinct rows and columns. Two fixed rows share
four columns, and the third row must use three of these, so the
28 retained choices cover every possibility. Add both nonshared
columns independently by physical arrow traversal. Each new column
has two edges, one incident to an anchor row and one to the third row.
Exhaust distinct remaining maps and both directions, color each
collision-free full placement and replay every retained arrow. Run
order-83 seed 106401 on that shape with three inserted size-27 decoys
as a positive control. Give the candidate 120 CPU seconds and the
control 15. A complete failure excludes only this split at 15 edges.

### Follow-up 7 — Seek a 15-map witness on the 4-by-5 split

Fixed 2026-12-03T14:05:55Z after the 3-by-6 search excluded 15 maps
and the last 16-edge search capped. Enumerate the 15-edge subgraphs
of K4,5 by deleting five edges. Apply the previous four subgraph
obstructions and two new ones, on either side. Both start with
two rows sharing four columns and an extra row touching three of
them. The first forbids one more row touching the missed common
column and another of the four, by the completed four-column
16-edge replay. The second forbids a fifth column touching an
anchor row and the three-edge row, by the completed 3-by-6 replay.
The earlier replay enumerated both anchor orientations. Verify
the new filters with an explicit edge-subset test and quotient
remaining graphs under within-side chart relabeling.

Try the remaining three-spare templates in order of decreasing
anchor width, then increasing number of squares, then lexicographic
edge list. Allow up to 120 CPU seconds per Eye template and 600 total
across this follow-up. Stop on the first fully replayed 15-map
witness. Require one supplied positive plant per template, seeds
106501 onward, with independent size-27 decoys and at most
15 CPU seconds per plant. Retest the spare-map implementation with
direct products on the seeded six-label full-map packets, adding
one extra decoy per packet and accepting only exact agreement.
Report a cap as UNKNOWN. Claim a tighter universal upper bound
only with exact exhaustion and independent checks of the decisive
rejections across the whole menu.

### Follow-up 8 — Independently join the four-column 15-edge candidates

Fixed 2026-12-03T14:08:21Z after the wider partition produced four
templates and the first exact slot search exhausted. Retain every
collision-free two-edge extension of the 13,834 four-column
assignments. For the two templates with four common columns, the
deficient rows both touch two of them. The pairs of touched columns
intersect in zero columns in one template and one in the other.
Join the two choices on the same anchor using disjoint map IDs,
check their union by explicit graph traversal, and exhaust the
three edges from the full row and both added rows to the fifth
column. Use 90 CPU seconds for retaining the one-row choices
and 150 for the joint run, checking each full layout by exact
coloring and both replays. Use the same two known plants with
their two-row choices supplied as controls. A cap applies only
to the unresolved topology. A fully checked witness gives the
15-map lower bound even if another search remains open.

### Follow-up 9 — Test proper subgraphs of the capped 16-edge template

Fixed 2026-12-03T14:11:39Z after the 15-map lower bound was attained.
The last 16-edge topology deletes a four-edge matching from K4,5.
Its occupied edges have two symmetry classes, according to whether
they meet the full column. Delete one occupied edge from each class.
These two 15-edge graphs are required proper subgraphs of any witness
on the capped shape. Independently check the two deletion orbits by
paired row and column permutations. Search their transposes to choose
different anchor rows. Use 150 CPU seconds per proper subgraph.
Validate the transpose, its directed assignments, and chart-0 gauge
on separate order-83 plants seeded 106601 and 106602, with three
decoys and at most 10 CPU seconds per supplied-anchor control.

If a proper subgraph exhausts without a witness, check the decisive
rejections independently before using it as an exclusion. For any
witness, hold its map-to-edge assignments and try each added edge
that restores the parent topology, every unused map and both arrow
directions. Check closure, allow a fresh palette, and replay every
arrow for any resulting 16-map witness. The local augmentation is
necessary only for the tested witness. A cap on a proper subgraph
leaves the 16-edge parent UNKNOWN.

### Follow-up 10 — Repair around the 15-map witnesses

Fixed 2026-12-03T14:14:04Z after the first proper-subgraph witness
failed all 12 one-edge augmentations. Keep each witnessed 15-edge
graph and each one-edge addition that restores the remaining
16-edge graph. Try changing up to four of the original oriented
placements, ordered by the number changed, with the added edge
also free. Select the original slots to release by exhaustive
combinations, then use exact completion and coloring on the
unfilled slots with the remaining maps. Use only these fixed
neighborhoods, at most 45 CPU seconds per witnessed graph and
added edge. Check the radius-zero result by independent traversal
and reproduce a planted witness with zero through three reversed
original orientations, seeds 106701–106704. Allow 10 CPU seconds
per positive control. A negative covers only the tested
neighborhood. Any full positive must replay every retained arrow.

### Follow-up 11 — Widen the two verified repair neighborhoods

Fixed 2026-12-03T14:15:47Z after both radius-four searches exhausted.
Use exactly the two previous edge additions and the same 15-map
layout. Enumerate only radii five through seven, in increasing
order, under the same exact completion and replay. Give each
added edge 60 CPU seconds. Require a planted five-reversal
control at seed 106711 to replay within 10 CPU seconds. This is
a bounded extension of the witnessed layouts. It cannot certify
the whole 16-edge template unless it yields a verified positive.

### Follow-up 12 — Check the next bipartite chart count

Fixed 2026-12-03T14:17:49Z after both widened neighborhoods exhausted.
The nine-chart bipartite exclusion supplies a lower bound of ten
charts for all 18 maps. Check whether ten is attainable under the
same edge and arrow rules. Allowlist the single W075 witness receipt
`results/work/W075/construct_eye.json` linked in its note. Replay its
ten charts and test its transition graph by two-color traversal. If
that graph is bipartite, this alone attains the lower bound.

Otherwise enumerate the two-color cuts of this graph, with chart 0
fixed on the first side, and retain every maximum cut. Keep the
oriented placements that cross the cut, then refill the remaining
maps on any unused cross edge. Also add one chart on either side
of each of the two verified 15-map bipartite graphs from W106.
Hold their placements and refill the omitted maps. For each
starting layout, if needed release up to three retained placements
in increasing radius and try all oriented refills. Try the W075
cuts first in numeric bit-mask order, then the W106 witnesses in
report order. Use 240 CPU seconds across this finite construction
and exact coloring. Compare the cut calculation with explicit
edge deletion on small graphs. Validate refills on three order-83
ten-chart controls with independent planted charts, seed 106801
onward, and zero, one and two reversed retained placements.
Allow 10 CPU seconds per control. Stop on the first ten-chart
witness with full traversal and inverse-permutation replay. A
failure here leaves ten-chart bipartite feasibility open.

### Follow-up 13 — Construct a ten-chart witness without fixed placements

Fixed 2026-12-03T14:20:26Z after the five anchored constructions
exhausted. Test the 5-by-5, 4-by-6 and 3-by-7 partitions once
with W075's restart-style search. Allow any distinct cross edges.
Use chart-label symmetry to put map 0 on the first cross edge and
alternate its orientation. Use 600-node restarts, select the most
constrained map from a seeded six-map sample, and prefer candidates
that join fewer new vertex pairs and use lower-degree charts, with
seeded jitter. Alternate starting over and retaining a random
fragment of the deepest compatible placement. Use seeds 106851,
106852 and 106853 and CPU limits 90, 90 and 60 seconds. Give
component coloring at most a quarter CPU-second per leaf within
each cap. Stop on the first witness replaying all 440 arrows.
Validate the new restart path on one independent order-83 planted
layout per partition, seeds 106861–106863, with up to 15 CPU
seconds each. Run the corresponding supplied-placement control
if a blind plant caps. Treat every failed attempt as a constructive
limit and leave the affected partition open.

### Follow-up 14 — Apply the chart obstructions at ten charts

Fixed 2026-12-03T14:25:17Z during the final constructive run.
Use only the six already verified subgraph obstructions and
enumerate all 18-edge graphs on the 3-by-7 and 4-by-6 splits.
Independently check the 3-by-7 case by degrees. A full row forces
another row to have at least six edges. Otherwise all three rows
have degree six and must omit distinct columns. Two of those rows
share five columns and the third touches at least four of them.
Both possibilities use a forbidden subgraph.

For 4-by-6, verify the remaining graph forms by explicit edge
counts and relabeling as well as by the implemented motif filters.
Two rows sharing at least five columns leave too few allowed edges
for the other rows. If no pair shares four columns, double counting
forces every column to have degree three and every pair of rows
to share exactly three. That would give each row 1.5 omitted
columns. Thus some pair shares four. If a third row touches three
of those common columns, the two extra rows and the anchor pair
sum to at most 17 edges by the forbidden extensions. At 18 edges
the other two rows each touch two of the common columns and both
outside columns. Each outside column also touches one anchor row.
Use this form as an independent enumeration check.

Give each remaining 4-by-6 template up to 90 CPU seconds of fixed
slot search, 180 seconds total, anchoring four common columns.
Verify an order-83 plant with its anchor supplied on every template,
seeds 106901 onward and up to 10 CPU seconds each. Keep a template
UNKNOWN on a cap or if an exact negative lacks independent replay.
A verified 440-arrow witness attains the ten-chart lower bound.

### Follow-up 15 — Finish the independent zero-intersection check

Fixed 2026-12-03T14:27:25Z once the ten-chart reduction left only
three 4-by-6 graph classes. The classes in which the two extra rows
use disjoint common-column pairs require the 15-edge graph with
zero intersection tested earlier. Replay that graph alone using
the retained degree-two rows. For each compatible pair of rows,
factor the last column into three pairwise tests. A pair conflicts
when one existing component would take two new labels, or when
two components attached to the same new label already contain
different labels in any shared chart. This pairwise condition is
sufficient for a single new column. Exhaust all triangles of legal
attachments with distinct map IDs. Verify the pairwise rule against
direct traversal on the original seed 106501 first. Use 110 CPU
seconds for the Eye join. An exact exhaustion closes the
zero-intersection graph and every ten-chart class containing it.
A cap supplies no additional exclusion.

### Follow-up 16 — Independently test the three 4-by-6 completions

Fixed 2026-12-03T14:28:40Z after the fixed-slot runs exhausted all
three classes. Join the retained degree-two rows within each
four-column assignment. Apply their required intersection of
zero or one common column and require disjoint map IDs. For each
consistent joined pair, enumerate the legal three-edge attachments
of each outside column using the preceding pairwise test. The two
outside columns each join both extra rows and either the same
anchor row or different anchor rows as prescribed by the graph
class. Require disjoint map IDs between their attachments, then
traverse the actual arrows and color fully consistent assignments.
Verify both choices of spare columns and the anchor roles on the
three corresponding planted layouts, seeds 106901–106903.
Give the combined Eye replay 130 CPU seconds. A completed
necessary-stage exhaustion certifies the corresponding primary
negative. An incomplete replay leaves any class that relies on it
UNKNOWN.

## What was run

Run from the repository root with `/usr/bin/python3 -B` and Apple clang 21.
The four native programs from `scripts/work/W106/` were built as
`bipartite`, `cycle_audit`, `row_extend` and `free_pairs` using
`c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic`. The binaries, temporary
directory, catalogs and large assignment lists went under
`generated/work_W106/`. W075's `chart_native.hpp` supplied rollback
equality closure and exact component coloring. Its `verify.py` supplied
inverse-permutation replay. W075's independently compiled
`topology_refill.cpp` was available for fallback. The stronger one-row
obstruction made that fallback unnecessary.

| Stage | Reproduction from `scripts/work/W106/` | Run scope |
|---|---|---|
| Input and primary tests | `run.py audit`, `run.py controls`, then `run.py k36`, `run.py k45_left`, `run.py k45_right`, `run.py k45_disjoint` | 18 maps, 440 arrows, four graph templates and 587,520 catalog decisions per template |
| Independent primary proof | `replay.py` | All maximal cliques on the catalog graph, degree 0–5 extensions of all five-column assignments |
| Seventeen maps | `boundary.py controls`, `boundary.py slabs`, `boundary.py order-three`, `boundary.py eye`, `join17.py` | All four-column assignments, direct slot search on the surviving template, independent join of retained three-edge rows |
| Sixteen maps | `capacity.py controls`, `capacity.py eye`, `replay16.py` | Both feasible side sizes, two residual templates, independent four-column completion search |
| Fifteen maps | `lower15.py`, `lower15_wide.py`, `join15.py` | Exact 3-by-6 completion, four 4-by-5 templates after graph filtering, independent two-row join |
| Proper subgraphs and local repair | `proper16.py`, `repair16.py`, `repair16.py --wide` | Both edge-deletion orbits of the capped 16-edge template, then radii 0–7 at two added edges of the verified proper subgraph |
| Ten charts | `ten.py`, `build10.py` | W075 witness replay, five anchored neighborhoods, and independent restart constructions |
| Ten-chart graph classes and replay | `ten_classes.py`, `join15.py --zero-intersection`, `join18.py` | Complete 3-by-7 and 4-by-6 graph enumeration plus independent last-column tests |

The two named inputs agreed exactly. Their SHA-256 values and the
arrow-by-arrow reuse certificates are in
[input_audit.json](../../results/work/W106/input_audit.json).
The compact evidence and timings are in [results/work/W106](../../results/work/W106/).
The generated equality catalogs and assignment lists have byte counts,
hashes and regeneration commands in
[generated_manifest.json](../../results/work/W106/generated_manifest.json).
Final verification repeated all 1,300 tiny cases and both patched
join controls. It replayed the two saved 15-map witnesses and
checked every manifest hash. The 45 compact receipts total
1,014,628 bytes. The largest is 114,662 bytes.

## Results

### All 18 maps

Every map has a nonidentity arrow. All 153 pairs conflict in the same
orientation, by 151 shared-source and two shared-target collisions.
All 153 pairs also conflict when one map is inverted, by shared-source
collisions. Reversing both directions just inverts the common partial
bijection, so the two tests cover all assignments to a shared unordered
pair. Therefore the 18 maps require 18 distinct edges. For nine charts,
only side sizes 3-by-6 and 4-by-5 can supply that many edges. The former
uses every edge. The 190 two-edge deletions of the latter fall into
orbits of size 40, 30 and 120, checked by direct side relabeling.

The local catalog has 1,224 oriented two-edge paths. Of the 587,520
unordered pairs of paths with four distinct map IDs, 35,940 preserve
injectivity. All four catalog copies agree byte for byte with the
independent four-step composition check. The table counts a path pair
once and permits both ways of ordering its columns.
[Independent catalog and graph counts](../../results/work/W106/independent.json).

| Template | Four-cycles | Full two-row assignments after row symmetry | Column placements tried | Result | Native CPU s |
|---|---:|---:|---:|---|---:|
| K3,6 | 45 | 0 | 0 | Exhausted | 0.511 |
| K4,5 minus two edges at one left vertex | 39 | 335 | 3,350 | Exhausted | 0.851 |
| K4,5 minus two edges at one right vertex | 40 | 335 | 1,675 | Exhausted | 0.676 |
| K4,5 minus two edges with disjoint endpoints | 37 | 335 | 6,700 | Exhausted | 1.159 |

No primary template reached a coloring leaf. The independent maximal
clique enumeration found 16 maximal cliques of size one, 2,542 of size
two, 46,022 of size three, 11,536 of size four and 670 of size five.
There was no clique of size six or greater. The 670 five-column
assignments retain both row orientations. All passed full physical
traversal. An extra row gave 53,600 one-edge extensions and 2,910
two-edge extensions, with no three-edge extension after 42,372
three-edge trials. Every 4-by-5 template with 18 edges requires two
full rows plus a further row of degree at least four. That degree
would in particular supply a three-edge extension. This independent
proof uses no native column-symmetry, matching or coloring prune.
The traversal took 1.252 CPU seconds.
[Proof and collision paths](../../results/work/W106/independent.json).

The tiny solver agreed on 1,300 cases with explicit chart enumeration
and on 31 cases with a second oriented-slot oracle. It separated a
four-arrow collision from a collision-free but uncolorable case.
Physical traversal and a four-arrow walk agreed on 2,401 small
squares, including 520 collisions. Independent maximal-clique
enumeration agreed on all 1,024 simple five-vertex graphs. The four
full-size plants each replayed 440 arrows. K3,6 and the right-vertex
deletion plant solved with no placements supplied in 0.677 and
26.305 CPU seconds. The other plants capped at 30 seconds and solved
with their two-row assignments supplied in 0.554 and 0.539 CPU
seconds. The local composition check also matched all four plant
catalogs. [Tiny controls](../../results/work/W106/tiny.json) ·
[Planted layouts](../../results/work/W106/plants.json).

### Seventeen maps

The 13,834 four-column assignments admitted 87,174 two-edge and 28
three-edge extensions. All 84 attempted fourth-edge additions failed.
This excludes K3,4, which occurs in the two deletion patterns with a
repeated deleted column. In the disjoint-deletion graph, two extra
rows must each use three of the four common columns, with distinct
omitted columns. The 28 extensions occurred on 16 assignments. The
12 possible pairs all reused at least one map. This independently
excludes the last 17-edge graph. The native search also exhausted it
in 22.183 CPU seconds and 166,008 completion nodes. The first
four-column traversal and its retention replay used 23.431 and
23.884 CPU seconds. The independent planted row join checked 23,040
oriented extension trials, then returned a 413-arrow witness.
[Four-column counts](../../results/work/W106/four_column_slabs.json) ·
[Independent join](../../results/work/W106/join17_eye.json).

The one-spare solver matched 2,226 feasible order-2 controls and 300
order-3 cases with 36 infeasible results. All three full-size controls
replayed after supplying their two-row assignments. Their
placement-free searches reached the 30 CPU-second cap.

### Capacity at nine charts

At 16 edges every 3-by-6 graph fails the earlier forbidden-subgraph
checks. Of 4,845 labeled 4-by-5 graphs, 840 survive those checks.
They lie in two relabeling classes of sizes 720 and 120. The
four-common-column class exhausted in 20.076 CPU seconds. An
independent replay tried 14,112 two-edge rows after the 28 known
three-edge rows and found zero consistent additions in 6.371 CPU
seconds. The other graph deletes a four-edge matching. It reached
its 300-second CPU cap at 1,896,065 completion nodes and 12 placed
maps. It remains UNKNOWN. The six-label direct composition control
for two spare maps agreed on all 48 packets, including 31 exact
negatives. [Sixteen-edge search](../../results/work/W106/capacity_eye.json) ·
[Independent four-column replay](../../results/work/W106/replay16_four_columns.json).

At 15 edges the only 3-by-6 deletion pattern surviving the graph
checks deletes a three-edge matching. Its 28 three-edge rows
allowed none of the 4,704 first-column additions in 2.103 CPU
seconds. On the other split, 3,480 of 15,504 labeled 4-by-5
graphs survive the six subgraph checks and fall into four
classes. The first template exhausted in 12.499 CPU seconds.
The second produced a 15-map witness in 51.656 CPU seconds.
Its zero-based omitted IDs were **9, 10 and 14**. The charts
and placement replayed all **359 arrows** across 394 equality
components. The two later templates in that menu were unnecessary
for the lower bound. [Witness and search receipts](../../results/work/W106/lower15_wide_eye.json).

The independent four-column join retained 87,174 two-edge rows and
reached its 150 CPU-second cap after 3,682,415 last-column trials,
with zero coloring leaves. Both supplied-anchor controls returned
15-edge witnesses. The join code now continues past uncolorable
leaves. The recorded capped run never reached that branch.
[Independent join receipt](../../results/work/W106/join15_eye.json).

For the remaining 16-edge matching-deletion graph, the two types of
15-edge proper subgraph have deletion orbits of size four and 12.
The first yielded another 15-map witness, on 358 arrows, in 0.612
CPU seconds. The second capped at 150 seconds. The first witness
failed all 12 one-edge additions and both exact repairs through
radius seven. The two repairs each exhausted 16,384 released-slot
sets across radii 0–7. Those exact results apply to the observed
assignment neighborhoods. [Proper-subgraph runs](../../results/work/W106/proper16_eye.json) ·
[Wider local repair](../../results/work/W106/repair16_wide_eye.json).

### Ten charts

The saved W075 ten-chart witness replayed all 440 arrows. Its graph
contains the triangle on charts 0, 2 and 5. The unique maximum cut
retains 15 edges. All five anchored cross-edge refills exhausted
through radius three in 0.568 CPU seconds total. Their negative
result covers the tested starts and radii.
[Anchored ten-chart attempts](../../results/work/W106/ten_eye.json).

Independent restart construction reached its 90, 90 and 60 CPU-second
caps on the 5-by-5, 4-by-6 and 3-by-7 splits, with compatible prefixes
of 15, 14 and 14 maps. The three unsupplied plants also capped.
Each solved when supplied 15 planted placements, with 440 arrows
replayed. [Restart results](../../results/work/W106/build10_eye.json).

The graph obstructions exclude all 1,330 labeled 3-by-7 graphs.
In 1,120 of them two rows share six columns. The other 210 have
two rows sharing five columns and a third touching at least three
of those common columns. For 4-by-6, two graph enumerations agree
on 5,760 of the 134,596 labeled graphs surviving the motif tests.
The survivors form three relabeling classes of sizes 4,320, 360
and 1,080. Their fixed-slot searches exhausted in 71.418, 17.412
and 16.972 CPU seconds with zero coloring leaves. All three
supplied-anchor controls replayed 440 arrows. The independent
zero-intersection join covered 13,898,880 potential last-column
assignments before capping at 110 CPU seconds. The independent
two-column replay on all three classes capped at 130 CPU seconds
after 24,086 class-specific consistent row pairs. None of those
pairs had both outside-column attachment domains nonempty.
Its three controls replayed every arrow. The 4-by-6 classes
remain UNKNOWN under the fixed independent-replay rule.
[Graph classification](../../results/work/W106/ten_topology_classes.json) ·
[Fixed-slot receipts](../../results/work/W106/ten_class_eye.json) ·
[Independent two-column replay](../../results/work/W106/join18_eye.json).

## Limits

The results apply to the 18 saved forward maps, with one constant
transition per map and every arrow in a retained map enforced.
The capacity result allows omission of whole maps. The witness
supplies charts and oriented slots for the retained maps.
Nine-chart nonbipartite assignments and changes to the passage-map
premise remain open. The only Eye inputs were the saved map artifacts.
The task performed no plaintext recovery or gate trial.
The primary decision and independent proof completed. The
remaining 16-map capacity question and the unclosed ten-chart
partitions reached their bounded follow-up limits.

## Next

Use a full-column decomposition on the remaining 16-edge topology
to try for an exact 15-versus-16 capacity decision. Budget 60–90
minutes for the encoding, controls and a bounded search.

WORK_SUMMARY id=W106 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
