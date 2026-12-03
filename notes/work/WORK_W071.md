# W071 — Check whether two states per checksum residue suffice (Codex worker, GPT-6.2 Sol, 2026-12-03 10:28:27–11:03:46 UTC)

## Result

Two states per occupied checksum residue suffice for the first eight bodies at 99 of 101 biases.

The exact minimum is 141 states. A machine of that size can offer 30 legal outputs at every state and replay all eight bodies.

Successor consistency raises the older pair-conflict bound by one at bias 38 and exposes a planted contradiction at every bias.

Both matched nulls often admit equally small machines. The result certifies structural compatibility and leaves the intended cipher and plaintext unknown.

## Test as fixed before running

Protocol recorded 2026-12-03 10:29:44 UTC before opening the Eye inputs or running any control. The owned paths are this note and `scripts/work/W071/`, `results/work/W071/`, and `generated/work_W071/`. The Eye input allowlist is `data/derived/messages.json` and `data/derived/trigrams.csv`. Use the first eight bodies in natural order E1,W1,E2,W2,E3,W3,E4,W4, omitting the first glyph of each full row and keeping every subsequent glyph. E5 is outside the experiment. No historical answer packets or raw files are needed.

Input sanity correction recorded 2026-12-03 10:33:19 UTC. The original note and assertion incorrectly attached 66 to the omitted glyph. The input check stopped before building any Eye constraints. Glyph 66 begins the retained body. The crop and success rule are unchanged. Require both loaders to reconstruct the exact SHA-256 pin in the historical checksum protocol by serializing their rows in the published representation format. This compares to the historical hash without opening its data packet.

The ledger entry I2135-3 and its checker identify the new constraint. The [October state-split test](../CHECKSUM_STATE_SPLITS.md), mapped in `data/research-map.json`, proved an all-bias lower bound of 141 total complete states by charging one extra state for each residue with any conflict. Its family and framing apply here. It expressly left successor consistency untested, and the targeted ledger and map searches found no completed two-per-residue test.

For each of the 101 common biases `b` in ascending order, assign the prefix-trie root residue zero and integrate `R(child) = R(parent) + glyph - b (mod 101)`. All nonzero scales and reset potentials are absorbed by this normalization. Assign one Boolean class bit per node, with separate class meanings at each residue. For same-residue nodes `u,v`, require opposite bits if either incoming glyph occurs among the other's outgoing glyphs. For each shared outgoing glyph, require that equal source bits imply equal successor bits. Independent polarity flips within a residue are harmless. Terminals have no observed outgoing edges, and resets contribute no implicit edges.

Use a parity union-find to propagate the inequalities and the implication. Equal parents force equal successors, and different successors force different parents. Branch deterministically on the first unresolved pair of source nodes, equal before different. When all implications are satisfied, assign zero to each remaining parity component representative. Keep one worker and a 1,200-second monotonic total solve cap across all 101 Eye biases. Preserve every capped or skipped bias as UNKNOWN. Store bit assignments or a complete contradiction branch tree, with a leaf for contradictory propagation. An independent implementation builds prefix tuples from the CSV and checks the partial transition table of each SAT assignment, all incoming/outgoing glyph intersections and the observed paths from the single reset. For UNSAT, reconstruct constraints from prefix tuples and independently close a signed graph under the implications at each branch, confirming that every leaf contradicts parity and that both parity branches are covered. The first SAT table is saved explicitly.

Before the Eye pass, check every binary assignment of all prefix-closed repeat-free tries over three labels through depth two at all three biases. The oracle builds a partial deterministic transition table directly, counts all legal assignments and checks for repeat adjacency anywhere in the table. Check a legal noninjective six-state F5 cycle with output `0,1,2,4,2,1` across repeated rounds from the common reset. Also exhaust the small noninjective F3 transition graphs from the October script's control setup, with all reset states and words through depth four. All agreement and replay checks must pass. These are exact checks over a finite 101-bias menu with constructive and exhaustive controls. No statistical rejection rule is needed for the primary test.

Retain the model if at least one bias supplies an independently replayed satisfying automaton. Exclude the stated cap only if every bias gives a checked contradiction. An unresolved bias without a witness makes exclusion UNCLEAR. Record an invalid control or replay as a failed verification. This test checks a structural state-cap model.

### Follow-up 1 — Exact state count and matched nulls

Fixed 2026-12-03 10:35:47 UTC, after the primary replay and before these follow-up computations. For each SAT bias compare the witness count to `D+B` from the pair conflicts. Where the witness needs another state, force every conflict-free residue into one class and solve the same implications. An independently checked contradiction proves the extra state necessary when the upper and lower bounds then meet. Independently get an odd-cycle witness for each pair-only rejection. Positive controls must replay, and synthetic cases where successor constraints alone forbid a partition must agree with an exhaustive assignment oracle.

Deeper control dose fixed 2026-12-03 10:37:08 UTC, before generating cases. Draw 2,048 three-word tries at seed 710703, with 4 labels per word, uniform no-double continuation over F5 and one uniform common bias. Fully enumerate all binary assignments for the first eight cases in each of two categories if available. The first is a bipartite pair-conflict graph whose complete partition test is UNSAT. The second has a legal complete partition and an illegal partition accepted by the pair graph. Require full encoding/oracle agreement on each enumerated assignment. Record the full candidate counts and any empty category.

Measure the number of compatible biases and the smallest realizable total state count subject to the two-per-residue cap. Compare each statistic to both 399-packet nulls, each using all 101 biases. The first null applies one uniform random permutation of labels 0–82 to the whole packet, preserving the full trie and all equality patterns. The second keeps each body's prefix through its last shared trie node plus the following glyph, then permutes the remaining suffix independently within each body, preserving the exact trie skeleton, per-body histograms, numeric body sums, and sum over distinct trie edges. Reject draws with a double anywhere in the reconstructed body. Use `random.Random` with seeds `710101+i` for the label null and `710501+i` for the suffix null, `i=0..398`. Keep failed draws visible after 4,096 attempts in any suffix and cap the interleaved solve at 2,100 seconds total on one worker. Independently verify all bias certificates for indices 0, 99, 199, 299 and 398 of each arm and check the matching conditions for every draw used.

The fixed directional tails are at least as many compatible biases and at most as many total states. Compute inclusive plus-one tails over 399 per arm, and multiply by four for the two statistics times two nulls. Require adjusted p ≤ .05 in both arms for the same statistic before calling a signal. A capped or ambiguous comparison counts as at least as favorable as the Eye result for tail purposes. The state-count minimum can be bounded below by the least `D+B` of SAT biases and above by the smallest actual witness. Certify the minimum when the interval closes, and keep an open interval otherwise. This null comparison is a follow-up to the observed compatibility and is conditional on the declared shuffles.

Margin replay fixed 2026-12-03 10:57:29 UTC while the null run was underway and before its scores were available. Regenerate every seed and recount both tails from the saved intervals. For each arm and statistic, independently recheck all bias certificates for its first five conclusively favorable packets, or each such packet if fewer than five exist. Five checked tail members alone give a corrected inclusive p of at least .06. A signal would require independent replay of the corresponding full null menus.

### Follow-up 2 — Reversible two-state updates

Fixed 2026-12-03 10:35:47 UTC before evaluating either reversible arm. Keep the primary inputs and all 101 biases. First require each observed glyph transition to have an inverse on its destination state, which makes the two-class bit update a flip or identity indexed by the source residue and glyph. The primary implication becomes the equality of source and successor XORs. Then test the stricter arm where the flip depends on the glyph alone, so each node bit is the XOR of flip choices along that prefix, with reset bit zero. In each arm encode conflicts and the update condition as linear equations over F2. Use exact elimination, track row provenance for every contradiction, and replay every positive result as an explicit partial machine with forward determinism, reverse determinism and no-repeat checked independently. The stricter arm must also replay one fixed flip for each glyph across all residues. Check finite controls by enumerating the full assignment space, including plants with noninjective potential. Give each 101-bias menu 300 seconds on one worker. A witness retains its arm, and all 101 checked contradictions are required to exclude an arm. These are exact checks of two further assumptions about the hidden bit, with no statistical claim.

Control dose fixed 2026-12-03 10:38:59 UTC. Exhaust both reversible arms on the same shallow F3 tries and on the deeper tries selected in Follow-up 1. Add eight full-size noninjective supplied-machine plants per arm with seeds `711000+i` (residue/glyph flips) and `711100+i` (glyph-only flips), `i=0..7`. A plant starts with a permutation of the 202 (residue, bit) states for each glyph. Translate its residue by `glyph-b` and apply the chosen flip. Choose legal edges by a seeded greedy matching of endpoints separately per glyph, then walk eight paths from residue 0, bit 0 for the declared Eye body lengths, independently replaying every supplied transition and each recovered certificate at the planted bias. Any missing path or incorrect decision is a control failure. These supplied-machine cases test the checker, with no recovery gate or claim of held-out Eye validation.

### Follow-up 3 — All-bias negative with a planted successor conflict

Fixed 2026-12-03 10:43:27 UTC before generating it. Use the same preserved prefix and private suffix inventories as the suffix null. Select the seven least glyphs in the intersection of the first five private suffix inventories, name them `k,a,c,d,h,j,l` in that order, and require seven available. At 1-based positions 50–52 in the first two bodies force `(h,k,a)` and `(j,k,c)`, and force `(k,l)` at 50–51 in the third, each with numeric prefix sum 0 modulo 101 through position 50. Force `(a,c)` and `(c,d)` at 51–52 in the fourth and fifth, with prefix sum `k` through 51. With seeds `711701+i` for the five bodies, uniformly shuffle the remaining free suffix cells until the prescribed sum and no-double constraints hold, with 65,536 attempts per body. Keep the final three bodies as supplied. Verify body histograms, exact prefix trie geometry and sum of distinct trie edges as in the suffix null.

At depth 50 the first and second nodes must have equal class, because both conflict with the third. Their equal `k` successors at depth 51 must then share a class. But the fourth and fifth nodes form a three-edge incompatibility path between those successors, forcing opposite classes. Each residue equality holds for all biases because the corresponding depths and sums agree. Require this explicit proof and independent clause replay at every bias, and at least one pair-only compatible bias to show the negative exercises the successor condition. Failure to generate the prescribed packet is UNKNOWN for this control.

### Follow-up 4 — Count minimum-state partitions

Fixed 2026-12-03 10:43:27 UTC after the minimum census and before opening these constraints. For every bias attaining the global minimum of 141, force every conflict-free residue into one class and fix the first node's bit to zero in each residue to quotient out state names. Reduce known equalities and inequalities to parity components. Factor the remaining forbidden affine events by their shared variables, count each factor by exhaustive assignment, and independently count it by inclusion–exclusion with F2 ranks of event intersections. Fully independent variables contribute two choices each. Cap each factor at 20 variables or events for its respective algorithm, with a 180-second combined cap. Record UNKNOWN if any count cannot be verified. Test the count against brute force on every shallow F3 case and the selected deeper tries, and independently replay witnesses at the minimum and maximum number of bit-1 nodes after gauge fixing. The count concerns minimum reachable partial state partitions at the winning bias and supplies no probability of a generative mechanism.

### Follow-up 5 — Boundaries at the three exceptional biases

Fixed 2026-12-03 10:47:00 UTC. For the bias where successor consistency raises the pair bound, independently extract a local contradiction by coloring a signed graph, recording a path for every implied equality or inequality, and expanding the final disagreeing successor constraint back to pair conflicts and ties forced at `D+B`. Check that physical prefix sums, incoming/outgoing labels and equal-glyph successors justify each step.

For each bias excluded by an odd triangle, give one triangle node a singleton third class, trying all three nodes in cycle order. On the other nodes retain the two-class constraints, tying all originally conflict-free residues. Drop implications whose source pair is already separate by the singleton and add a parent inequality if a shared outgoing glyph gives one singleton successor and one other successor. If an independently replayed witness uses exactly `D+B+1` states, that attains the triangle lower bound at this bias. This is a six-candidate finite screen of the neighboring three-class cap, with a 180-second total limit. No witness leaves the three-class minimum UNKNOWN at that bias. Enumerate all remaining binary assignments in the tiny F3 controls that have an odd triangle to check the reduction and run a literal replay on every candidate witness.

### Follow-up 6 — Can the same states offer a full alphabet of choices?

Fixed 2026-12-03 10:52:30 UTC. Use the fixed bias-83 primary witness and the two extremal bias-83 minimum-state witnesses from Follow-up 4, with no change to their reachable states or observed edges. Test branching degrees 30 and 27. For each glyph, every state is an arrival or a departure, with roles fixed where observed. A departure can emit the glyph if its destination residue has an arrival state. Optimize each glyph's roles exactly by dynamic programming around the residue cycle, with per-state weights. Use coordinate updates over glyphs with marginal squared-deficit weights to seek at least the required degree everywhere. Try two seeded glyph orders (`718300+q` and `718400+q`), eight sweeps each and a 300-second total cap on one worker. Compute a separate optimistic degree upper bound for each fixed partition from the maximized total edges with unit weights. Check the per-glyph optimization by exhaustive role assignment on 256 tiny F5 controls drawn at seed 718055, and run a known 10-state alternating-glyph machine as a positive completion at degree two. Test all three fixed Eye partitions. Only a table independently replayed at every state and on all retained paths counts as a completion. A failed search is UNKNOWN except where the exact upper bound excludes the degree for that fixed partition. The extension adds legal transitions as a capacity certificate, with no assignment of plaintext symbols or search for a decoding key.

## What was run

Python 3.9.6 standard library, one solver process per menu and at most two CPU-heavy processes at once. The existing trie builder was reused. The independent replayer uses tuples of literal prefixes and recomputes each sum by depth instead of integrating the legacy trie. Both loaders reproduced the historical eight-body packet SHA-256 pin. The 914 retained glyphs have lengths 98, 102, 117, 101, 136, 123, 118 and 119. Shared prefixes leave 826 trie nodes and 825 edges.

Run the following from the repository root with an empty `results/work/W071/` output directory. The scripts use exclusive creation for their receipts. The null run may proceed alongside another W071 script once the primary receipts exist.

```text
python3 -B scripts/work/W071/screen.py
python3 -B scripts/work/W071/verify.py
python3 -B scripts/work/W071/tightness.py
python3 -B scripts/work/W071/nulls.py
python3 -B scripts/work/W071/nulls.py --audit
python3 -B scripts/work/W071/reversible.py
python3 -B scripts/work/W071/negative.py
python3 -B scripts/work/W071/census.py
python3 -B scripts/work/W071/boundaries.py
python3 -B scripts/work/W071/completion.py
```

The primary control stage took 0.742 s, the 101-bias solve took 1.779 s, and the CSV replay took 1.352 s. Use `verify.py --check-only` to replay the existing receipt. Exact-minimum checks and deeper controls took 2.321 s. The two reversible menus took 3.477 s and 5.066 s after 4.845 s of controls. The planted negative, minimum-state census, local boundary proofs and capacity checks took 2.973 s, 0.537 s, 1.790 s and 2.546 s, respectively. A Python 3.9 bit-count compatibility issue in the reversible checker stopped its first control attempt and was corrected before the Eye pass in that arm. The solver equations and decision rules stayed fixed.

The compact receipts are [primary results](../../results/work/W071/screen.json), [CSV replay](../../results/work/W071/replay.json), [exact bounds and deeper controls](../../results/work/W071/tightness.json), [matched nulls](../../results/work/W071/nulls.json), [null margin replay](../../results/work/W071/null_audit.json), [reversible arms](../../results/work/W071/reversible.json), [planted negative](../../results/work/W071/negative.json), [partition census](../../results/work/W071/census.json), [boundary proofs](../../results/work/W071/boundaries.json) and [outdegree certificates](../../results/work/W071/completion.json).

## Results

### Primary screen and exact state counts

99 of 101 biases have valid two-class automata. Biases 40 and 60 have checked contradictions and there are zero unknowns. The CSV implementation replayed 90,486 body steps across the 99 witnesses. The first witness, at bias 0, has 152 reachable states and 786 distinct transitions. It uses each observed path from the same reset and has disjoint sets of incoming and outgoing glyphs at every state, which guarantees repeat-free paths in the partial table.

The constraints characterize existence exactly. Quotienting the trie by `(residue, bit)` preserves the checksum increment. Successor consistency makes the quotient transition single-valued, and the conflict rule makes its incoming and outgoing glyph sets disjoint. In the other direction, a legal machine defines the trie-node classes by following each prefix from the reset.

| Bias | Earlier pair bound | Exact minimum at the tested cap | Certificate |
| ---: | ---: | ---: | --- |
| 0 | 152 | 152 | First replayed two-class witness |
| 38 | 153 | 154 | One successor contradiction at the pair bound |
| 40 | 160 | 161 at cap three | Repeat-conflict triangle in residue 67 |
| 60 | 160 | 161 at cap three | Repeat-conflict triangle in residue 52 |
| 83 | 141 | 141 | Global minimum across all 101 biases |

98 of the 99 two-class-compatible biases attain the earlier bound. The primary solver initially used one extra state at biases 7 and 52, and the constrained follow-up attained their lower bounds of 156 and 154. At bias 38 the 154-state witness is optimal. A 153-state machine would put the prefixes W1/67 and W4/47 in the one state of residue 62. Both emit 64 next, so W1/68 and W4/48 must meet at residue 88. The conflict path W1/68 → E1/29 → W4/49 → W4/48 has three edges, forcing those successors apart. Slashes denote lengths of retained prefixes. The two rejected biases each admit a 161-state automaton with a singleton third class, whichever vertex of their triangle is used. Thus the triangles force exactly one additional state at those biases relative to the pair bound.

Under reversibility, 99 biases permit the bit flip to depend on the source residue and glyph, and 58 permit the flip to depend on the glyph alone. Each rejecting GF(2) certificate sums to `0 = 1`, including all 43 glyph-only rejections. Sixteen supplied full-size machines replayed 14,624 glyphs at their known biases. All 389 finite bias/trie controls agreed with literal transition tests for both reversible arms.

Each of the three preselected 141-state partitions also extends to exactly 27 and exactly 30 legal outgoing glyphs per state. All six tables were found in one sweep and independently replayed every retained body and the no-double condition across all of their transitions. The degree-30 tables have 4,230 transitions each. The single-glyph optimization matched 14,908 exhaustive role assignments across 256 tiny cases. The ten-state partial positive completed to exactly two outgoing glyphs per state. This is a local branching-capacity result for the basic model.

### Power and ambiguity controls

- The initial 375 tiny bias/trie cases agreed on all 41,154 binary assignments. All 324 reset cases of the 108 legal F3 machine graphs and the 30-step F5 noninjective cycle passed.
- Of 2,048 deeper F5 cases, six are impossible only after adding successor consistency. Another 109 reject the first pair-only witness while admitting a different valid partition. Exhaustive replay agreed on 81,920 assignments across all six stronger negatives and eight examples from the latter category.
- The full-size negative with planted equal-depth, equal-sum conflicts kept the original body lengths, per-body histograms, numeric sums and trie geometry. The pair-conflict graph was bipartite at 79 of 101 biases. The successor condition excluded every bias, including those 79, and both proof routes replayed.
- The 141-state minimum at bias 83 leaves `243 × 2^247` distinct reachable prefix partitions after fixing class names at each residue. This is about `2^254.925`. Exhaustive factors and independent inclusion–exclusion agreed. Two separately replayed extremal witnesses differ in the class of 319 of 826 nodes under the same naming convention. The count was also checked against 123,074 binary assignments across 389 tiny bias/trie cases.
- All 72,576 singleton-third-class control assignments agreed with literal machines across 84 tiny triangle cases. Both Eye contradictions at cap two have direct three-edge incompatibility certificates.

### Matched null comparison

All 798 packets and 80,598 bias decisions completed in 1,482.015 s. All five preselected packets per arm replayed at every bias, for 1,010 independently checked null decisions. The suffix arm retained prefixes of lengths 25, 25, 25, 6, 10, 6, 21 and 21. Its largest number of proposals for any body was 30. The minimum-state interval closed on 390 shared-label shuffles and 391 suffix shuffles. Unresolved intervals are counted toward the favorable tail only where their lower endpoint reaches the criterion.

| Null | At least 99 compatible biases | Adjusted p | At most 141 states, including ambiguous intervals | Adjusted p |
| --- | ---: | ---: | ---: | ---: |
| Global label permutation | 76/399 | .77 | 120/399 | 1.00 |
| Trie- and histogram-matched suffix permutation | 43/399 | .44 | 88/399 | .89 |

116 label shuffles and 87 suffix shuffles supply actual witnesses at 141 states or fewer. The margin audit reproduced all 798 seed draws and independently replayed 2,020 bias decisions on 20 additional packets, covering five certified favorable cases in each of the four tails. Neither statistic meets the fixed threshold. The null comparison supports treating these fits as compatibility certificates with substantial freedom.

## Limits

The cap conclusions concern a common post-marker reset, a shared mod-101 affine potential difference, output-driven determinism and a universal prohibition on adjacent repeat glyphs. The two-cap failures at biases 40 and 60 have verified three-cap witnesses. Separate resets, different label numerics and additional encoder constraints are outside the screen. The exact counts concern reachable partial machines. The extension establishes a fixed local branching degree. A shared action law for plaintext symbols remains unspecified. The 914 glyphs are a reused packet, and the ninth message contributes no constraints. Plaintext, a decoding key and the intended mechanism remain unknown.

The screen finished early after covering the full bias menu, a neighboring cap, two reversible restrictions, a matched all-bias negative, the minimum-state census, alphabet-sized branching completions and both null menus. Further iterations of the same capacity test would leave the ambiguity demonstrated by the exact census and the nulls. The next comparison needs an additional action constraint.

## Next

Test whether the 141-state minimum also admits exactly 30 outputs per state under a glyph-only reversible bit update. Combine the geometry of the reversible constraints with per-glyph injective completion and require a supplied positive. About 60 minutes.

WORK_SUMMARY id=W071 verdict=TOOL readable=no gate=none eye_data=yes minutes=35
