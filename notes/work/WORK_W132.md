# W132 — Decide the sixteen-map limit for nine bipartite charts (Codex worker, GPT-6.2 Sol, 2026-12-03T16:18:31Z–2026-12-03T16:43:49Z UTC)

## Result

Nine bipartite charts can realize exactly **15** of the 18 saved passage maps under W106’s model.
Two searches exhausted all 48,960 full-column orbits of the remaining sixteen-edge graph.
A third proof needs only 16 of its 18 elementary squares. Dropping any one of those 16 admits a placement that passes the remaining square checks.
At capacity in the matching-deletion graph, an edge of the full column has to be omitted.
The plaintext and the capacity of nonbipartite nine-chart layouts remain open.

## Test as fixed before running

Fixed 2026-12-03T16:20:20Z. W106 left the nine-chart bipartite capacity at 15 or
16. It verified a 15-map witness, excluded the other 16-edge topology,
and capped on the K4,5 graph with a four-edge matching deleted. Its
two-row anchors and proper-subgraph repairs did not exhaust this graph.
W075 and idea I2239-7 motivate the chart model. The new test covers the
remaining topology using its one full column as separator.

Reconstruct the 18 forward partial maps using the zero-based body
intervals in the passage atlas (omit the first trigram of each message).
Use the literal CSV values in natural message order and cross-check
with JSON values, then check every reconstructed map against W106's
saved directions and arrow sets. The alphabet is 0 through 82. In
slot (row, column), choice 2*i applies map i row to column and 2*i+1
applies its inverse. Each map ID can be used once. Charts are
bijections and every retained arrow x to y requires equal palette
labels at its chart endpoints.

Order deficient columns by their missing row. Sorting the four distinct
oriented choices in the full column gives one representative per
simultaneous row and deficient-column permutation. Cover all
choose(18,4)*2^4 = 48,960 representatives in lexicographic order.
For each deficient column, enumerate its three oriented assignments
with distinct unused IDs. Cache support by the three full-column
choices on its rows. Require all three squares with the full column
and exact equality closure within those five charts. Filter the cached
supports by the remaining fourth full-column map. Join the four lists
by smallest remaining domain first, breaking ties on the missing row.
Use unused-map masks, square support on shared rows, and rollback
equality closure on all placed arrows. At every complete collision-free
assignment test exact injective palette completion with the full
column fixed to identity up to a common relabeling. Record one coverage
line per completed full-column orbit with its support counts, search
counts and outcome. A capped orbit has no exhaustion credit.

Controls before the main search: exhaustive order-3 checks by direct
support enumeration and explicit chart permutations on the analogous
three-row matching-deletion graph, with both feasible and conflicting
cases. Include a collision-free assignment requiring the palette
test. Generate two fresh order-83 plants on the full topology, seeds
132001 and 132002, using the first 16 W106 domain sizes and independently
drawn size-27 and size-25 decoys. Shuffle the map IDs and verify their
known charts. Run the same search blind, and replay with the intended
full column supplied. Independently check the square table by the
W106 four-step arrow-walk audit. Independently replay the transposed
topology on the tiny controls and at least the first full-column class
having all four support lists nonempty (use the first class if none
does). Use physical directed walks to check collision witnesses, and
inverse-permutation replay of every arrow for any completed charts.

A verified 16-map witness decides the capacity at 16 and stops the
search. Exact exhaustion with independently checked decisive pruning
and orbit coverage decides 15. Any uncovered orbit, capped coloring
or unresolved validation retains 15–16. If the primary run exhausts,
independently re-enumerate the support and join with a different
traversal to the extent allowed by the cap. This finite feasibility
test uses one topology and no statistical endpoint. Synthetic controls
validate the implementations. No plaintext or cipher-key recovery is
part of the protocol.

Control details fixed 2026-12-03T16:26:30Z before generating any fixtures.
Use six order-3 random full-permutation packets (seeds 132101–132106)
and six order-3 planted partial-map packets (132111–132116), each with
two decoys and a supplied full column. Also exhaust all full-column
orbits for a nine-map order-3 negative containing one full transposition
and eight full identities, and for its all-identity positive companion.
The negative has no bridge on which to place the only odd edge.
For the palette-only negative, embed the W106 two-color obstruction in
a square, give every edge of that square the third-label identity arrow,
and leave the five other maps empty. Fix all slots on this diagnostic.
Compare exact support lists with direct enumeration and graph walks,
and compare feasibility with explicit permutations and distinct-map
matching. Both full-size decoys and both plant placements are independent
of the solver. Each blind run gets up to 15 CPU seconds and each
supplied-column replay up to five. A blind cap will be recorded, with
supplied replay still required. Transposed tiny verification uses the
same exact support-list comparison.

Use at most 2,400 aggregate CPU seconds across controls, search and
verification. Allocate up to 100 CPU seconds to controls, up to 1,650
to the primary eye run, and the unused balance to independent replay
and verification. Use at most two heavy processes. Owned paths are
this note, scripts/work/W132/, results/work/W132/ and generated/work_W132/.

### Follow-up 1 — Can the squares alone certify the upper bound?

Fixed 2026-12-03T16:29:32Z after both traversal searches exhausted. Keep the
same maps and full-column orbits. Drop every equality constraint except
those checked by elementary squares, and drop palette completion. Use
the independently byte-checked catalog to build oriented three-map
lists using only the 12 squares through the full column. Compare their
fingerprints with the main coverage. Join with disjoint map IDs across
all six pairs of deficient columns. For each pair optionally require
its one additional square. Use a fixed pair/half join with bitsets
and allow all 64 subsets of the six squares, grouped under simultaneous
row and deficient-column permutation. Test all members of each group
because sorting the anchor can move the selected squares.

Exhaust the full six-square relaxation or save its first surviving
assignment and independently traverse its original arrows. For each
other group, stop at the first square-valid assignment for any member,
or exhaust the group. Replay each saved assignment by explicit directed
composition on all required squares and direct map-ID checks. These are
relaxation witnesses. Only full arrow and palette replay can certify a
16-map layout. A negative in the relaxation independently proves the
upper bound without transitive closure or any palette assumption beyond
injectivity. A group that caps stays UNKNOWN. Compare the bitset join
against literal exhaustive tuples on deterministic small domains
(seeds 132201–132264), check the order-3 identity and single-transposition
benchmarks, and give the follow-up at most 300 CPU seconds.

### Follow-up 2 — Is the sixteen-square certificate irredundant?

Fixed 2026-12-03T16:33:01Z after Follow-up 1 excluded the four-cross-square
triangle-with-pendant pattern and found a feasible projection for every
three-cross-square pattern. Keep that four-square pattern and drop one
of the 12 full-column squares. Enumerate the resulting mask pairs
modulo simultaneous row and deficient-column permutation. Test all
labeled representatives on canonical full-column assignments, with
global disjoint IDs as in Follow-up 1. Stop a group at its first
assignment or exhaust it. Replay each witness by direct arrow
composition, including a collision walk in the dropped square. If all
groups have witnesses, the 16-square set is irredundant by inclusion.
An exhausted group would give a 15-square certificate. A cap stays
UNKNOWN. Keep this to single deletions from the proven set. This test
does not determine the minimum over arbitrary subsets of all 18 squares.

Before that search, check reduced support lists against literal
enumeration over the full column of each of the two order-83 plants,
then require witnesses in all mask groups on their supplied column.
Use at most 650 CPU seconds for this follow-up, still within the
2,400-second aggregate cap.

### Follow-up 3 — Can a fifteen-map witness retain the full column?

Fixed 2026-12-03T16:36:26Z after all seven anchored-square deletion groups
gave relaxation witnesses. W106 attained 15 in the matching-deletion
topology by omitting one full-column edge. W106's other proper-subgraph
orbit, which omits one deficient-column edge, capped. Test that orbit
with the same separator, leaving (row 0, deficient column 1) vacant
in addition to the four matching deletions. The only remaining
symmetry swaps rows 2 and 3 with their deficient columns. Enumerate
all distinct oriented full-column assignments with the third choice
less than the fourth. Use one two-map support list and three
three-map lists. The placement leaves three of the 18 maps unused.

Generate a fresh order-83 positive on this graph at seed 132301 with
the first 15 W106 domain sizes and decoys of sizes 27, 25 and 23.
Require a supplied-column replay and run the same search blind.
Verify any eye witness with fresh physical graph traversal and
inverse-permutation replay. Stop at a verified witness. Cap this
follow-up at 180 CPU seconds. A cap or a negative without independent
coverage leaves feasibility of this particular subgraph UNKNOWN.
The capacity proof above does not depend on this follow-up.

The proper-graph replay was fixed 2026-12-03T16:38:45Z after that search
exhausted without a coloring leaf. Use only its 14 elementary squares
and distinct map IDs to enumerate every square-valid complete placement
independently. Compare orbit coverage and support fingerprints with
the primary proof. On all complete placements that pass the square
screen, walk the physical arrow graph and retain a conflict walk or
test exact palette completion. First compare support and a known
square-valid placement on the proper-graph plant. Use the remaining
share of the same 180-second budget. Report a capped or incompletely
walked placement as UNKNOWN.

## What was run

Reconstructed 18 forward maps from 1,036 trigrams in natural message
order. The 515 aligned positions give 440 distinct arrows. Every CSV
value agrees with the JSON value at its physical position, and every
derived map matches the saved arrow set. All 18 maps have a nonidentity
arrow. The 153 map pairs have a conflict in each relative orientation,
so different maps need distinct unordered chart pairs. The lower
bound uses W106’s saved 359-arrow witness, independently verified
against the reconstructed maps. It omits P10, P11 and P15.

The commands below run from the repository root. The compact receipts
give the SHA-256 and sizes of the bulk checkpoints where applicable.
Per-orbit checkpoints, square catalogs, and native executables are
generated under `generated/work_W132/`, with a local ignore file.

```sh
mkdir -p scripts/work/W132 results/work/W132 generated/work_W132
printf '*\n' > generated/work_W132/.gitignore
for source in separator walk projection drop_square proper_replay
do
  xcrun clang++ -O3 -std=c++20 "scripts/work/W132/$source.cpp" -o "generated/work_W132/$source"
done
xcrun clang++ -O3 -std=c++20 scripts/work/W106/cycle_audit.cpp -o generated/work_W132/cycle_audit
python3 -B scripts/work/W132/screen.py controls
python3 -B scripts/work/W132/screen.py eye
python3 -B scripts/work/W132/projection_audit.py
python3 -B scripts/work/W132/drop_audit.py
python3 -B scripts/work/W132/proper_audit.py
python3 -B scripts/work/W132/proper_replay.py
```

| Stage | Measured CPU seconds | Receipt |
| --- | ---: | --- |
| Frozen controls, main search, catalog audit and transposed replay | 42.30 | [Controls](../../results/work/W132/controls.json), [Eye](../../results/work/W132/eye.json) |
| Square-only projection | 4.00 | [Projection](../../results/work/W132/projection.json) |
| Single-square deletions | 3.22 | [Deletions](../../results/work/W132/drop_square.json) |
| Proper graph preserving the full column | 42.98 | [Proper graph](../../results/work/W132/proper.json) |
| Independent proper-graph replay and saved 358-arrow witness check | 28.98 | [Proper-graph replay](../../results/work/W132/proper_replay.json) |

The completed phases and the two final square-proof regenerations used
about 128.46 CPU seconds. There were no capped eye runs. Compilation
and short implementation diagnostics are outside that measured sum.

## Results

### Exact nine-chart capacity

| Search | Full-column orbits | With four nonempty support lists | Collision-free complete placements | Native CPU seconds |
| --- | ---: | ---: | ---: | ---: |
| Separator with rollback equality | 48,960 | 18,309 | 0 | 2.19 |
| Transposed graph with literal arrow walks | 48,960 | 18,309 | 0 | 12.92 |
| Square-only join for all 18 elementary squares | 48,960 | 18,309 | 0 square-valid placements | 0.76 |

The two complete coverage files matched on per-orbit support
fingerprints and outcomes. The first populated class was
`[0,2,5,7]` in oriented-choice notation. Its four support lists
contained 28, 3, 98 and 24 placements, and both methods exhausted it.
For example, the transposed verifier independently followed the
directed arrows `(3,5) → (6,23) → (4,19) → (5,40) → (3,65)`.
The first and last vertices belong to the same chart and carry
different labels, so that assignment cannot have bijective charts.
The W106 directed-composition audit matched every byte of the
587,520-entry square catalog, including all 35,940 viable entries.

Sorting the full-column choices is valid because permuting rows
simultaneously permutes their missing columns. Each full-column
assignment uses four different map IDs, so the 24 permutations
have one sorted representative. Every feasible placement projects
to a supported assignment on each deficient column. Two distinct
labels of the same chart in an equality component forbid an
injective chart. The transposed join recomputed these components
from physical arrows in a different column order, without the
primary search’s cross-column square prune.

The order-3 checks covered 15 packets, 136,906 exact support entries,
and explicit chart-and-map matching. The single-transposition case
exhausted all 672 orbits, and the fixed palette diagnostic reached
one collision-free leaf that both implementations rejected at
coloring. Both order-83 plants yielded verified blind witnesses
after 273 and 13 full-column orbits. Each also passed the
supplied-column and transposed runs. The blind witnesses replayed
387 arrows each, and the supplied-column witnesses replayed
388 arrows each.

W106 excluded the remaining graph classes at sixteen edges. Combining
those exclusions, the matching-deletion exhaustion here, and the
verified lower bound settles the capacity at exactly 15. [W106](WORK_W106.md)

### Square certificate

The four deficient columns are numbered by the missing row, from
0 to 3. All 12 elementary squares through the full column, plus the
four cross-column squares `01, 02, 03, 12`, already forbid any
distinct-map placement. The cross-column pairs form a triangle and
one edge attaching the fourth column. The six-cross-square and
five-cross-square groups also exhausted. The other four-square
group, a four-cycle, and every smaller cross-square group had
replayable square-valid placements. The bitset join matched
explicit enumeration on 4,096 tiny queries, including 3,228
negative queries.

Deleting one full-column square from the 16-square certificate gives
144 labeled mask pairs across seven symmetry groups. Each group had
a placement that passed all 15 retained squares and failed the
deleted square by a directly replayed four-arrow walk. The two
order-83 controls matched all 24 reduced support lists and their
6,894 exact entries. Deleting any one of the four cross-column
squares leaves one of the three-cross-square groups already
shown feasible. This proves irredundancy of this certificate
using elementary squares and distinct IDs.

### Fifteen maps with the full column retained

The primary search exhausted 587,520 full-column orbits on the
other 15-edge subgraph of the matching-deletion graph. The independent
14-square replay matched all 587,520 support fingerprints. Exactly
339 complete placements passed the 14 elementary-square checks.
Each has an equality collision, with 335 six-arrow and four
eight-arrow conflict walks. None reached palette completion.
The order-83 plant passed blind and supplied-column replay, and the
square replay included the known supplied witness among its 13
placements.

The earlier W106 witness in this parent graph independently
replayed all 358 arrows after omitting a full-column edge. It
omits P09, P11 and P16. Thus the matching-deletion parent attains
15 maps, but preserving its four-edge column prevents attaining
that capacity.

## Limits

The decision applies to the 18 fixed partial bijections, with one
constant directed transition per retained map, bijective charts and
all of its arrows enforced. The result uses the original body
coordinates and treats whole maps as the units of omission.
Nonbipartite chart graphs, variable transitions, other windows, the
cipher and any plaintext interpretation remain open. No plaintext
outputs were generated or selected. The square proof is irredundant
within its chosen set. The global minimum over other subsets of all
18 squares was outside this test.

## Next

The capacity and both single-edge deletions of the remaining
topology are decided. Further searches of these same assignments
would repeat those conclusions.

WORK_SUMMARY id=W132 verdict=NOTHING readable=no gate=none eye_data=yes minutes=25
