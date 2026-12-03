# W075 — Test three shared charts against the saved passage maps (Codex worker, GPT-6.2 Sol, 2026-12-03T10:59:06Z–2026-12-03T11:49:51Z UTC)

## Result

Three shared charts cannot reproduce the 18 saved passage maps.
Eight charts are also infeasible, and ten charts reproduce all 440 arrows exactly.
Whether nine charts suffice remains open. Any nine-chart solution must avoid a four-chart clique.
Three charts can explain at most three of the saved maps, and that maximum is attained.
The result concerns the saved relabellings and yields no plaintext.

## Test as fixed before running

Fixed 2026-12-03T11:00:28Z. Test exactly the 18 forward partial maps in
`results/passage_map_group_structure_20261029/EYE_STRUCTURE.json`. Rebuild each
map from consecutive vertices of its paths and from the directed edges around
its cycles, including fixed points. Compare with the saved `MAPS.json` in the
same directory through a separate reader before accepting any Eye conclusion.
The alphabet is `0..82`. Each map picks one ordered pair of charts, shared by
all its arrows. There are no additional copy ties, no constraints by message or
offset, and no new window selections. No raw or derived Eye stream is needed.

The earlier passage-map report gives a global bound of 3–19 from
noncommutation and an independent completion per map. Its 18-class star
packing shares one common source chart. The ledger, research map and old script
show no arbitrary source/target assignment test. The prior star result also
suggests a stronger counting certificate: if its 18 maps are pairwise
incompatible within a transition and all are nonidentity, then every chart
system must supply 18 distinct ordered pairs. Independently check this directly
on the saved forward arrows, recording one conflicting pair of arrows per map
pair and one nonidentity arrow per map.

The primary search has three charts, with `q0` fixed to the identity and the
earliest nonidentity map fixed to `0→1`. Chart names may be permuted to put that
map on `0→1`, then all chart values may be relabelled by the inverse of the
new `q0`. Identity restrictions may use diagonal chart pairs. For each
candidate pair, take the equality closure of `qi(x)=qj(y)` and discard any
component with two different labels of one chart. Branch on the remaining map
with the fewest legal pairs, breaking ties in map order, and try pairs in
lexicographic order. At complete assignments assign distinct colors to
components meeting a chart, with chart 0 anchoring its colors to its labels.
For three charts all components meeting two or more charts mutually conflict.
Use each anchor color as fixed, assign unused colors to unanchored components
meeting two charts, then independently fill singleton components in each chart.
This completion succeeds exactly when the number of components meeting at
least two charts is no more than the alphabet size.

Controls precede the Eye run. On order 4 compare against the complete direct
oracle over `(4!)² = 576` chart pairs with `q0=id`. Use all multisets of up to
two partial injections, including the empty map, and all three-map multisets
of full permutations. Include a separate order-4 completion control in which
collision-free equality components cannot all be colored. For order 83,
seed 75083 generates a plant of 18 restrictions on three charts, cycling the
six off-diagonal pairs three times, with domain sizes
`22,20,21,22,20,25,25,25,27,23,30,25,25,25,28,25,25,27`. A negative control uses
those same sizes and 18 distinct cyclic translations on domains sharing label
0. Require exact agreement on all finite cases, all arrows of the planted and
recovered charts to replay, and the negative control to be infeasible.

The menu contains one three-chart family on the saved maps, plus exact
ordered-pair counting. These are deterministic endpoints. Success is an explicit set of
three bijections and pair assignments, with every arrow independently replayed
via `qj` inverse composed with `qi`. Failure requires checked exhaustive
infeasibility or a finite independently checked obstruction. A cap, control
failure, or unresolved disagreement is UNKNOWN. Apply the 1,200 CPU-second
total cap to the chart searches, including follow-ups, with at most two heavy
processes and isolated W075 outputs. This is a feasibility test of selected
passage maps, with no cipher-key fit or language judgment.

### Follow-up 1 — When can two maps share an unordered pair of charts?

Fixed 2026-12-03T11:03:20Z after the primary three-chart result. The ordered
pair count leaves open whether distinct maps can use the two directions of
the same chart pair. For each of the 153 pairs of different maps, test
whether the first map and the inverse of the second can be contained in one
partial bijection. Record either a collision or their compatible union.
Because all forward pairs conflict, at most two maps can use an unordered
chart pair. Pairs of maps that share an unordered chart pair must form a
matching in the graph of inverse compatibility. If its maximum size is M,
the lower bound is the smallest k with `k(k−1)/2 ≥ 18−M`.

Compute maximum matching by a bitmask recurrence and independently verify
the obstruction using a union of arrow sets and a disjoint-pair enumeration
on the graph's components. Use 1,024 seeded independent bijections from each
map's exact source set to its exact target set as a conditional matched null.
The single statistical endpoint is M, right-tailed, seed 75084, inclusive
add-one rank, with p ≤ .05 for an excess of reusable unordered pairs. Its
interpretation is limited to this pairing law on the selected supports.
The lower-bound certificate is exact regardless of the null. The 83-label
plant and negative control both run through the pair checks, plus direct
matching checks against exhaustive enumeration of every order-4 simple
graph. A disagreement invalidates the corresponding conclusion.

### Follow-up 2 — Can the new seven-chart lower bound be attained?

Fixed 2026-12-03T11:05:09Z after the reverse-pair result. Each of the 18 maps
requires its own unordered chart pair. At seven charts any solution has
the simple transition graph K7 with exactly three edges deleted. Enumerate
every unlabeled deletion pattern by trying all three-edge sets and
quotienting by chart relabeling. Search each resulting graph for a bijection
from its 18 edge slots to the 18 saved maps, in both orientations. Gauge
`q0=id`. For the earliest map, quotient its oriented slot by automorphisms
of that particular graph, retaining one representative per orbit.

Use collision tests on every partial assignment. Precompute allowed oriented
three-edge assignments on each template triangle by equality closure. These
are necessary constraints inside the whole graph. Propagate triangle support,
map uniqueness, and collisions with the already fixed slots. Search any
remaining domains exhaustively, then color the actual components with distinct
colors in each chart and the chart 0 colors fixed. Use one native process,
up to 120 CPU seconds per graph (600 total). Require an all-arrow Python
replay for any witness, a second exact route for any new exclusion, and
UNKNOWN for any capped template relevant to the overall decision.

Validate the template enumeration independently by brute deletion-set
classification. Compare the search against full-chart enumeration on all
order-4 simple graph shapes with up to three edges for deterministic
small planted and arbitrary restrictions, six of each per graph. Also run a
seven-chart plant with the Eye domain sizes on the first complete-minus-three
graph. The plant uses seed 75085 for independent charts, a shuffled map
order and direction, and one shared random list of planted colors truncated
to the required size per map. This tests the full scale with stronger planted
overlaps than the Eye packet. Fix these control details at 2026-12-03T11:08:17Z,
before executing this follow-up. A positive may
use any valid witness. Exhaustion of the exact chart-coloring or slot search
is only credited if its exclusion can be independently checked. The menu
has five possible seven-chart topologies if the enumeration confirms the
five three-edge graph types. No significance test is attached to this search.

### Follow-up 3 — Independent triangle certificate and the eight-chart case

Fixed 2026-12-03T11:10:41Z after all five native seven-chart searches stopped
at their roots. Independently build an explicit undirected graph of the
equality statements for each of the `C(18,3) × 8 = 6,528` ordered-orientation
representatives (map IDs sorted on triangle slots 01, 12, 02). Check
components by traversal without using the native solver. Every triangle of
any feasible chart graph must use one of the resulting unordered triples.
For each map, a matching in the pairs of other maps in its allowed triples
upper-bounds the number of compatible triangles that can use its chart
edge. Distinct graph triangles sharing an edge share no other edge. Check
the bound by enumerating disjoint partner pairs and independently replay
every admitted triple by chart completion. Check the native oriented count
after multiplying the representative count by six.

For k=7 and k=8 enumerate all simple k-vertex graphs with 18 edges. Their
sorted edge triangle counts must be dominated entrywise by the sorted map
capacities, and their number of triangles cannot exceed the number of
allowed unordered triples. If every graph fails, this is a finite
obstruction. For any topology that passes both filters, preserve its count
and treat feasibility as open unless a separate exact search or explicit
witness resolves it. Replay by independent Python triangle counts on all
7-vertex graphs, all simple graphs of order 4 and 6, and every surviving
8-vertex graph. The 8-vertex enumeration uses one native process capped
at 60 CPU seconds. This is a deterministic check of two graph orders.

### Follow-up 4 — Replay the eight-chart exclusion and build an upper bound

Fixed 2026-12-03T11:13:36Z after the eight-chart enumeration. First compute
the largest collection of allowed triples in which no pair of map IDs
occurs twice, by checking every subset of the admitted triples. Two distinct
triangles in a simple graph cannot share two edges. Independently enumerate
the eight-chart graph decision by adding edges recursively and updating only
the triangles created by each addition. Prune when the number of triangles
or edge triangle incidences exceeds the certified capacities, which cannot
decrease when more edges are added. Count every pruned completion by its
binomial multiplicity and require the sum to equal `C(28,18)`. Compare the
two graph enumerators for every 4- and 6-vertex graph. Allow 60 CPU seconds
for this replay.

Then seek an explicit upper bound on the same saved arrows with k=9 through
13. Use each unordered chart pair at most once, as required by the two
pairwise obstructions. Search in ascending k, with deterministic seeded
restarts, incremental collision checks and exact component coloring of each
full placement. Try up to 60 CPU seconds per k, stopping at the first valid
all-arrow witness. Save the largest fully collision-free prefix at every
capped k as a diagnostic only. Require independent replay of any witness
and at least one planted order-83 positive with 18 maps on distinct edges.
A cap in this constructive search leaves feasibility UNKNOWN. If none of
the five k values is attained, the historic upper bound 19 stays in force.

Construction settings fixed 2026-12-03T11:15:22Z. Use seed `75086+k`, a
600-node restart limit and one native worker. Fix map 0 to `0→1` and
introduce unused charts in numeric order. Pick the map with the fewest
surviving pairs from a shuffled six-map sample until six or fewer maps
remain, then consider all. Rank candidate placements by the increase in the
sum of pairwise vertex counts within equality components, chart degrees and
seeded jitter. Alternate full restarts with a randomly retained fragment of
the best prefix. Give exact component coloring at most 0.25 CPU seconds
per complete layout within the same overall cap. Precheck seeded order-83
plants with shared colors at k=9 and independently sampled colors at k=12,
30 CPU seconds each. At least one must return an exact witness before the
Eye construction starts.

### Follow-up 5 — Try to repair a merged ten-chart witness at nine charts

Fixed 2026-12-03T11:20:25Z after the ten-chart witness replayed. Merge each
of its 45 chart pairs in lexicographic order. For each merged template,
search radii 0 through 6 in number of map-to-pair assignments changed, with
240 CPU seconds shared across all merges and radii. When fixed placements
contain a self-loop, a repeated unordered pair, or an equality path joining
distinct labels in one chart, at least one map on the obstruction must move.
Branch on those map IDs. Once the part kept in place has no collision,
enumerate the moved maps' new pairs and complete the coloring. If it fails,
continue trying extra moves within the radius. Cache revisited kept-map
sets separately for each merge and radius. Verify any resulting nine-chart
witness through the independent all-arrow inverse-permutation replay.

Use seeded nine-chart controls split across ten charts, with 0, 1, 2 and 3
additional assignments perturbed and known nine-chart witnesses retained.
Control details fixed 2026-12-03T11:22:32Z. Use seeds 75087–75090 and
distinct edge slots in a 4-by-5 bipartite graph. Split the chart of greatest
degree (breaking ties by ID) across two copies and reverse the selected
number of map orientations. Give each control 15 CPU seconds.
Require the repair to find a valid witness within the corresponding radius
on each control before testing the Eye witness. A completed radius rules out
only that neighborhood of the saved ten-chart construction. A cap leaves
the corresponding neighborhood and global nine-chart feasibility UNKNOWN.

### Follow-up 6 — Search nine-chart layouts with temporary collisions

Fixed 2026-12-03T11:24:05Z after all 45 merges exhausted radius six. Most
placements fail before coloring in exact search. To move between distinct
placement neighborhoods, temporarily allow collisions, while keeping all
18 unordered pairs distinct. Minimize `C + P/4096`, where C sums, over
components, their vertex count minus their distinct-chart count, and P is
the sum of the numbers of vertex pairs within components. The same candidate
passes only if C is zero, the components can be colored, and all 440 arrows
replay through the charts. Recompute C by Python graph traversal on the best
reported layout even when it fails.

Use eight Metropolis replicas in one process, temperatures
`.12,.26,.50,.90,1.5,2.4,4,7`, and seed 75091. Propose orientation flips,
relocations, swaps, and endpoint exchanges, with exchanges of adjacent
replicas every 64 sweeps and restarts every 8,192 sweeps. Seed with the
45 merged ten-chart templates and the best nine-chart placement from the
first construction, greedily filling unplaced maps by the same cost.
Also use random complete seeds. Cap the Eye search at 240 CPU seconds,
including exact coloring with a 0.25 CPU-second limit per layout. Test three
fresh nine-chart plants, seeds 75092–75094, from partial maps on 18 distinct
edges. Seed each control with three reversed map orientations from its
known valid layout and a random complete seed. Require all three to yield a
valid witness within 15 CPU seconds each before the Eye run. If capped,
report the best C as a diagnostic and leave nine-chart feasibility UNKNOWN.

### Follow-up 7 — How many of the 18 maps can three charts explain?

Fixed 2026-12-03T11:28:24Z. Reuse the complete triangle catalog and pair
certificates. At most three maps can use three charts because each unordered
pair is unique. Any two maps can use separate edges of a three-chart tree.
Every triple must use a triangle, so the existing catalog decides the
entire three-map subset menu without a further fitted search. Publish charts
for the lexicographically first feasible triple. For the first infeasible
triple, find and replay an equality path joining different labels in one
chart in each of the eight orientations. Check every path step against
the saved arrows. This gives a small obstruction certificate and the exact
minimum number of maps that must be omitted to obtain three-chart feasibility.

### Follow-up 8 — Summarize the eight-chart obstruction by degree profiles

Fixed 2026-12-03T11:30:04Z. Reuse the certified eight-triangle packing cap
and temporarily remove edge incidence capacity limits from the completed
eight-chart graph enumeration. Group all remaining graphs by their sorted
edge triangle incidences. Use a threshold t for each profile at which the
number of graph edges requiring at least t triangles exceeds the number of
maps capable of belonging to at least t compatible triangles. Publish the
profile multiplicities and these simpler counting obstructions. Check the
total at most eight triangles with the independent recursive enumerator.
This audits the existing exclusion and introduces no statistical endpoint.
At 2026-12-03T11:31:01Z the count 2,310 suggested a concrete description.
Independently generate all balanced complete bipartite graphs on eight
vertices with two internal edges added. If all are distinct, have exactly
eight triangles and account for all 2,310 graphs, the structural description
follows from the already checked enumeration total.

### Follow-up 9 — Exact checks around the best nine-chart layout

Fixed 2026-12-03T11:34:16Z after the collision search capped at C=8.
Use that complete nine-chart layout as a new repair template, without first
merging any charts. Run the same conflict-path repair for radii 0–10 with
180 CPU seconds. Independently reverify the final placement on success.

The layout contains a four-chart clique, whose four faces would require
four compatible triples covering six maps twice each with every pair of
faces sharing one map. Enumerate these subsets of the 11 compatible triples.
For each resulting six-map set, test all six-slot placements on K4 in
both orientations and complete the coloring if possible. Use the existing
fixed-graph solver with up to 10 CPU seconds per such set. Verify every
resulting witness against the arrows. Any satisfiable four-chart clique
is a local subconfiguration. Its existence alone cannot decide nine-chart
feasibility.

### Follow-up 10 — Search nine charts with the verified four-chart clique fixed

Fixed 2026-12-03T11:35:43Z. Use the exact six-map K4 witness as the initial
assignment. Retain its oriented chart pairs while allowing the other 12
maps to occupy any of the unused pairs on nine charts. Reuse the incremental
equality closure and exact coloring, including the 0.25 CPU-second limit per
full layout. Do one depth-first pass without per-restart truncation, using
the construction seed and the same order policy. Cap the Eye run at 180
CPU seconds. Replay any full witness. As an anchor control, use the saved
order-83 twelve-chart constructive plant with the first 12 of its verified
placements fixed, cap 15 CPU seconds. Require its full replay before the
Eye run. A negative here applies only to the searched anchor and budget.

### Follow-up 11 — Check whether the clique can extend at the graph level

Fixed 2026-12-03T11:38:19Z. Independently enumerate which assignments of the
six clique maps to its edges fit the four unordered triangle faces. Compare
them with all chart renamings of the verified clique. For a nine-chart
graph with that clique, any other chart adjacent to two clique charts
creates another triangle sharing their clique edge. Enumerate outside
neighborhoods that have support for every such triangle, sort their
neighborhoods to quotient outside-chart naming, and enumerate all
remaining outside-to-outside edges that bring the total to 18.

Discard a graph only for a necessary condition from the same existing
triangle catalog. Enforce the eight-triangle packing cap, per-edge
triangle capacities and a common injective map assignment across all its
triangle slots, using unordered triples. This test deliberately ignores
orientation and the other arrow equalities. Require the graph enumerator
to include the known valid synthetic clique expansion and its triangle
assignment to replay under that synthetic catalog. Cap the Eye run at
60 CPU seconds. If no graph survives this necessary test, a nine-chart
solution cannot contain a K4; any survivor still needs physical replay.

### Follow-up 12 — Apply directions and arrow closure to the clique extensions

Fixed 2026-12-03T11:41:05Z after 2,328 shapes survived the unordered test.
Generate the oriented triangle table by relabeling the three chart vertices
of each admitted representative. Check that the fixed clique has exactly
the recorded legal orientation on its fixed edge IDs. For every shape
surviving the previous necessary test, enumerate consistent oriented map
assignments across all triangle slots with the clique fixed. Reject any
assignment whose combined equality graph has two labels of the same chart
in one component. Edges outside triangles are free in this screen.

Replay the complete synthetic clique expansion as a positive, and test a
reversed placement on one core edge as a negative. Cap the Eye screen at
120 CPU seconds. If all shapes fail, the nine-chart case with a K4 is
infeasible. If some survive, record the number of oriented partial
assignments and pass the fullest of them to an exact final completion.
Use up to 60 additional CPU seconds overall, at most 5 per assignment,
on the first 12 distinct fullest assignments in deterministic order.
The cap remains within the original aggregate budget. Require all-arrow
replay for any nine-chart witness.

### Follow-up 13 — Exhaust all collision-free clique anchors

Fixed 2026-12-03T11:43:26Z after the 12 largest sampled partial assignments
all exhausted. Freeze the menu at all 428 distinct collision-free oriented
partial assignments from the completed previous enumeration. Replay that
enumeration and retain every such anchor, with the original exterior chart
numbering before deduplication. Use the existing exact free-pair completion
with each anchor fixed, ordered by largest anchor first and then
lexicographically. Give each attempted anchor at most 2 CPU seconds, up to
160 CPU seconds total. Require either an all-arrow witness or complete
exhaustion without a coloring cap before making a decision about the K4
case. Independently replay the necessary orientation table and the refill
search on graph-restricted slots before accepting a new complete exclusion.
Any relevant cap leaves that subclass UNKNOWN.
Replay details fixed at 2026-12-03T11:45:25Z after 424 free-pair refills
exhausted and four capped. Rebuild triangle support by traversing the
equality graph for all 39,168 map-ordered orientation tuples. Enumerate
completion independently for every collision-free oriented anchor in its
original graph, restricting the remaining assignments to that graph's
unused edges. Use explicit graph traversal for each collision test and
branch on the most constrained edge slot. A complete collision-free
assignment stays open until colored and replayed. Give the graph-restricted
refill 80 CPU seconds. Require its collision test to reject an inconsistent
synthetic triangle and to complete the valid planted clique graph
before the Eye run.

## What was run

Run from the repository root with `/usr/bin/python3 -B` and Apple clang 21.
Create `generated/work_W075/` before compiling the native programs with
`c++ -std=c++20 -O3 -Wall -Wextra -Wpedantic`, with build outputs and temporary
files in `generated/work_W075/`. Each native run used one CPU worker.

| Stage | Reproduction from `scripts/work/W075/` | Run scope |
|---|---|---|
| Three charts | `run.py controls --cpu-s 60`, then `run.py eye --cpu-s 120` | 24,755 finite cases, two full-size cases, one Eye packet |
| Reverse pairs | `reverse_pairs.py` | 153 Eye map pairs, 64 finite matching graphs, two full-size controls, 1,024 support-matched shuffles |
| Seven-chart templates | Compile `fixed_graph.cpp` to `fixed_graph`. Run `seven.py controls` and `seven.py eye` | Five templates, 84 finite cases and a seven-chart plant |
| Triangle bound | Compile `triangle_graphs.cpp` to `triangle_graphs`. Run `triangles.py controls` and `triangles.py eye` | 6,528 oriented representatives, 32,832 small graphs and all 7- and 8-chart graphs with 18 edges |
| Independent bound | Compile `triangle_replay.cpp` to `triangle_replay`. Run `triangle_proof.py`, `triangle_proof.py --profiles` and `triangle_proof.py --shape` | Recursive edge enumeration, all 2,048 subsets of compatible triples, independent profile and shape replay |
| Constructive bound | Compile `construct.cpp` to `construct`. Run `construct.py controls` and `construct.py eye` | Nine- and twelve-chart plants, then the Eye search at nine and ten charts |
| Nine-chart local repair | Compile `repair.cpp` to `repair`. Run `repair.py controls` and `repair.py eye` | Four planted controls, 45 merges with radius 0–6 |
| Nine-chart collision search | Compile `anneal.cpp` to `anneal`. Run `anneal.py controls` and `anneal.py eye` | Three plants, then the nine-chart search |
| Three-map subsets | `subsets.py` | 816 triples via the precomputed catalog, explicit positive and negative replays |
| Best nine-chart layout | `repair.py annealed` | Conflict repair through radius 10 at one starting layout |
| Four-chart clique | `four_cliques.py` | 330 four-triple subsets, fixed graph replay of the compatible six-map set |
| Clique extension | `construct.py anchored` and `clique_extension.py` | Search using the compatible clique and enumerate its nine-chart graph extensions |
| Oriented clique extension | `oriented_clique_extension.py` | Direction and arrow closure on triangle-constrained extension graphs |
| Complete clique refill | `oriented_clique_extension.py --exhaust`. Compile `topology_refill.cpp` to `topology_refill`, then run `oriented_clique_extension.py --topology-replay` | 428 free-pair anchor completions and independent refills on 5,574 fixed graphs with anchors |

Receipt files are in [results/work/W075/](../../results/work/W075/).
The input readers agreed on the order, direction and all 440 arrows of the
18 selected maps.

## Results

### Three charts and map pair reuse

The order-4 oracle agreed on all 24,755 cases. There were 1,300 feasible and
1,300 infeasible full-permutation triples. All 22,155 cases with at most two
maps were feasible. The separate order-4 equality closure was collision-free
but uncolorable as designed. On order 83, the three-chart plant replayed all
440 arrows in both its supplied and recovered charts. The translation control
was infeasible. These controls took 7.698 CPU seconds.

The three-chart Eye search was infeasible in six nodes and 235 pair probes,
without reaching a coloring leaf (0.143 CPU seconds for the stage). All
18 maps were nonidentity. All 153 pairs conflict in the same orientation,
which by itself requires at least five charts, since four charts offer only
12 nonidentity directed transitions. All 153 pairs also conflict when one
map is reversed. This leaves 18 required unordered chart pairs, while six
charts have 15, and gives a lower bound of seven.
[Three-chart receipt](../../results/work/W075/eye_three.json),
[reverse-pair certificates](../../results/work/W075/reverse_pairs.json).

The reverse-pair plant yielded 27 compatible pairs and a matching of size
nine. The translation control and 1,024/1,024 fixed-support shuffles each
had matching size zero. The one-sided conditional p-value for an excess of
reusable pairs was 1.000 at menu size one. This comparison took 3.092 CPU
seconds including its controls. The exact lower bound follows from the
pair conflicts.

Any two maps can use the two edges of a three-chart tree, with each map
extended to a full transition. Of the 816 triples, 11 admit a three-chart
triangle and 805 fail. Maps 0, 1 and 2 give a witness on 63 arrows. Maps 0, 1
and 3 give a three-map obstruction, minimal under deletion. For one of its
orientations the arrows equate chart 0 label 4 to chart 1 label 23, then
chart 2 label 3, then chart 0 label 34. All eight orientation certificates
replay. Three charts explain at most three of the 18 maps, and that maximum
is attained. [Subset witnesses](../../results/work/W075/three_chart_subsets.json).

### The nine-chart lower bound

The five seven-chart graph types were independently classified and covered
all 1,330 labeled graphs. All five searches stopped at the root on the
map-to-slot matching constraint after triangle propagation. The native
search agreed with the independent order-4 oracle on 79 feasible and five
infeasible cases. The full seven-chart plant replayed all 440 arrows.
Controls took 9.119 CPU seconds and the five Eye searches about 0.031 CPU
seconds in total. [Seven-chart receipts](../../results/work/W075/seven_eye.json).

Independent graph traversal found exactly 11 compatible triples among
6,528 oriented representatives. The native table gave the corresponding
66 oriented orderings. At most eight of the 11 triples can appear in the
same simple transition graph. The triples sharing maps 0 and 1 can supply
at most one graph triangle, and the same holds for those sharing maps 1 and
4. The exhaustive packing check attains eight. A seven-chart graph with 18
edges has at least 20 triangles.

For eight charts, the first complete enumeration rejected 12,325,320
graphs on total triangle count alone and the other 797,790 on edge
incidences (8.049 CPU seconds). The recursive check used the tighter
eight-triangle packing cap and independently rejected all 13,123,110
graphs (0.986 CPU seconds). Both graph enumerators agreed with all 32,832
small-graph control checks. Only 2,310 eight-chart graphs meet the
eight-triangle cap. An independent construction gives every one of them
by taking a complete four-by-four bipartite graph and adding two internal
edges. Both latter edges belong to four triangles. Map 8 is the sole saved
map with that capacity.
[Triangle catalog](../../results/work/W075/triangles.json),
[independent graph replay](../../results/work/W075/triangle_replay.json),
[incidence profiles](../../results/work/W075/eight_chart_profiles.json),
[graph shape check](../../results/work/W075/eight_chart_shape.json).

### Upper bound and the remaining feasibility question

The construction controls returned a 440-arrow witness at twelve charts
in 0.005 CPU seconds. The nine-chart positive with shared planted colors
capped at 30 CPU seconds after reaching 13 compatible placements. On the
Eye packet, the nine-chart construction reached depth 14 and no full layout
in 60.001 CPU seconds. The ten-chart construction found ten bijections
in 26.362 CPU seconds. Direct inverse-permutation replay checked all 440
arrows and distinct unordered chart pairs. This attains the upper bound.
[Ten-chart witness](../../results/work/W075/construct_eye.json).

Local nine-chart repair handled all four seeded controls at their
corresponding radius. On the Eye witness it exhausted all 45 chart merges
through radius six in 6.172 CPU seconds. It checked 87,238 retained-map
subsets across the radii and 101,466 refill nodes, without reaching a full
collision-free layout. [Local repair receipt](../../results/work/W075/repair_eye.json).

All three collision-search controls replayed 440 arrows. Their starting
layouts had 61–68 excess vertices. The Eye search capped at 240 CPU seconds
after 17,994,292 evaluations. Its best layout still had eight excess
vertices, independently counted by graph traversal. Exact repair of this
layout exhausted radius nine and capped at radius ten after 77,996
retained-map subsets and 180.001 CPU seconds.
[Collision search](../../results/work/W075/anneal_eye.json),
[second local repair](../../results/work/W075/repair_annealed.json).

Of the 330 four-face subsets, one allows an entire four-chart clique on
maps 5, 6, 7, 8, 13 and 16. The clique witness replayed all 152 of their
arrows. The anchored control replayed all 440 arrows. When the six map
placements were fixed on the Eye input, the search extended them to 16
collision-free maps and capped after 5,628,289 nodes and 180.001 CPU
seconds. [Clique witness](../../results/work/W075/four_chart_cliques.json),
[anchored search](../../results/work/W075/anchored_nine.json).

The unordered clique-extension screen tested 129,693 graphs after sorting
outside-chart neighborhoods. It rejected 107,137 on triangle count, 9,433
on capacity and 10,795 on the absence of a common assignment of maps to
triangle edges. This left 2,328 graphs in 24.494 Eye CPU seconds. The
survivors have five, six, seven or eight triangles, with counts 75, 490,
1,244 and 519 respectively. The planted extension passed the topology
and triangle assignment checks. [Unordered extensions](../../results/work/W075/clique_extension.json).

The oriented extension screen considered 9,428 assignments across those
graphs in 31.108 Eye CPU seconds. The 5,574 collision-free assignments
occurred on 923 graphs and gave 428 distinct partial assignments to refit.
Across the 428 free-pair refills, 424 exhausted and four capped, with a
total of 17.061 native CPU seconds. A separate direct traversal rebuilt
the triangle table on all 39,168 ordered orientation tuples. The
graph-restricted replay then exhausted all 5,574 graph and anchor
instances in 169,935 nodes and 43.661 CPU seconds, including the shape
instances corresponding to the four free-pair caps. It passed the planted
positive and inconsistent-triangle controls. Any nine-chart graph
containing a four-chart clique must include one of these instances, so a
nine-chart witness must be K4-free. The overall minimum remains nine or ten.
[Oriented assignments](../../results/work/W075/oriented_clique_extension.json),
[all free-pair refills](../../results/work/W075/clique_anchor_exhaustion.json),
[independent fixed-graph refills](../../results/work/W075/clique_topology_replay.json).

## Limits

The bounds apply to the selected 18 forward partial maps, with one constant
transition for each map and every arrow kept. They leave the source and
target charts unrestricted across maps. A model with within-window chart
changes or a different copy premise could produce a different bound.
The passages were selected and already exposed. The pairing null controls
only the given source and target sets and supplies no independent
significance claim for the selected windows.

The task used saved map artifacts. No cipher key or plaintext was fitted,
no plaintext output was generated, and no recovery-gate trial was run.
The recorded controls, searches and replays took about 954 CPU seconds in
total. The two examined bounds and the K4 exclusion were complete. Testing
the remaining nine-chart graphs calls for a search that can work without
the clique or its triangle assignments.

## Next

Start the K4-free follow-up with the four possible bipartite nine-chart
graphs having 18 edges. Their four-edge cycles provide the first
necessary constraints for a graph-restricted exact slot search. Budget
about 60 minutes for the encoding, controls and bounded pilot.

WORK_SUMMARY id=W075 verdict=NOTHING readable=no gate=none eye_data=yes minutes=51
