# W634 — Find the minimum bank of reciprocal letter moves (Codex worker, GPT-6, 2026-12-13 22:00:20–22:16:33 UTC)

## Result

Exactly 32 reciprocal rows are necessary and sufficient on both the full bodies and the payloads.
Glyph 26 has 32 different neighbors. No bank of 26, 27, 29 or 30 involutions can cover them.
Two independent constructions attain 32, even with one fixed point per row. A balanced witness extends to a full reciprocal Latin square.
The unusually low degree against head-only shuffles disappears when the opening is preserved.
This excludes the small static reciprocal banks under the stated framing. It does not identify a cipher or recover text.

## Test as fixed before running

Fixed 2026-12-13T22:01:08Z before opening E or generating controls. Read-only data allowlist is Batch 31 E, with writes confined to this note and the W634 script and result directories. Use the nine natural panels in queue order. Rebuild physical triangles, reconcile JSON with corpus.py and CSV, discard raw cell zero and rank the combined body inventory in increasing order. Test whole bodies and payloads (also omit body 0) separately. Never join panels.

W426 found 19 for directed permutations with disjoint completions. CHECK_2246 marks I2246-1's Latin no-agreement test duplicate. Targeted IDEAS and research-map searches for those IDs, reciprocal moves, edge coloring, undirected transitions and edge chromatic number found no identical test. The wheel degree relaxation concerns a different embedding. Here one involution must cover both directions of each pair it uses. Rows can overlap.

Collapse repetitions and reversals. The number of different neighbors at a vertex lower-bounds the bank, even if occurrences can choose different rows. Conversely select one covering row per edge from any bank. Its incident edges have distinct rows. Thus the exact minimum is the simple graph edge chromatic number. Seek a maximum-degree coloring by high-degree-first insertion and two-color path changes, up to 256 deterministic orders. If needed, use exact branching with unused-color symmetry and a 600 CPU-second limit per framing, plus a verified degree-plus-one witness if the smaller size is proved impossible. A cap without proof leaves that decision unknown. Fix unused vertices or pair them in order except one per row (odd order). Check every row and every occurrence in both directions independently, including stored witness replay. A smaller requested size is excluded by a certified minimum, an equal or larger one passes by extension. Report both completions at 26, 27, 29 and 30. No letter assignment, fitted key recovery or language test. Feasibility alone gives no lead.

Check odd cycles 3 through 83 and cliques 1 through 7 against matching capacity and explicit colorings. Generate 24 randomly relabelled round-robin banks cycling sizes 26,27,29,30 with 66 outside their byes. Force all its neighbors by out-and-back moves starting at payload cell zero (reach 66 after a two-step prefix from body 0), then use random moving rows for remaining cells in the nine published lengths. Require exact recovery of the size in both scopes and rejection of an added distinct neighbor at 66 under the original bound. Run the stated 99 N comparisons of maximum degrees only, preserving 66 and independently shuffling each entire panel payload until no adjacent equalities including joins. Use Python Random with big-endian SHA256(W634|arm|replicate), arms bank and N, zero-based indices, natural panel order. Report inclusive plus-one lower tails and Holm across two scopes descriptively. This is an exact feasibility test, with no inference of structure from shuffle ranks. A checked exclusion closes only the corresponding size and model. Failed controls invalidate the affected decision.

### Follow-up 1 — Matched bounds and a separate construction (2026-12-13T22:02:53Z)

The low N ranks warrant controls holding known copies still. Add two diagnostic arms of 999 draws each, O fixing [0,24), M additionally fixing both legs of all 18 A cores in results/eye_passage_context_atlas_20261029/ATLAS.json. Same seeds with the respective arm names, same rejection, two-scope Holm within each arm. These describe sensitivity to conditioning only. No statistical SIGNAL from this exploratory comparison. Check all simulated degree vectors independently. Independently build a second exact upper witness in both framings by processing largest residual degree first, using augmenting paths for conflicts or bounded retries (256 orders). Verify it and independently list one location for every neighbor of each maximum vertex. Reject a corrupted reciprocal row and a missing covered edge.

### Follow-up 2 — Dependence on panels (2026-12-13T22:02:53Z)

Exhaust all 511 nonempty subsets in each framing, retaining the shared rank chart. Record maximum degree and a checked coloring at that bound whenever possible (same insertion settings). Report the smallest subsets proving impossibility at each requested size, counts by subset size, and leave-one-out minima. Cross-check all occurrence unions using per-edge panel bitsets and check every stored minimum via deterministic regeneration. Any missing upper witness leaves the affected upper bound open. No population inference from overlapping subsets.

### Follow-up 3 — How many exceptions are necessary? (2026-12-13T22:04:17Z)

For each framing and k=26,27,29,30,31, find the fewest undirected types and separately the fewest transition occurrences that must be ignored for a k-row explanation. Ignoring an occurrence erases a constraint without splicing the wire. Enumerate high-degree internal choices by a deficit dynamic program with cheapest external completions. Independently bound via maximum simultaneous deficit savings on edges joining overloaded vertices. If counts differ from costs, verify the weighted bound separately by explicit internal-subset enumeration. Require checked k-colorings of residuals at the lower bounds. Check both objectives on 100 small weighted graphs against brute force (arm margin). Cap each full cell at 120 CPU seconds. Failed attainment certifies only a lower bound.

### Follow-up 4 — Stricter completions (2026-12-13T22:04:17Z)

At the exact minimum, test whether the same bank can additionally have no two rows agreeing anywhere, exactly one fixed point apiece and balanced observed class sizes (differ by at most one). Rebalance by two-color alternating paths. For each class reserve a distinct unused bye, then pair remaining vertices avoiding all observed edges and all earlier filler pairs. Allow up to 256 seeded attempts (arm strict, index 256 times trim plus attempt). Verify all row pairs at every vertex and replay both directions. Check on a supplied round-robin subset and force a collision to check rejection. Failure to construct is UNKNOWN. This strengthens the upper bound without assuming that stricter completions were required.

### Follow-up 5 — Minimum departures from reciprocity (2026-12-13T22:06:09Z)

Bridge W426 to W634 within the same visible-state bank model. For every total size k from 19 to 32, allow r rows to be general permutations while the other k−r are one-fixed-point involutions. No disjointness requirement. Every general row can add at most one extra neighbor per vertex, hence r ≥ 32−k. Also check the directed-degree obstruction below 19. Try to attain this full boundary by assigning enough directed constraints to reciprocal rows to bring each residual in/out degree down to r, checking the reciprocal coloring and using W426's regular completion and decomposition on the residual. Allow 2,048 randomized greedy orders per cell (arm mix-t-k with numeric trim t and size k, zero-based replicate). A checked bank at the bound proves sharpness. Unfinished cells remain lower bounds only. Independently count non-involutions from permutation squares, replay every directed occurrence and recheck the floor by row preimages. Check tight synthetic stars with 0 through 13 general rows plus one extra-neighbor obstruction in each. No plaintext assignment.

### Follow-up 3 implementation check (2026-12-13T22:06:52Z)

The initial independent weighted enumeration recomputes all external sums on each subset and only checks the CPU limit on return. Discard any over-limit result. Use incremental bookkeeping for the identical complete subset enumeration and record the time separately. No additional candidate budgets or changes to the decision rule.

### Follow-up 6 — Header sensitivity and glyph-level robustness (2026-12-13T22:08:16Z)

Measure dependence on the shared opening without choosing a favorable split. For every common start from body 0 through 25 and then to 97 inclusive, compute the suffix degree bound, find the first start allowing each requested k and verify a coloring there. Monotonicity then proves the cutoff among uniform header lengths. Recount by latest edge locations. Check an artificial repeated star with known last appearances.

Separately, in each original framing ask how many individual body glyphs would have to be changed to get below each requested limit. Protect cell 0, allow any of 83 replacement ranks and forbid adjacent repeats. Lower-bound substitutions by minimum erasures that remove enough edges to meet every degree cap. An erasure hides both incident transitions without splicing. Only vertices above the cap matter for this relaxation. Track erased edge types with all copies accounted for, or use a provable relaxation counting credit for singleton edges and bounding credit for repeats. Check lower bounds independently. For attainment seek replacement witnesses with exact coverage and a checked coloring. A gap stays UNKNOWN. Check tiny erasure cases by exhaustive enumeration. Allow 300 CPU seconds per size and framing. Report these as adversarial distance, with no inference about transcription quality.

### Follow-up 7 — Can the 32 rows be part of a full Latin square? (2026-12-13T22:13:53Z)

The strict completion leaves a sharper version of the I2246-1 background question. Keep the 32 balanced rows from Follow-up 4 unchanged. Append 51 reciprocal rows so every input has every possible output exactly once across all 83 rows. Replace each fixed point by a pair with dummy vertex 83. Split the remaining regular graph on 84 vertices into perfect matchings by randomized augmentations and an even-cycle finish, up to 256 restarts per framing (arm Latin-t with t numeric trim, replicate = restart), 120 CPU seconds per framing. A certificate requires checking all 6,889 ordered table cells, verifying the first 32 rows unchanged, all 83 fixed points and every observed occurrence, plus a separate audit by enumerating every unordered pair including loops. Check a round-robin partial example and reject a duplicated row. Noncompletion stays UNKNOWN. No new search over Eye row assignments.

## What was run

From the repository root, use Python 3.9.6 on PATH. The commands below regenerate the compact receipts and run the independent verifier. The library files in [scripts/work/W634](../../scripts/work/W634/) are bank.py, search_edits.py and tight.py. The mixed construction also imports [W426's bipartite flow and matching code](../../scripts/work/W426/bank.py).

```sh
for stage in run check context subsets margins strict mixed header edit latin audit
do
    python3 -B "scripts/work/W634/$stage.py" || exit 1
done
```

| Stage | Wall seconds | Receipts in [results/work/W634](../../results/work/W634/) |
|---|---:|---|
| Controls, E, N | 2.42 | controls.json, eye.json, N.json |
| Independent construction, O and M | 19.97 | independent.json, O.json, M.json |
| Panel subsets | 22.53 | subsets.json |
| Deletion bounds and witnesses | 35.54 | margins.json |
| Disjoint balanced rows | 0.15 | strict.json |
| Mixed rows | 2.21 | mixed.json |
| Header cutoffs | 0.16 | header.json |
| Substitution certificates and tiny checks | 2.78 | edit.json |
| Full table extensions | 0.19 | latin.json |
| Separate CSV replay including all shuffle draws | 14.79 | read-only audit.py |

Times are for the completed stages, excluding development and the untimed standalone check.py readback. The first weighted cross-check exceeded its 120 CPU-second assertion on return from the first cell and wrote no receipt. The incremental replacement traversed the same internal subsets and finished every cell within the limit. The limit was checked after computation, so the discarded process ran beyond its intended budget. No capped output supplies an exclusion. The edit development screen tried singleton-based replacements at increasing sizes, 300 orders per size. A preliminary fractional-credit bound reached only eight at 26. The retained proof uses exact occurrence bounds and two independent adjacency checks. The final script regenerates the first successful witness directly at the certified floor. The writeup uses the queue's requested single item. No installation, staging, commit or push.

## Results

### Exact minimum

| Input | Occurrences | Directed types | Unordered types | Maximum degree | Minimum, arbitrary fixed points | Minimum, one fixed point |
|---|---:|---:|---:|---:|---:|---:|
| Body | 1,018 | 843 | 784 | 32 | 32 | 32 |
| Payload | 1,009 | 842 | 783 | 32 | 32 | 32 |

The nine removed transitions all go from 66 to 5. Rank 26 is the only maximum in either graph. Its 19 successors and 17 predecessors share four labels. Its complete neighbor set is

```
3 8 11 13 14 19 21 23 24 25 28 30 32 37 43 44
45 48 54 57 59 60 62 63 65 68 70 75 76 77 78 79
```

One occurrence per neighbor, with panel, zero-based body start and observed direction, is in [independent.json](../../results/work/W634/independent.json) under `stars`. **26, 27, 29 and 30 are all impossible in each of the four framing/completion combinations.** Even 31 fails. Each involution sends 26 to only one neighbor and has that same neighbor as its preimage.

The first sorted order colored both graphs with 32 colors and zero path exchanges. Every color class leaves an odd number of unused vertices. Fix them all or leave one and pair the rest. [eye.json](../../results/work/W634/eye.json) stores both complete banks and the original classes. The independent largest-star construction assigned available colors by augmenting paths on its first attempt in each framing. It pairs unused extremes instead of consecutive ranks. Both implementations checked every transition in both directions. The missing-edge and corrupted-row checks failed as intended. No branching or degree-plus-one contingency was needed on E.

All 41 odd cycles required three. The clique minima in order 1 through 7 were 0, 1, 3, 3, 5, 5, 7. A matching covers at most floor(n/2) edges and verified witnesses attain these bounds. All 24 supplied banks gave their prescribed minima in both scopes and all 48 extra-neighbor checks broke their original cap. For precision, the first synthetic body begins with 66, its first-row neighbor, then 66 at body 2, where the complete out-and-back sweep starts. Other bodies start at 66. The seed draws in run.py sample the label permutation, the ordered byes, then moving rows in panel and clock order.

### What the shuffle comparison measures

| Protected positions | Draws | Body / payload degree ranges | Both inclusive lower ranks | Both Holm values |
|---|---:|---|---:|---:|
| N, head only | 99 | 35–44 / 35–44 | 1/100 | .020 |
| O, first 24 | 999 | 29–37 / 29–37 | 425/1,000 | .850 |
| M, first 24 and A | 999 | 30–38 / 30–38 | 387/1,000 | .774 |

The number of panel proposals including accepted ones was 3,327, 25,574 and 16,769 respectively. M held 49, 79, 84, 24, 52, 24, 75, 100 and 92 cells. The menu was two lower-tail degree comparisons per arm. The two fixed-point rules have identical degree statistics. Independent Fisher–Yates replay checked each rejected draw and each final score. N destroys known openings and makes the observed bound look small. The difference disappears on protecting those openings alone. These are descriptive ranks of degree lower bounds, with no calibrated structural detection claim. The 24 bank controls validate exact feasibility decisions only.

### Panel and header sensitivity

All 1,022 subset graphs attained their degree bounds. Entries count subsets excluding the indicated size among all combinations of each cardinality. Both framings give the same counts.

| Rows | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | First smallest witness in natural order |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 26 | 0 | 0 | 0 | 1 | 5 | 18 | 28 | 9 | 1 | W1 E2 E3 W3 |
| 27 | 0 | 0 | 0 | 0 | 2 | 8 | 17 | 9 | 1 | W1 E2 W2 E3 W3 |
| 29 | 0 | 0 | 0 | 0 | 0 | 1 | 5 | 5 | 1 | W1 E2 W2 E3 W3 E4 |
| 30 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 2 | 1 | E1 W1 E2 W2 W3 E4 W4 |

Omitting each panel in natural order gives 30, 28, 28, 29, 32, 30, 29, 30, 31. Subset masks use E1 as the low bit. Trimming a uniform header gives a separate exact boundary. At starts 47, 35, 33 and 12 respectively, sizes 26, 27, 29 and 30 first suffice. Each preceding start fails by degree, and every later suffix uses a subset of the witnessed edges. Thus removing 24 cells still excludes 29, while 30 works. This check makes no claim that any header should be discarded.

### Robustness to omitted constraints and altered glyphs

| Rows | Minimum omitted types | Minimum omitted occurrences | Minimum changed glyphs |
|---|---:|---:|---:|
| 26 | 14 | 16 | 9 |
| 27 | 9 | 11 | 6 |
| 29 | 3 | 3 | 2 |
| 30 | 2 | 2 | 1 |
| 31 | 1 | 1 | outside edit menu |

Both scopes agree. For degree ceiling k, each overloaded vertex needs d−k distinct incident types removed. Removing a type costs one or its full multiplicity. Types joining two overloaded vertices can satisfy two demands. Enumerating those choices leaves independent external demands, settled by the cheapest incident external types. The dynamic program merges equal residual demands. A second calculation maximizes the number of shared payments under endpoint capacities for unit costs. At 26 and 27 the weighted answer differs, so a separate recursion enumerated all internal subsets with incremental external prices (22 internal types at 26, 12 body and 8 payload at 27). All 200 small objective checks agreed with brute force. Verified residual colorings attain every floor.

Changing one glyph hides at most two old transitions. Hence the occurrence column divided by two and rounded up is a lower bound. At 26, eight edits would have to cover exactly 16 useful occurrences as eight disjoint adjacent pairs. Only two body and twelve payload internal-type subsets can reach cost 16 even pricing external types at one. At equality every external loss must be a singleton meeting an outstanding demand. No subset permits pairing even its mandatory internal occurrences with each other or such external neighbors. A second enumeration starts with singleton internal types and adds only doubles that pay both remaining endpoints, since any more expensive type would overspend. A path dynamic program independently rejected each pairing. The tiny exhaustive check covered 528 qualifying six-cell cases, including 312 pairing rejections. All eight final changed wires replayed with legal rows. For example, replacing 26 by 59 at W2 body index 11 admits 30 rows in both framings because the full-body certificate also covers the payload. This example does not preserve the histogram.

### Stronger and weaker bank assumptions

The balanced construction used 146 alternating path exchanges per framing. A larger matching has a path component with one extra edge in its union with a smaller matching. Exchanging that path transfers one edge while preserving both matchings. The resulting body classes split evenly between 24 and 25 types. Payload classes split 17 and 15. Both first pairing attempts gave 32 disjoint rows with distinct byes. The full extensions in [latin.json](../../results/work/W634/latin.json) succeeded at restart indices 0 and 1, respectively. One discarded residual split had odd cycles. The supplied round-robin extension succeeded and a duplicate failed. Each full table contains every label once in every row and column, covers all 3,486 unordered pairs including loops exactly once, and retains the original 32 rows for every observed edge.

Conversely, allow r of k rows to be general permutations. At any vertex their images and preimages together contribute at most 2r neighbors, while all other rows contribute at most k−r. Thus k+r ≥ 32. The 19 outgoing neighbors also require k ≥ 19. [mixed.json](../../results/work/W634/mixed.json) attains r = 32−k at every integer k from 19 to 32 in both scopes, all on the first order. In particular 26, 27, 29 and 30 require exactly 6, 5, 3 and 2 general rows. Fourteen synthetic stars and their extra-neighbor contradictions passed. The mixed witnesses allow overlapping completions. Their general rows are genuine non-involutions, as checked by squaring each permutation.

## Limits

The proof assumes one shared, static bank on 83 labels with the immediately previous visible glyph as the entire state. Larger alphabets, extra state, separate banks, nonreciprocal rows and different framing can change the conclusion. A bank certificate assigns no plaintext letters or semantics. No readable output was produced, no unknown-key recovery was attempted and no gate was run. All results are in-sample.

## Next

Stopped before the hour because the minimum, both completion rules, all requested sizes and the mixed-row frontier are exact. Even a full reciprocal Latin extension exists, and the panel, header and substitution sensitivity checks have matching certificates. Additional colorings or shuffle draws cannot change these feasibility decisions. A separate question would need independently justified ties between different transitions that must use the same letter. Checking supplied ties against these bounds would take about 60–90 minutes once available.

WORK_SUMMARY id=W634 verdict=NOTHING readable=no gate=none eye_data=yes minutes=16
