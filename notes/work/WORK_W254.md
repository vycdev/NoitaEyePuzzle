# W254 — Seven-move affine obstructions in saved passage maps (Codex worker, GPT-6.2 Sol, 2026-12-04T05:24:44Z–2026-12-04T05:43:32Z UTC)

## Result

Neither archived menu contains a reduced word through seven factors that fixes two glyphs and moves a third.
Two independent traversals of the ordered-triple graph prove that no word of any length has that action on either menu's registered arrows.
Multiplier relations, linear transport, one-gap completion and affine interpolation yielded no contradiction on the same maps.
Whether either menu admits a common affine naming remains open. The work produced no plaintext.

## Test as fixed before running

W254 tests the two archived menus only. The scientific inputs are `results/passage_map_group_structure_20261029/MAPS.json`, `results/affine_certificates_and_bombe_20261029/A_AFFINE.json`, `notes/AFFINE_CERTIFICATES_AND_BOMBE_20261029.md` and `scripts/affine_certificates_20261029.cpp`. The archived runner (read for ordering only) selects A–E as the set {2,8,11,14,17} and W1→E2 as {1,2,3,4}. Preserve those sets and the historical ascending generator-ID order with forward before inverse. An arrow is used in the archived direction, and a word acts left to right. Use the complete saved partial injections on labels 0–82. The archived all-18 shortest certificate is a replay check only. No raw or derived message file is needed to test these fixed maps.

Targeted ledger and map overlap found I2239-6 (unrun), the October 29 length-six census, and later affine checks on different repaired branches or different completion families. The prior census left both of these menus unresolved and used identity and support-set pruning. This test extends those same menus through seven with a stricter prefix-pruning rule. The raw reduced menu sizes are 5,978,710 and 1,098,056 words. These follow from summing 2k(2k−1)^(d−1), d=1..7. The reproducible census also counts words that retain at least three inputs and words with the obstruction at each depth.

Adapt the archived C++ search to each menu separately. Enumerate the lengths 1 through 7 with immediate inverse pairs prohibited. Prune a prefix only when its domain has fewer than three labels or when a previously seen state at the same depth and last signed letter has the identical partial action. Equality is the special case of subsumption used here. Pool word multiplicities when states merge so the supported and obstructing word counts stay exact. Preserve the first word for each state in signed-ID order for a canonical witness. Keep the CPU cap at 1,200 seconds per live menu. A completed length needs every admissible transition at that depth.

Qualify on 16 sparse affine plants and their 16 single-arrow mutations, eight pairs per menu size with the saved support cardinalities. Use seed 20261203254 and draw A–E pairs before W1→E2. Within each menu repeat target cycle lengths 2, 3, 5 and 7 twice in that order. Draw a random common naming, use translation by one on two isolated forward paths of the target length in generator zero, and sample the rest of the arrows from affine maps entirely outside the protected paths. The mutation closes the first path into a cycle by redirecting only its last arrow to its first vertex. At the programmed length the power fixes the cycle and moves the start of the other path. The background shares the affine naming, and isolated paths prevent a shorter obstruction. Independently validate the unmutated coefficient lists and the explicit known obstruction. Use eight small exhaustive cases after the paired plants, in case order, with duplicate/identity, sparse/dense, and affine/non-affine maps. Enumerate every reduced word through seven with a direct scalar path walk, then compare supported and obstructing word counts, the distinct-state census and canonical first witness. An independent dictionary-based recursion will also check the live census without subsumption, with the smaller menu first and a separate 1,200 CPU-second ceiling per menu. Its only early cutoff is when fewer than three inputs survive.

A positive requires a word in one of the two frozen menus with two distinct fixed labels and a third moved label, plus independent composition of its complete action directly from the archived arrows. Any affine map of F83 that fixes two distinct points is the identity, so the certificate excludes a common affine naming for that exact menu. A complete negative sets only a word-length bound. A cap, failed qualification, or disagreement preventing verification stays UNKNOWN for the affected claim. This is a deterministic implication test with affine and certified-corruption controls. It makes no statistical or readability claim and performs no unknown-key recovery.

Write only this note and the W254 script, compact result and generated directories. Historical inputs stay read-only. No commit, push or external contact.

Protocol recorded at 2026-12-04T05:26:38Z.

### Follow-up 1 — Close the word-length bound with the action on ordered triples

Rule fixed at 2026-12-04T05:29:36Z, after the bounded result and before the triple-graph calculation.

Use the same two menus and no additional Eye input. Vertices are ordered triples of distinct labels. For each archived forward arrow set, add edges from every ordered triple in its domain to its coordinatewise image. Traversing an edge backward applies the inverse. A two-fixed/one-moved word exists at some length exactly when one connected component has distinct triples (x,y,z) and (x,y,z') with the same ordered first two entries. An inverse cancellation preserves all three surviving paths and yields a reduced word. If both implementations agree that every component has unique first-two entries, close the two-fixed/one-moved test for every word length. General affine compatibility still requires a separate proof.

Compute components by forward-edge union/find, and independently by a graph walk that constructs outgoing and inverse neighbors on demand. Compare complete component membership, occupied vertex and edge counts, and collision counts. For any positive, do breadth-first path extraction to find a shortest word among all colliding endpoint pairs, with endpoint and signed-ID order for ties. Verify that word's entire action directly from the saved maps. If shortest-path extraction caps, any independently replayed collision path still certifies the obstruction with its observed length. Limit each menu to 1,200 CPU seconds across both graph implementations and path extraction. Validate union/find on the 16 affine controls and 16 known mutations and test both graph implementations against an unbounded partial-action monoid oracle on the eight tiny sets. Isolated vertices outside every generator domain and range cannot collide and need no graph storage.

### Follow-up 2 — Test the affine multiplier constraints on ordered pairs

Rule fixed at 2026-12-04T05:31:39Z, after the triple result and before the pair calculation.

The complete triple graph leaves a stronger necessary affine condition available on the same registered maps. Under a common naming, the nonzero coordinate difference of an ordered pair is multiplied by a generator's slope when that generator acts on both labels. Reversing the pair multiplies the difference by −1. Build the ordered-pair graph from the same signed maps and a reversal edge for every pair. Use one exponent coordinate per forward generator and one for the reversal. A path contributes its signed count vector. A loop forces its multiplier to be 1, since its initial difference is nonzero. Record a spanning-tree path to every vertex and use each edge to generate one exact loop relation. Record the reversal involution relation explicitly. The global relations apply to every component because the slopes are shared.

Work modulo 2 and 41, which together give the order 82 of the nonzero field elements. A sign contradiction occurs if the relations force the reversal multiplier to be 1. A coordinate collision occurs if a pair path has trivial multiplier forced by the relations in both fields and its endpoints have the same first labels or the same second labels but differ in the other label. Equal nonzero differences with one endpoint shared would force distinct labels to have the same coordinate. Use all registered pair edges, without searching for slopes, naming labels or adding map arrows. Count every pair of endpoints of this form. Certify the first contradiction in graph order, prioritizing the sign check, with explicit graph paths and modular identities. Use ascending vertices and generator-ID order for the primary traversal. Replay with a depth-first traversal in descending order, compare both field ranks and the full set of collision endpoints, and verify any selected proof directly from the archived arrows. Cap each menu at 1,200 CPU seconds across both traversals and the proof replay. No collision only closes these multiplier consequences.

Reuse the 16 affine controls and 16 known mutations. Add five single-map controls on F83 after those cases. An observed 3-, 5- or 7-cycle with a separate fixed label must fail the multiplier test, even though no two-fixed/one-moved word exists. The corresponding legal controls are a 2-cycle with a separate fixed label (negation) and a 41-cycle with a separate fixed label (multiplication by a square of order 41). All five use complete arrows on precisely those cycles and the fixed label. The positive replay must establish an exact contradiction, with no significance claim or fitted coordinates.

### Follow-up 3 — Propagate implied linear coordinate relations

Rule fixed at 2026-12-04T05:34:12Z, after the multiplier result and before the linear transport calculation.

Use the same menus and no additional Eye input. Within each ordered-pair component, seed every equality of coordinate differences forced by the complete multiplier relations. It suffices to subtract one representative pair from each other pair in its equivalence class. Add the field-sum relation because a bijective F83 naming uses each field point once. Every row has coefficient sum zero. If any row in their span is supported entirely on one generator's domain, transporting it along that generator gives a new valid row because the affine intercept cancels. Apply this to each forward and inverse map, including supported linear combinations whose separate source rows extend outside the domain. Stop at a fixed point, at a verified forced collision between distinct labels, or at 1,200 CPU seconds per menu. A forced collision means e_x−e_y lies in the resulting relation span for x≠y. Closure without a collision only closes this necessary test.

Replay the live closure with the opposite generator and pair-tree orders and compare both the full relation space and every forced equality of labels. A positive proof must reconstruct the collision row from named pair-path seed equalities, the field-sum row, modular linear combinations and individual transports directly on the archived arrows. On the 16 affine controls check every closure row against the hidden supplied naming. Require collisions in all 16 known mutations and the three forbidden-cycle controls, and zero collisions in the two legal-cycle controls. Add one constructed transport control where two input equations have a shared off-domain coefficient that cancels, so the transported equation exists only after taking a linear combination. No label coordinate or cipher-key search is part of this test.

### Follow-up 4 — Replay pair identities across gaps in the registered arrows

Rule fixed at 2026-12-04T05:37:08Z, after linear transport and before the gap-closure calculation.

A word that fixes two labels acts as the global identity under every common affine naming. Generate a finite set of such identity relations from all non-tree edges of the ordered-pair graph using the archived generators alone, with no pair-reversal edges. Traverse pair vertices numerically, breadth first, in signed generator-ID order. For each rooted loop keep its freely reduced word and the pair of distinct fixed labels. Deduplicate inverse words by lexicographic minimum and verify both fixed paths directly on the original arrows.

Apply each identity to every start label. If the known forward prefix and backward suffix cover all but one step, infer its single missing arrow. If a fully defined word ends at a different label or the inferred arrow contradicts injectivity, the original menu has no common affine naming. Iterate to a fixed point, keeping the complete deduction trace and the original justification for every relator. An independent path replay must verify every added or conflicting arrow. Repeat closure in reverse update order to check the conclusion. Cap each menu at 1,200 CPU seconds across both closures and replay. A negative only closes this finite one-gap propagation test. The newly deduced arrows are logical consequences under the affine hypothesis and are never treated as observed passage matches.

Use the 16 affine controls and their 16 single-arrow mutations. Clean deduced arrows must agree with the planted coefficients. Add three maps whose pairwise agreements force A=B and B=C on disjoint anchor pairs. Make a clean version agreeing on a third region and a single-arrow mutation disagreeing there. Verify the mutant has no original two-fixed/one-moved word, then require this closure to refute it. The controls exercise cross-relator deductions absent from the raw triple graph.

### Follow-up 5 — Try affine interpolation on the proved coordinate relations

Rule fixed at 2026-12-04T05:39:33Z, after gap closure and before interpolation.

Use the fixed linear-transport space proved for each menu. In its quotient, represent the coordinate of label x by the unit row e_x. If e_x is an affine combination of known domain labels of a generator and the same combination of their registered images equals e_y in the quotient, then that generator must send x to y. Compute the combination by modular row reduction, verify its coefficients sum to one, and replay both row equalities directly. Check every undefined input for both orientations of every generator. Iterate only with verified arrows and the original relation space until no arrow can be added. If a forced arrow contradicts injectivity or another forced arrow, prove the conflict from the archived maps and proved equations. If any arrows are inferred, replay the all-length two-fixed/one-moved test on the augmented maps and mark any such result conditional on the verified deductions. Check the same scan with reversed basis and generator orders. Use a 1,200 CPU second cap per menu. A completed zero closes interpolation from this fixed relation space.

Use the 16 affine controls with known coordinates. Also check a constructed pair of four-label parallelograms where three supplied arrows force the fourth and the same one-arrow mutation forces a range conflict. These are symbolic deductions on supplied arrow/equation inputs. The scan does not choose a coordinate naming or affine coefficients.

## What was run

The compiled scan reused the earlier sentinel-table composition and signed word order. It tracked word multiplicity by partial action, depth and last signed letter in place of the earlier support-set and identity shortcuts. The Python census independently expanded each supported word without merging states. The smallest cases used full reduced word enumeration, including words with empty intermediate domains. The saved all-18 witness `M8⁻¹ M9` independently replayed to 17 fixed labels and two moves, 54→82 and 73→14.

Run from the repository root with Apple Clang 21 and Python 3.9.6. Each stage used one process. Two independent replay stages ran concurrently during final verification. No live menu reached its CPU cap. Exact engine timings and SHA-256 digests of the four historical inputs are in the receipts.

| Live menu | Bounded scan, C++ / Python CPU s | All-length graph CPU s | Multipliers CPU s | Linear transport CPU s | One-gap closure CPU s | Interpolation CPU s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A–E | 0.0074 / 0.2324 | 1.1326 | 0.4416 | 0.4982 | 0.2056 | 0.6326 |
| W1→E2 | 0.0009 / 0.0361 | 0.3732 | 0.3709 | 0.3364 | 0.0562 | 0.3746 |

```sh
mkdir -p generated/work_W254 results/work/W254
TMPDIR="$PWD/generated/work_W254" c++ -std=c++17 -O3 -Wall -Wextra -Wpedantic scripts/work/W254/scan.cpp -o generated/work_W254/scan
python3 -B scripts/work/W254/study.py controls
python3 -B scripts/work/W254/study.py eye
python3 -B scripts/work/W254/orbits.py
python3 -B scripts/work/W254/multipliers.py
python3 -B scripts/work/W254/linear_transport.py
python3 -B scripts/work/W254/gap_closure.py
python3 -B scripts/work/W254/interpolation.py
```

Final verification parsed all seven receipts and checked their sizes. They total 1,279,298 bytes, with a largest file of 810,212 bytes. The local compiled binary was removed after verification.

## Results

All 16 unmutated plants passed with zero false obstructions. All 16 single-arrow mutations were detected at their programmed first lengths, four each at 2, 3, 5 and 7. The tiny oracle enumerated 373,418 reduced words across eight fixtures. It matched every depth's supported words, distinct states and first witness. The two live implementations agreed at all 14 menu-depth cells, with zero obstructing words. [Bounded census](../../results/work/W254/bounded.json), [controls](../../results/work/W254/controls.json).

| Menu | Reduced words through seven | Supported words at lengths 1–7 | Distinct depth-seven states | Obstructing words |
| --- | ---: | --- | ---: | ---: |
| A–E | 5,978,710 | 10, 90, 450, 932, 1,618, 2,982, 5,164 | 2,351 | 0 |
| W1→E2 | 1,098,056 | 8, 54, 104, 160, 216, 356, 528 | 249 | 0 |

Union/find and neighbor traversal agreed on the complete component membership, including the absence of collisions. Every one of the 551,286 possible ordered triples per menu was accounted for. A component containing two triples with identical first two entries and different third entries would give an obstruction by following the connecting path. No component had such a pair, so increasing the word-length cap cannot change this result on the original arrows. The eight tiny cases also matched an unbounded partial-action oracle. [All-length census and replay](../../results/work/W254/all_lengths.json).

| Menu | Forward triple edges | Vertices on those edges | Components on those vertices | Off-support singletons | Largest component | Collision endpoint pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A–E | 76,536 | 102,708 | 39,972 | 448,578 | 13 | 0 |
| W1→E2 | 30,900 | 34,002 | 9,942 | 517,284 | 10 | 0 |

The pair graph had 6,806 vertices per menu. Its complete multiplier relations forced neither a reversal sign contradiction nor a same-endpoint difference collision. Linear transport added five independent relations in A–E, reaching rank 22, and stabilized at rank 3 in W1→E2. Neither span forced distinct labels to have equal coordinates. The five single-map controls distinguished the forbidden fixed-point plus 3-, 5- and 7-cycles from the legal fixed-point plus 2- and 41-cycles. All five avoided the original two-fixed/one-moved obstruction. Each stronger affine check accepted the 16 clean plants and rejected all 16 certified mutations where that rejection was its control criterion. [Multiplier proof checks](../../results/work/W254/multipliers.json), [linear-transport proof checks](../../results/work/W254/linear_transport.json).

| Menu | Pair components | Multiplier relation ranks mod 2 / mod 41 | Seed → final linear rank | Word identities checked | One-gap arrows added | Interpolation arrows added |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A–E | 2,114 | 2 / 3 | 17 → 22 | 176 | 0 | 0 |
| W1→E2 | 2,772 | 1 / 2 | 3 → 3 | 36 | 0 | 0 |

The one-gap protocol resolved the constructed chain mutant that the original triple graph could not refute. On A–E, interpolation represented 49 undefined signed inputs using registered source labels, but none of the corresponding output forms equalled a glyph coordinate in the quotient. W1→E2 had no representable undefined inputs. The interpolation replay recovered 1,167 arrows in the clean affine controls with zero errors, and the constructed parallelogram control forced 3→13 and found the planted range conflict in its mutated version. No selected Eye plaintext output existed. [One-gap traces](../../results/work/W254/gap_closure.json), [interpolation traces and control totals](../../results/work/W254/interpolation.json).

## Limits

The all-length claim is exact for words composed from the registered arrows in each menu. Completing a partial map, changing a passage, or adding any other map changes the graph and can change that claim. The earlier refutation for the union of all 18 maps still holds. The follow-ups test necessary affine consequences and leave full common-affine compatibility of either surviving menu UNKNOWN. The only Eye input was archived passage maps and their archived certificate. No message bodies, fitted key, plaintext candidate or owner-gate run was involved.

The work ended before the hour because the full word-length range had an exact decision, the independently replayed extensions had stabilized, and neither completion protocol supplied a new arrow to test. A larger word menu cannot resolve the remaining affine compatibility question.

## Next

A separately scoped exact affine-completion decision for the two menus could use the proved linear constraints and multiplier ranks as inputs, with independently checkable certificates. Estimated cost 90 minutes.

WORK_SUMMARY id=W254 verdict=NOTHING readable=no gate=none eye_data=yes minutes=19
