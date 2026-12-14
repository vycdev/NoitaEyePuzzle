# W656 — Decide whether three applications undo every letter move (Codex worker, GPT-6, 2026-12-14 03:30:02–03:50:13 UTC)

## Result

Both 27 and 30 rows cover every body and payload step, even with only two fixed sites per row.
Exactly 19 rows suffice and are necessary in either framing. The same minimum holds when no two rows agree anywhere.
Requiring every inverse to be a separate available move raises the minimum to 32. That is an additional assumption.
The three-application rule remains possible. These banks give no plaintext or evidence that the sender used this rule.

## Test as fixed before running

Fixed before E and controls. Batch 32 E only, reusing W634/run.load for corpus.py, JSON physical triangle reconstruction and CSV agreement in natural order. Drop raw zero, use increasing ranks 0–82, retain body 66 or remove it for payloads. Take every within-panel directed adjacency and collapse repeats, never reversals. W426 found 19 arbitrary disjoint permutations, W634 found 32 involutions. Targeted IDEAS and research-map searches for oriented triangles, disjoint 3-cycles, reciprocal banks and order-three permutations found no matching bank test (one order-3 example concerned phase). No inference of letter names, plaintext, probabilities or fitted recovery. This is a deterministic family decision, not a surrogate rank screen.

Test 27 and 30 rows, each unrestricted or with at most two fixed sites. Branch on an uncovered arc, packing a directed triple using three free sites of one row. Prefer covering other demands, prioritize tight endpoints, try greedy first then exact backtracking if needed, 900 CPU seconds total per framing and size. Skip implied cells by verified inclusion. Replay by full permutation cube and lookup for every occurrence, independently from CSV. Certify negatives also with successor-table constraints. A cap is UNKNOWN, only proved impossibility excludes, success leaves the bank open (NOTHING). Check tiny optima by independent exhaustive permutation enumeration for all loopless digraphs through order four and sampled order five. Plant sparse and saturated rows at 27 and 30 (24 each, SHA256 W656|arm|replicate big endian, Python Random), verify supplied witnesses and test construction on sparse demands and saturation at a common vertex, including one excess exit. Include complete dense planted coverage for supplied-row replay. A failed check blocks affected conclusions.

### Follow-up 1 — Sharp minimum and unique row lookup (2026-12-14T03:32:15Z)

The 27-row body witness suggests testing the W426 degree floor. Recompute the maximum distinct successor or predecessor count per framing and seek a bank at that floor, beginning with greedy and allowing local rearrangement. Also require exactly two fixed points per row and no two rows to agree anywhere, including fixed points, as a separate stronger test. Seek nested extensions through size 30. A valid construction plus degree proof certifies the minimum, failure within 900 CPU seconds per size and framing is UNKNOWN. Replay by independent CSV lookup, reject deliberate corruption, and independently check the stronger predicate on a cyclic plant and a duplicated row. No statistical claim.

### Follow-up 2 — Upper endpoints and observed support (2026-12-14T03:33:11Z)

Unique lookup forces all fixed sites across rows to be distinct. Each row fixes at least two, so 41 is the absolute upper bound. Seek an extension of the 19-row witness to 41 (up to 256 attempts, 900 CPU seconds). Independently recount fixed-site multiplicities.

Separately, impose unique lookup, exactly two fixed sites per row, and require **each** nontrivial cycle to contain an observed step. This forbids arbitrary filler and gives an upper bound of floor(distinct steps / 27). Try to attain it and the original 27 and 30 sizes, then all intermediate sizes from 19. Pack oriented paths or complete triangles first, color the resulting blocks into balanced rows, and give single arcs unused third sites. Allow local repairs. Check every cube, column, cycle support and edge, using the same banks for payloads when possible. Control by deleting the sole supporting step of a cycle from a positive instance. At most 900 CPU seconds per size and framing, unresolved means UNKNOWN.

### Follow-up 3 — How many unsupported cycles are forced? (2026-12-14T03:35:27Z)

The deficit at 31 motivates the exact minimum number of unsupported cycles at each size 31–41, with pointwise uniqueness and two fixed sites per row. At each overloaded site with d incident demand arcs (count both directions) and k available slots, at least d−k pairs must share a cycle there. A path saves one cycle and pairs at one vertex. A fully observed triangle saves two and pairs at three, so a discount of one is possible only for a triangle entirely among overloaded vertices. Count these independently by successor intersections and direct enumeration. Seek matching constructions with empty blocks, within 900 CPU seconds per size and framing. Separately finish the 19-row supported construction by choosing the peak degree among endpoints still having unassigned demands. Keep the failed initial search. Check all bounds on tiny graphs against complete successor-table unions.

### Follow-up 4 — Minimum number of moving triangles (2026-12-14T03:35:59Z)

Allow arbitrary overlap across rows and arbitrary fixed sites as in the main test. Minimize total nontrivial cycles, also ask for the smallest possible peak count per row at 19, 27 and 30. Assign each observed arc exactly once. Three assigned arcs in a cycle require an observed directed triangle, so an upper bound M on the number of arc-disjoint such triangles gives a floor ceil((arcs−M)/2). Use independent set on triangle conflicts, paired with a separate upper certificate. Seek matching lower constructions by pairing remaining steps into directed paths, completing singles and coloring balanced rows. Test on tiny exhaustive graphs and verify the resulting banks by the same independent replay. Each unresolved case remains an interval after up to 900 CPU seconds per size and framing. No probability or plaintext claim.

### Follow-up 5 — Distinct moving steps and equal row sizes (2026-12-14T03:39:23Z)

For sparse moves, permit repeated fixed sites but forbid sharing any off-diagonal step. Test the same total minimum and peak bound, and require every moving triangle supported. Then require equal numbers of 3-cycles per row (one permutation conjugacy class), checking every integer count from the peak floor to 27 at 19, 27 and 30 rows. Distinct moving arcs force every fully observed triangle to consume its three demands. In particular a pair of leftover edges cannot close onto an observed arc, and two pairs cannot share a closing arc. Enforce these conditions by matching with forbidden repeated completions, then balanced coloring, independently replaying each result. A cyclic placement control and an inserted duplicate moving step check this predicate. Up to 900 CPU seconds per size and framing, incomplete construction UNKNOWN.

### Follow-up 6 — Must undo also be a single available move? (2026-12-14T03:41:05Z)

This deliberately strengthens W656. Each nonidentity row must have its inverse somewhere in the same bank. Collapse those pairs and discard identity. A pair of rows then covers all directions of disjoint undirected triangles. Maximum neighborhood divided by two, rounded up, lower-bounds the number of pairs. Test whether this bound is sharp with arbitrary fixed sites and with two fixed sites per row by greedily packing disjoint unordered triangles then completing spare triples, with a 900 CPU second cap per framing. Check successor and predecessor lists for all rows, independently count the necessary number of pairs and verify small exhaustive inverse-closed optima. The stronger restriction cannot exclude the original model.

### Follow-up 7 — Whole saturated banks (2026-12-14T03:41:05Z)

The primary saturated control replays every planted step but reconstructs just a saturated hub. Add 24 randomly relabelled dense planted digraphs per size (27 and 30), all 81 nonisolated vertices simultaneously saturated, exactly 81k required moving arcs. Construct cyclic complete directed tripartite layers with 27 vertices per part. At 30 also plant three parallel triangle factors inside each part on blocks of nine. Reconstruct from demands alone using common-neighborhood partition and a cyclic factorization. Require complete cube and edge replay and rejection of an additional exit. Add a degree-preserving obstruction by switching one edge between layers where it has no closing triangle. Require successor-table proof of impossibility at the same size. This checks degree sufficiency on dense controls only.

### Follow-up 8 — Partial inverse availability (2026-12-14T03:42:23Z)

For each k from 19 through 32 optimize the number r of disjoint nonidentity inverse pairs. At a site a pair supplies at most two neighbors, a remaining row at most two, hence 32 ≤ 2(k−r). Additionally check local demands for incoming, outgoing and mutually adjacent neighbors. Seek witnesses at r=k−16 by covering high degree and bidirectional demands first with undirected triangle rows and using directed rows for residual arcs. Allow arbitrary overlap and require two fixed sites per row, making each inverse pair nontrivial. Check by counting inverse matches independently, testing tiny synthetic stars and replaying all steps. Cap 900 CPU seconds per size and framing. A miss does not prove a stronger obstruction.

### Follow-up 9 — Two observed steps per triangle (2026-12-14T03:45:25Z)

One edge leaves the third vertex arbitrary. Under distinct moving steps and equal numbers of cycles per row, require at least two distinct observed edges per triangle so that both its third vertex and its direction are supported. Each such pair forces the third edge. At k=19,27,30 the possible counts per row are bounded by ceil(331/k) and floor(E/(2k)), where E counts distinct steps in the framing. Test the entire remaining interval. Start from the certified maximum arc-disjoint triangle set, keep E−2kc full triangles, perfectly pair the rest into paths with distinct unobserved closing edges, and color with a cap c. Check tiny optima and deliberately remove evidence from a two-step triangle. Independent replay of every step, supported-cycle histogram and forbidden duplicate. Up to 900 CPU seconds per size and framing, report any gaps as UNKNOWN.

## What was run

From repository root, /usr/bin/python3 (3.9.6, standard library), with bytecode writes off. Run each name below as `python3 -B scripts/work/W656/NAME.py`, in order within a line. Results go to `results/work/W656/`. The solver seeds use integer big-endian SHA256 of `W656|arm|replicate`, zero-based attempts. Each file names its arms. No installation or external data.

- `run` (includes tiny oracle, sparse and hub tests), `minimum`, `extend`, `support`, `refine`, `audit`. Shared search is in `pack.py`. The loader is W634's, with the input allowlist in the plan. First feasible greedy bank wins. The exact fallback branches on each compatible third site and row, identifying rows with identical free sets. If two demands use the same triangle, placing the first removes both. A nonremoved demand cannot use a previously placed triangle. The slack test rejects an occupied site if its remaining in- or out-degree exceeds the number of free rows.
- `sparse`, `fold`, `pair`, `check_sparse`, `uniform`, `gap`. The three independent-set implementations use the same mathematical objective. Only `fold` supplies the placement used by the constructive stages. `gap` fills the one missing 19 × 25 cell by merging paths directly after splitting ran out of spare sites.
- `inverse`, `dense`, `nest`, `final_check`. `mix.py` supplies the star controls and subset selection. The nested construction supersedes the exploratory per-size assignment. `double` and `check_double` handle two-step support.
- For certificate-only replay, run `audit`, `check_sparse`, `final_check` and `check_double`. These read the stored banks and recompute demands from CSV digits without importing any solver. Except for explicit successor tables, a row is a list of triples in forward cyclic order. Sites outside the triples are fixed unless the test asks for completion, in which case group unused sites in increasing order.

## Results

### Original decision

| Framing | Step occurrences | Distinct ordered steps | Max out / in | 27 rows | 30 rows |
|---|---:|---:|---:|---|---|
| Bodies | 1,018 | 843 | 19 / 18 | yes, both | yes, both |
| Payloads | 1,009 | 842 | 19 / 18 | yes, both | yes, both |

“Both” means unrestricted fixed sites and at most two per row. The first 27-row body construction (`main.json`, attempt 0) took 0.592 CPU seconds. Removing the nine head exits only removes the type 66→5. Every payload constraint is already a body constraint. Append three rows for 30. Each occupied triple is a disjoint directed cycle. The remaining site count is 83 modulo three, hence grouping consecutive spare triples leaves exactly two fixed sites. This operation preserves every assigned edge. It also works on an empty row. All eight cells passed direct lookup and cubing. No exact fallback, target negative, statistic, decryption or selected text.

For example, one cycle in the first stored row is 26→28→76→26. Every one of the 19 exits of 26 must occupy a different successor-table entry in column 26. The sorted list is in `audit.json`. Thus 18 rows cannot work, even if a repeated transition can choose a different row every time. The 19-row prefix of `minimum.json`'s strict bank attains this bound in both framings. All 19–41 prefixes after appending `extend.json` are pointwise disjoint, including their fixed sites. The 41-row result uses 82 different fixed sites. A 42nd row would require at least 84 in total. The upper endpoint applies only with unique lookup. Under the original overlap rule every size ≥19 works by extension.

### What the measurements actually support

With unique lookup and exactly two fixed sites, all 27k triangles can contain measured steps for every k from 19 to 30. The certificates are `refine19`, `support20` through `support30`. At k=27 the body witness has 666 triangles with one measured edge, 12 with two and 51 with three. At k=30 those counts are 793, 1, 16. Thus full coverage can rely heavily on unconstrained edges. `audit.json` includes the corresponding payload counts and every histogram through 41. The first merge heuristic missed 19 and 31 after 128 attempts each. The 19 failure came from prioritizing vertices with no remaining edges. The revised construction succeeded on the second attempt. At 31 there is an actual obstruction.

Let E be the number of distinct demanded arcs and d(v) count incident arcs, so opposite directions contribute twice. At least D = Σ max(0,d(v)−k) observed pairs must meet at overloaded sites. One supported triangle with h measured edges costs h−1 of the E steps beyond the first. For h=1,2,3 it supplies at most 0,1,3 meetings, respectively. It can save one relative to that cost only if all three edges are observed and all three sites are overloaded. Let T count those directed triangles, modulo rotation. Hence at least max(0,27k−E+D−T) triangles have no support. At 31 the bodies have overloaded vertices 26,60,13,5 with degrees 36,36,32,32, so D=12. Payloads lose one excess at 5. The only discount in either graph is 26→13→60→26. This gives five unsupported triangles in both. The following minima are attained by `refine31` through `refine41`.

| k | 31 | 32 | 33 | 34 | 35 | 36 | 37 | 38 | 39 | 40 | 41 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Bodies | 5 | 29 | 54 | 79 | 104 | 129 | 156 | 183 | 210 | 237 | 264 |
| Payloads | 5 | 30 | 55 | 80 | 105 | 130 | 157 | 184 | 211 | 238 | 265 |

### Minimum moving support

Assign each demanded arc to one covering cycle. For N cycles and M the maximum number of arc-disjoint fully measured triangles, E ≤ 2N+M, even with row overlap. Build a conflict graph on measured oriented triangles, joining two if they share an arc. Bodies have 444 vertices and independence number 181. Payloads have 441 and 180. Both give N ≥ 331. The `pair` banks attain 331 by matching the remaining 300 or 302 arcs into paths and completing each path. The `uniform` banks at total 331 also avoid duplicate moving steps. At 19, 27 and 30 rows the sharp peak counts are respectively 18, 13 and 12 by averaging and construction.

For the upper proof on M, `sparse.py` includes a vertex if its neighbors form a clique (exchange any selected neighbor for it), else maximizes over inclusion with its neighbors removed and exclusion alone. It took 222,611 and 164,667 recursive calls. `fold.py` also deletes a vertex whose closed neighborhood contains another's (replace the former by the latter), and folds a degree-two pivot with nonadjacent neighbors. A maximum independent set can use the pivot alone among those three or both neighbors. Contract to a vertex adjacent to the union of the outside neighborhoods and add one to the optimum. Selecting the contracted vertex corresponds to taking both neighbors. The set implementation required 1,307 and 901 calls. Independent bit-set replay uses different branching, finding the same maxima in 1,025 and 539 calls. All are exhaustive, with no numerical tolerance.

With distinct moving steps and possibly shared fixed sites, all equal row sizes from the peak floor through 27 are feasible with at least one observation per cycle. `final_check` verifies 82 size/framing cells including endpoints. Conjugacy alone therefore adds no obstruction in those ranges. The equal-size constraint is stronger than the original question.

### Two-step support

If every moving cycle needs two measured steps and moving steps are unique across rows, all 27k cycles of a minimally fixed bank would require at least 54k distinct demands. Even 19 rows would require 1,026, more than either framing supplies. With extra fixed sites and a common cycle count c, the exact range follows from 331 ≤ kc ≤ floor(E/2) and the following certificates.

| Rows | Equal cycles per row, ≥1 observed step | Equal cycles per row, ≥2 observed steps |
|---|---:|---:|
| 19 | 18–27 | 18–22 |
| 27 | 13–27 | 13–15 |
| 30 | 12–27 | 12–14 |

All integers in both columns passed in each framing. The two-step test uses separate banks by framing. `double` selects E−2kc full triangles, forms paths among the remaining steps by displacing conflicting matches and reserving distinct closing arcs, then swaps blocks between equal-sized rows to resolve shared sites. The independent audit checked every one of the 22 histograms against 3kc−E two-step and E−2kc three-step cycles, then turned exactly one two-step cycle into a one-step cycle by removing a measured edge. Even when two edges determine a triangle, the choice of which observations to pair remains free.

### Inverse moves

Requiring a separate one-step undo for every action raises the minimum to 32. In successor-table terms, a nonidentity row p has distinct inverse p². At site v the pair can supply only p(v) and p²(v) as neighbors in either direction. Identity contributes none. Glyph 26 has 32 distinct neighbors in both framings. Consequently at least 16 different pairs are necessary, regardless of repeats or identities. The 16 undirected classes in `inverse.json` attain the bound by taking both orientations, with or without completing spare triples.

With r disjoint inverse pairs and k−2r other rows, at most 2(k−r) neighbors fit. Hence r ≤ k−16. `nest.json` starts with three inverse pairs and 13 singles. Each additional row is the inverse of one of those singles. Every prefix from 19 to 32 attains the upper bound with exactly two fixed sites per row. In particular at 27 rows at most 11 pairs fit, leaving five unpaired rows. At 30 rows at most 14 fit, leaving two unpaired. The audit independently matches rows by composition and checks the incoming/outgoing union. These results permit overlapping rows as in W656. A pair always agrees on its fixed points, so it cannot satisfy the separate pointwise uniqueness condition.

### Controls, search limits and runtime

- Successor-table union BFS agreed with exact triple packing for 4, 64 and 4,096 loopless digraphs on 2, 3 and 4 sites and 128 samples on 5 sites. The 2-site nonempty graphs are impossible at any size. Exhaustive sparse bounds and the two-step oracle each checked 4,160 graphs on 3–4 sites. Of these, 25 of 64 and 1,139 of 4,096 admit distinct moving edges and double support with unrestricted row count. The unsupported-cycle inequality passed 128, 1,536 and 7,680 ordered two-row subset checks on 3–5 sites. For inverse pairs the exact tiny oracle checked all 8, 64, 1,024 undirected masks on 3–5 sites. Greedy attained the oracle at 8, 64, 854 masks and missed 170 on five sites. These misses show why failed construction alone cannot exclude. All 14 star bounds and their extra-neighbor contradictions passed.
- Replayed 48 sparse banks (four triangles per row) and 48 saturated banks (27 per row), half each at 27 and 30 rows. Reconstructed all sparse demands and all 48 saturated hubs. All 96 extra exits failed the column bound. Separately recovered all 48 dense structured cases from their edges (2,187 or 2,430 per bank). Vertices in one part share at least 27 successors. The three recovered parts admit rows indexed by d with indices i, i+d, i+2d modulo 27, which cover every cross-part edge because two is invertible. Repeat at width three for the extra inner factors. Every switched negative retains the same degrees. All 81k moving slots are required, so every successor step of a demanded cycle must also be observed. The new u→y has no z with y→z and z→u. This rules out all 48 switches even though the simple degree bound passes. All 48 extra exits also fail. The construction is specific to these dense plants.
- Timings are process CPU seconds, with wall interval in the heading. The primary controls took 11.01, minimum and extension 1.14, dense controls 4.58, successful support and refined cells 29.23, simple exhaustive sparse search 254.32, folding 1.32, path pairing 0.39, equal-size cells and gap 36.50, inverse and nested construction 1.15, two-step support 125.98. The four final independent checks took about 19 together. The slowest two-step cell (19 × 22 bodies) needed 94 failed matches and 27 failed colorings before a witness at 101.35 CPU seconds. Individual receipts record attempts or failures and timing. No claimed decision relies on a timeout.
- Additional diagnostic searches include 128 unsuccessful initial support orders at 19 and 31 (23.79 and 0.54 seconds). Direct per-size `mix` ran up to 256 trials each, missing 19–28 in about 325 seconds combined and succeeding at 29–31 in 13.61 seconds combined. Run `mix` before `final_check` to regenerate these three additional banks. The six-attempt variant `mix.main(True)` stripped more reciprocal demands and missed all 13 sizes (about 12 seconds). The nested construction instead uses spare paired sites to cover extra high-degree arcs before solving the directed remainder. It succeeded at attempt zero. These misses do not affect any optimum. Results files total under 0.6 MiB.

## Limits

This tests a static visible-state bank on the specified ranks. A successful cover only says that some row can explain each observed adjacency. It gives no reason for the sender to choose that row or for the resulting sequence of row indices to be language. No row naming, plaintext, fitted recovery, null ranking or gate was attempted. All reported exclusions beyond the original minimum require the stated additional assumptions. Other state variables, row schedules and the actual cipher remain unknown.

The original decisions, exact minimum, sparse and dense endpoints, support ranges and inverse-pair tradeoff all have matching proofs and independently replayed witnesses. Work stopped short of an hour because further retries cannot improve those bounds. Assigning observations to externally specified letters or evaluating language would require additional information or a different task.

## Next

No further unlabelled coverage run recommended.

WORK_SUMMARY id=W656 verdict=NOTHING readable=no gate=none eye_data=yes minutes=20
