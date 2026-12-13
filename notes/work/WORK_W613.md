# W613 — Decide whether two hands can avoid three consecutive strokes (Codex worker, GPT-6, 2026-12-13T07:08:13–2026-12-13T08:05:05 UTC)

## Result

No fixed assignment to two hands keeps every run to two strokes, even with arbitrary hand sizes and native row resets.
Two panels suffice for a contradiction, and on complete bodies even the best partition violates 90 of 1,009 triples.
Keeping the two-stroke limit on whole bodies would require 19 of the 83 signs to be usable by either hand.
The shortest achievable longest run is four. Every shuffled control also allows four, and the rule forces no pair of signs together or apart.
This excludes a fixed production rule only. It supplies no hand identities, cipher identification or plaintext.

## Test as fixed before running

Use Batch 30 E. Rebuild triangles independently from rows and check against corpus.py, JSON and CSV. Take natural panel order, omit raw 0, index the 83 distinct body signs by ascending value. A single bit per sign must take both values in every overlapping length-three window, including ABA (forces A opposite B). No piece joins another. Test whole bodies with initial 66, payloads dropping that first cell, and body intervals reset at native row pairs from results/rowlayout_1824_20261126/LAYOUT.json. Cross each with free counts and 41/42 over the whole inventory, allowing complement. Six decisions, no plaintext interpretation or key search. W463 tested relations between aligned windows, I2261-5 proposed header slots. Targeted ledger/map searches found no identical sliding triple test.

Use exhaustive binary branching with forced last literals and cardinality pruning. Replay SAT bits on original pieces and separately require the contrary XOR for every rank pair to detect forced relations. On UNSAT try deleting panels in natural order retaining deletions while still impossible. Check final core and every one-panel removal by independent exact search. Keep witnesses anonymous. A verified contradiction alone excludes that fixed arm. SAT is compatibility only. Caps or failed checks leave affected findings unclear.

Run all six decisions on 99 N packets (independent uniform payload permutations per panel with rejection of doubles including seam) and 24 positive packets (uniform 41-rank subset, begin with 66, sample uniformly among legal next ranks forbidding doubles and monochrome triples, require full inventory). Use Python Random seeded by big-endian SHA256 of W613|arm|replicate with arm N or plant, zero-based draws in panel order. Expect all legal plants to pass. Check both balance modes against tiny brute force including repeated letters. These are exact family decisions with W613-specific controls, no statistical discovery claim.

### Follow-up 1 — Which panels carry the contradiction?

Before subset tests, enumerate the complete inclusion boundary of feasible panel sets in all six arms, using monotonicity. Add the common relaxation that discards both payload-start and native seam crossings (row pairs cut at body 1). Replay all minimal free contradictions with the independent solver and directly check maximal witnesses. Determine the largest number of panels one split can serve and whether independent east/west splits or independent splits per panel could rescue the claim. Pack disjoint contradictory windows by greedily shrinking an UNSAT set then removing its windows, repeating until SAT. Distinguish windows from physical cells (separate packing, removing all touching windows). Use the common relaxation without balance. Each packed conflict requires its own violation or cell repair respectively. Produce a small checkable proof for one conflict. Bounds only, no claim of optimal packing.

### Follow-up 2 — How long must a hand run be?

Before varying the limit, forbid windows of lengths 4 through 8 in the four framings above, both balances. Stop each column at first witness. Infer weaker limits by monotonicity. Replay witnesses literally, verify negative thresholds independently or leave them provisional. Use a first pass of 200,000 nodes per cell, allow a second search up to 100 million nodes per unresolved boundary within the job time. Validate varying lengths by tiny enumeration. No statistical claim, no hand identities published.

### Follow-up 3 — How many exceptions are unavoidable?

Before measuring error counts, weight every physical triple separately, including duplicates. For signs x in {−1,+1}, four times the monochrome count equals the window count plus the sum of all three pair products per window (including loops). Use this weighted cut formulation on the inner relaxation first and on full bodies, then payload and row resets if practical. Seek a certified lower bound by adding a diagonal making the symmetric pair matrix positive definite and subtracting its trace, with integral checking. Upper bounds must be explicit anonymous splits recounted by scanning runs. Try branching on sign relations to narrow the gap. A search cap (up to 600 CPU seconds per frame, 2,400 total) cannot certify a minimum. Report only proven bounds, distinguish free and balanced. Compare tiny cases to enumeration. Use the resulting lower bound also for resets (each seam can remove at most two triples) and arbitrary relabellings of individual cells (at most three).

### Follow-up 4 — Is the first feasible limit informative?

Before testing forced pairs at the four-stroke limit, take the strongest arm (whole bodies, balanced). Try the opposite relation for all 3,403 pairs. A second solution can discharge multiple pairs at once by literal XOR comparison. Independently validate every solution by direct scanning. Any forced relation needs complete infeasibility in two solvers. If none are forced this extends to all weaker arms. Compare the same 99 N packets across all four frames at the balanced four-stroke limit, and test the weakest free three-stroke limit as the other endpoint. Report fit rates, not a significance test. Also generate 24 new balanced legal four-stroke plants using the original sequential rule with a length-five veto, namespace four, and check the same endpoints. A 200,000-node cap per decision leaves that case unknown.

### Follow-up 5 — Could routine breaks or a header exemption rescue two strokes?

Before testing breaks, allow a shared periodic reset every d cells, d from 3 through maximum body length, every residue for the cut before body clock t. Use body clocks, drop triples straddling a cut, no seam joins. Test both whole bodies and inner windows. Record feasibility for all phases free and balanced. For d≥7, prune a phase if its retained constraints contain a known UNSAT subset. For arbitrary breaks chosen separately in each panel derive a certified lower bound from the error study. Separately find the least common leading trim allowing a split on the remaining suffixes, both with and without native resets, free and balanced. Independently verify the transition and all potentially decisive negative periodic cases. These are deterministic sensitivity analyses. No fitting of a decoder or attribution of actual breaks.

### Follow-up 3 verification

Replay the completed branch proofs by emitting a preorder stream of branch pairs and terminal diagonal certificates during a deterministic rerun. Independently reconstruct every terminal objective from the original triples, check both branches at each split and use integer elimination with a different scale and rounding. The verifier must consume the entire tree and justify the claimed minimum, irrespective of how branches were proposed. For odd n also permit adding (sum(x)^2 − 1)/8 to the objective. This is integral, nonnegative and zero on balanced assignments, so its minimum is a lower bound for the balanced minimum. Use it where the free witness misses balance.

### Follow-up 6 — Independently phased panels and irregular breaks

Before allowing independent breaks, take the strongest body and weakest inner framings. First find the largest possible minimum spacing d between consecutive added cuts in each panel. No constraint at the ends. Cuts may be irregular and chosen independently for every panel. Existing exemptions stay free. A monochrome window starting at t requires at least one cut in {t+1,t+2}. Test feasibility on partially assigned signs by covering those intervals in order. When a cut is needed, place it as early as spacing permits. Earlier placement can lose coverage of the next interval, so use a full two-position dynamic program instead of trusting a greedy choice. Cross-check using independent certificate replay. Test d=3 upward until a proved failure, both balance settings, 120 CPU seconds per search, skip by monotonicity. For periodic schedules with common period but independent panel phases, test each d=3 through that upper boundary, intersecting allowable residues per panel. Repeat with independent periods per panel from this range plus any larger periods that cannot already be ruled out (through maximum panel length). Check tiny instances against exhaustive enumeration and replay positive schedules literally. An unverified negative or cap remains unknown. No statistical claim.

Implementation choice before the break search. Encode cut positions explicitly in CNF for the exact search, avoiding reliance on partial-state greedy pruning. Use the two-position DP to independently check irregular feasibility on witnesses and tiny graphs. Check negative proofs by exact resolution. For variable periods allow a relaxation per panel of either a small periodic schedule or arbitrary cuts with spacing at least D, increasing D if necessary. UNSAT covers all larger periods. SAT counts only if it also has genuine periodic schedules.

### Follow-up 7 — Independent spacing check and panel-specific periods

Before a second spacing implementation, encode each potential monochrome window by the two possible witnesses for its cut (left or right). For every two windows in the same panel, prohibit witness pairs at distances 1 to d−1. Also add the implied contradictions between both monochrome events when no compatible pair exists. Use equivalent CNF projection for independent panel phases by eliminating explicit cut sites and letting each selected phase directly forbid violating windows. Use this implementation to replay decisive negatives, and resolve any capped cases at spacing 5 or 6 plus 7 if needed, up to 300 CPU seconds per such decision. Retain any earlier caps separately. Where the strongest framing survives balanced and the weakest fails free at consecutive spacings, infer the intervening framings directly. Check tiny exhaustively.

### Follow-up 8 — Ambidextrous signs

Before testing exceptions to fixed hand identity, let up to k of 83 signs be usable by either hand, with an independent choice on each physical occurrence, including repeated endpoints. Preserve the two-stroke limit exactly. Each non-exempt sign has one fixed hand. Use body and inner framings, no extra cuts. Require an unrestricted lower bound and seek constructive 41/42 default-chart upper bounds. The relevance is a central or shared keyboard key, or symbols written by either writer. Test whether a few such keys suffice. Use CNF with default signs, per-occurrence hands and a cardinality bound on flexible ranks. For a faster necessary condition drop all triples touching a flexible rank. Independently validate the low-k exclusion via complete enumeration of rank subsets through k=2, with a second solver and direct physical replay for any survivor. Check tiny problems by brute force. Allow up to 120 CPU seconds per bound, up to 900 CPU seconds total. Use increasing k from 1 until first cap or compatibility, then seek a feasible upper bound by descending from 30 or binary search. Report an interval if the two ends do not meet. No statistical inference.

### Follow-up 9 — Is the panel conflict just a consequence of the shuffle?

Before new controls, randomize each panel by an independent bijection of ranks fixing every sign occurring in its first 24 body cells (99 packets, arm bijection). Fixing the prefix leaves its exact symbols in all their later positions as well. This preserves within-panel equality patterns, all ABA constraints and each panel's individual feasibility. Repeat the six primary decisions and the maximum compatible subset calculation on inner windows, counting triples of panels admitting a common split. Compare with the original 99 N packets. Independently replay the weakest negative for every control with the bit-mask search. Aim to characterize saturation of this family test, without testing a new statistical prediction or selecting a favourable tail.

### Follow-up 10 — Maximum fixed signs on one or both hands

Before computing the maximum, note that the signs used exclusively by one hand must form a set containing no complete window. Find the largest such set by exact include/exclude search, with a clique-cover upper bound from the incompatible pairs left by included signs. Twice that maximum bounds the number of fixed signs. Where tractable enumerate sets near the maximum, and bound the largest union of two by checking disjointness. A large union is only a relaxed witness because flexible strokes can interact in overlapping windows. Recount candidates literally, cross-check tiny sizes by enumeration, validate the boundary by independent branching if practical. Try inner and body, up to 600 CPU seconds per frame for this new bound and 300 seconds per independent replay. Only completed enumerations count.

### Follow-up 11 — Exact period projection

Before a final check on independent periodic pauses, exploit the fact that a cut schedule of period d also fits every divisor of d at least three, with the reduced residue. It suffices to admit period 4 and odd primes up to 136 (larger periods can supply at most one cut). For each panel, introduce a variable for each possible cut and force any active cut to propagate its residue for each candidate modulus. Two different residues forbid that modulus. Compress the encoding by using binary digits of the selected residue instead of all pairs of positions. As a smaller initial relaxation allow odd primes through 7, period 4, or arbitrary spacing at least 11. If the relaxation fails, all periods fail. Otherwise try the exact menu. Independently validate the domain projection on tiny exhaustive and full-length synthetic bad-start sets by literal enumeration of periods and phases. Cap 450 CPU seconds per run, stop at verified weakest free failure or strongest balanced witness where monotonicity permits. This addresses the mixed-schedule caps only.

### Follow-up 12 — Joint exclusive sets and physical completion

The single-hand limit leaves a gap. Before pairing smaller sets, branch on the larger exclusive rank set A first, then bound the other hand B on its complement. For target total T, require |A| ≥ ceil(T/2) and |B| ≥ T−|A|. For each A force every non-A occurrence sharing a triple with two A occurrences to B. B choices must avoid a triple completed by those forced positions. Use the resulting unary, binary and ternary prohibitions to bound B exactly by clique covers. For each potentially improving pair, test physical completion of every piece by a two-bit suffix DP and replay every claimed witness. Physical choices for shared ranks are independent. If the two exclusive sets have size at most 41 each, a balanced default chart is always possible by assigning the remaining ranks appropriately. Cross-check tiny cases by exhaustive wildcard enumeration, validate the largest-set count by a distinct order. Allow 600 CPU seconds per frame on the inner and body extremes, including exploratory thresholds, retaining a lower bound from every completely rejected target. No negative inference from caps.

### Follow-up 13 — Constructive bounds for shared keys

Before trying to tighten the other end of the interval, minimize the number of failed two-bit suffix scans at fixed shared-key count with a heuristic. Start with 26 shared ranks, descend one at a time after a witness. Use fixed seeds from SHA256(W613|construct_FRAME|0), first 32 bits for mt19937. Mutate the exclusive/free designation by exchanging two signs or changing an exclusive hand, and accept uphill changes with exponentially decreasing temperature. Maintain at most 41 exclusive signs per side. At most 100 independent cooling cycles of 50,000 proposals per k and 120 CPU seconds per frame in total. Keep only direct witnesses verified by independent string reconstruction over every piece. No inference from failing to find a witness. This supplies anonymous compatibility bounds only.

## What was run

All scripts under `scripts/work/W613/`, compact JSON under `results/work/W613/`. From the repository root use Python 3.9.6 with `-B` and assertions enabled. Set TMPDIR to the absolute path of `generated/work_W613/`, also the executable directory. Compile with `clang++ -O3 -std=c++17` there, matching source stems (also compile cut.cpp as cuttrace and sat.cpp as sat2). No package dependencies. The Python on PATH was python3. No changes to the ledger or index.

* `screen.py` and `nae.cpp` (13.5 s) used chronological propagation on incident edges. When all but one distinct variable have the same colour, the remaining variable must differ. A single-variable edge fails. Try both colours except for one global complement. `verify` independently represents each unsatisfied colour demand as a bit mask, removing assigned variables and forcing singleton masks.
* `boundary.py` (18.1 s), `proof.py`, `threshold.py` (1.0 s), `replay.py` (5.0 s), `flex.py` (14.2 s) and `breaks.py` (102.0 s) cover the panel lattice, disjoint conflicts, alternative run limits, forced pairs and periodic/trim sensitivity. Run each with no arguments. In proof.json, starts are [panel index, body clock] in natural zero-based order. Give the anchor colour 0 by complement. Each node lists forced edge indices in order, followed either by a contradictory edge or a branch rank and its two child proofs. No inferred hand chart is stored.
* `cut.py tiny`, then `cut.py FRAME SECONDS [PENALTY]` with inner 300, body 300, payload 265, rows 265, inner 260 1. `check.py FRAME PENALTY` with the same five pairs (default penalty 0 must be explicit there). Each check streams a new proof directly from cuttrace to check. No bulk proof files. C++ proposal generator mt19937(613), one process per frame. The five first searches used 240.95 CPU seconds combined (rounded), the streamed reruns about 267 CPU seconds in the optimizer plus concurrent verification.

* `rhythm.py` with arguments tiny, inner, body separately and `sat.cpp` used explicit cut variables. Two signed clauses per window require either mixed signs or a cut after its first or second cell. At-most counts use unary prefix counters. Each learned clause, including final empty clauses, is checked by a separate resolution replay over the input and previously verified clauses. Every positive is checked on the actual windows. The SAT engine has 750,000 conflicts per case, or 3 million with the compact option used by later scripts, checked every 512 conflicts along with CPU budgets. Compact mode forgets older long learned clauses for propagation only.
* `project.py tiny` and `project.py inner gap_6_0 mix_8_0` use the second formulation. Each monochrome window must activate a left or right cut. For two windows at start distance h and choices i,j in {0,1}, ban 0 < h+j−i < d. This allows sharing exactly one cut. Forcing both monochrome events at distance 2 through d−2 would make every choice incompatible. This implies the redundant five-stroke ban at distance two when all intervening cells are included.
* `ambidextrous.py` separately with tiny, inner and body, `panel_null.py` with no arguments, `onehand.py` and `joint.py` with tiny or the explicit bounds below. The latter two compile from their corresponding C++ files. All SAT programs use a single thread. Scripts launched from the repository root import only local modules and the Python standard library.

## Results

The two carriers and physical extraction agree for all 1,036 raw signs. Body lengths are 98, 102, 117, 101, 136, 123, 118, 119 and 113. Body 0 is value 66 throughout. Independent panels share the rank map. The original arms all fail even without the balance restriction. Both count settings yielded the same core within each frame. The independent solver's node counts are for the core, then for dropping each panel in listed order.

| Frame | Physical triples | Distinct rank sets | Irreducible panel core | Independent nodes, free and balanced |
|---|---:|---:|---|---|
| Body | 1,009 | 891 | E4 E5 | 79, 24, 12 |
| Payload | 1,000 | 889 | E4 E5 | 75, 24, 14 |
| Row pairs | 941 | 825 | E4 W4 | 61, 22, 13 |

In **each** of the six cells 0/99 N and 24/24 legal packets fit. No original Eye SAT arm required a forced-pair test. Two solvers agreed with brute force on 800 tiny decisions (535 feasible, 265 infeasible), including loops and ABA, plus 480 variable-width decisions. No plaintext outputs were generated.

### Follow-up 1 results

All nine panels work separately, no three together. The number of feasible panel pairs out of 36 is 12 body, 13 payload, 23 row pairs and 23 inner (row pairs without the initial 66). Both balance columns give identical subset families. The minimal obstructions comprise respectively 24, 23, 13 and 13 pairs plus 5, 6, 27 and 27 triples. Even separate east and west partitions fail. Exactly five partitions suffice if panels can choose freely among charts. At least five are needed by the two-panel maximum, and E1/E2, W1/E4, W2/E3, W4/E5 and W3 separately are a covering in the strongest balanced arm.

Within 932 inner windows there are eight disjoint sets of incompatible windows and, separately, five incompatible sets with disjoint physical cells across sets. The example proof uses 77 triples and 17 tree nodes. I checked the tree directly against CSV row pairs and verified that the two inclusion boundaries classify every one of the 512 panel subsets exactly once per frame. These first lower bounds are superseded by the cut calculation below.

### Follow-ups 2 and 4 results

| Forbidden window width | Body | Payload | Row pairs | Inner |
|---|---:|---:|---:|---:|
| 4, infeasible in both modes, search nodes | 602 | 568 | 988 | 1,098 |
| 5, feasible in both modes, search nodes | 46 | 46 | 33 | 33 |

This gives a minimum longest run of exactly **four**. The second solver used 1,269 nodes on the weakest width-four instance rebuilt from 889 CSV windows. Its contradiction covers every stronger arm. Direct replay of a balanced whole-body witness gives the other direction. Eleven additional balanced whole-body solutions reversed all 3,403 pair relations relative to the first solution, cumulatively. Opposite was enforced by a binary edge and equal by a common opposite dummy with its own complement to preserve the balance bound. Thus no relative hand assignment is forced. All 99 shuffles and 24 new four-stroke plants failed the weakest three-stroke rule and passed all four balanced four-stroke rules.

### Follow-up 3 results

| Frame | Exact minimum violations free | Exact minimum balanced | First diagonal lower bound free | Free proof leaves |
|---|---:|---:|---:|---:|
| Body | 90 | 90 | 65 | 17,100 |
| Payload | 90 | 90 | 65 | 20,568 |
| Row pairs | 81 | 82 | 57 | 24,366 |
| Inner | 81 | 82 | 57 | 25,977 |

For a triple a,b,c the indicator is (1 + ab + bc + ac)/4 in signed colours. Write eight times the total as C + xᵀAx, absorbing self-products in C. Branch on a product ±1, substitute and recurse. If A + diag(d) is positive definite, C − sum(d) is a strict lower bound. Thus C − sum(d) ≥ 8(U − 1) excludes improvement on integer incumbent U. Unit-vector relaxation and random rounding propose diagonals and splits. Only integer checks prune. At each Schur step, truncating a quotient introduces error under one unit per entry. Subtracting the remaining dimension on the diagonal dominates that error by diagonal dominance. The independent checker reconstructs each terminal matrix from CSV triples and the signed groups on the path, eliminates in reverse order at four times the scale with nearest rounding and subtracts half a unit per entry rounded up on the diagonal. It consumes both children and checks EOF. Root diagonals additionally pass exact fraction-free principal-minor checks. On 120 tiny problems including repeated labels, optima match brute force.

The inner balance penalty proof used another 41,334 leaves. Its lower bound 82 applies to row pairs by inclusion. Both have literal balanced witnesses at 82. The optimizer's returned sign strings were rescanned by run lengths, with each run of length r contributing max(0,r−2). The balanced body witness contributes 5, 10, 9, 7, 15, 14, 6, 11 and 13. At least 45 extra cuts or 30 cell changes are needed for bodies, even with no balance requirement. For inner windows at least 41 cuts or 27 cell changes are needed. These necessary counts assume one kind of intervention at fixed coordinates. Sufficiency is unknown.

### Follow-up 5 results

Every one of 9,313 period/phase settings per frame fails free and therefore balanced. Grouping phases by the clauses they all retain gave 1,503 independently checked contradictions per frame. Testing a common header exemption instead requires discarding [0,88) on every body (217 triples retained), or [0,86) with row resets (221 retained). These minima agree across balance choices. One fewer discarded cell fails for each, leaving 226 and 230 triples respectively. An exemption of just the first 24 cells cannot rescue the rule.

### Follow-ups 6 and 7 results

For arbitrary extra breaks, the largest possible minimum spacing is **five cells**. A balanced whole-body witness with 137 cuts passes at five. The inner free problem fails at six even with the two exemptions. This brackets all four frames and both balance rules. Ends have no minimum spacing. These deliberately free pauses provide no historical evidence for pauses in the messages.

The explicit-cut searches took 764.1 s body and 825.0 s inner, including 134 independent-phase tests in each. All periods 3 to 136 failed in both, even without balance. Longer periods can put at most one cut per panel, already covered by 136. Explicit-cut spacing six hit the 120 s cap in both frames. The second formulation proved inner infeasibility in 327,225 conflicts (29.43 CPU s). Both formulations matched all 360 tiny enumerations (101/120 irregular, 98/120 common-period and 107/120 mixed feasible). The positive check keeps possible cuts for each successive monochrome window, requiring the same cut or at least d cells from its predecessor.

Allowing each panel either period 3 or 4 or arbitrary spacing ≥5 hit the body cap. Inner passed that relaxation without an actual periodic witness, then capped when permitted periods 3 through 7 or spacing ≥8. The projected inner search also capped on this latter relaxation after 300 CPU s. These caps alone do not decide independent periods.


### Follow-up 8 results

The direct SAT encoding ruled out 1 through 6 flexible ranks even after both exemptions, and on full bodies. It matched 180 exhaustive tiny decisions across the full and relaxed rules (55 feasible in 90 per rule). Independently deleting all windows touching each of 3,403 possible pairs still left a contradiction on the inner windows every time. This covers singletons by containment.

At 7 flexible ranks both unrestricted searches capped. With a balanced default chart, inner succeeded for 30, 27 and 26, with caps at 18, 24 and 25. Body succeeded for 30 and 27, with caps at 18, 24, 25 and 26. The stronger lower bounds below come from a different method. The CPU totals for these SAT searches were 368.53 s inner and 419.84 s body. Each flexible rank may switch independently at every occurrence. The default chart can label shared ranks arbitrarily to complete the 41/42 count.

### Follow-up 9 results

All 99 prefix-preserving panel bijections also failed all six original arms. Every control in both sets admitted nine individual inner panels. The inner compatible pair median was 22 for N (range 15–30) and 24 for bijections (19–31), versus 23 observed. No N packet admitted three panels together. Twelve bijections did, with 13 compatible three-panel subsets total and no four-panel subsets, in each balance mode. The weakest full-packet contradiction was independently replayed on all 198 packets. Runtime 113.5 seconds. These are comparison counts only.

### Follow-ups 10, 12 and 13 results

The largest single exclusive hand can contain 36 signs on bodies (20 maxima) or 37 on inner windows (32 maxima). Any two maxima overlap on at least 17 or 16 signs respectively. In `onehand.py FRAME SECONDS 0 ORDER` the base frequency order 0 (300 s allowed) and the randomly relabelled tie order 2 (100 s allowed, seed arm order, replicate 0) agreed on all counts in 2.4–2.7 CPU s each. Reversing the frequency order (1) capped at 75 s for both. In 160 tiny cases, both forward and reverse runs matched literal enumeration, counting nonempty optima. Every time a rank is admitted, the remaining pairs sharing a window with it become incompatible. A clique of incompatible ranks supplies at most one more rank. Branching in reverse order of the resulting clique cover bounds each remaining prefix by the number of cliques.

**Exactly 19 signs must be shared on whole bodies.** For the lower bound suppose at least 65 signs were exclusive. Label the larger exclusive hand A, so it contains at least 33 signs. Exhaustively enumerate A and for each candidate try B disjoint from A. At any window already containing two A strokes the third stroke must be B, even when its rank is shared. In a window free of A, each such forced occurrence reduces the number of B-exclusive signs needed to violate the rule. Remove forbidden ranks and add forbidden pairs accordingly. No pair survived to require the final suffix check on bodies. This necessary condition excludes even an unbalanced chart with 65 exclusive signs.

For the other direction, `construct.py body` and `construct.py inner` (compile construct.cpp) each found witnesses at every k from 26 through 19. Their final exclusive counts were 33/31 and 34/30. Each of the 19 other signs was actually used both ways in independent reconstruction. Thus both permit balanced defaults. The heuristic used 7,551,856 and 6,715,426 proposals in 41.32 and 23.90 CPU s. It failed to construct 18 in either frame. Only the exact search can supply a lower bound.

`joint.py FRAME T SECONDS 0` uses nondecreasing rank frequency in the clique cover. For each frame in body, inner order, the first targets 66, 68 capped at 70 s. Targets 67, 69 completed in 18.24 and 21.40 CPU s (160 s caps). The packed implementation (`-DPACKED` to jointfast, append `--packed` to the Python command) forms forced-position masks on blocks of 120 starts with a two-start halo on both sides. It reproduced both complete node counts at targets 67 and 69 within 35 s each. Both versions ran `tiny` with 160 instances in both orders, checking the physical optimum against enumeration of every ternary rank assignment.

At target 65 on whole bodies, both versions exhausted 103,124,524 nodes, testing 5,389,795 larger exclusive sets (9,277,835 nodes in B searches). Scalar took 118.35 CPU s with cap 310, packed 76.65 with cap 450. On inner, the packed target 67 completed in 117.37 CPU s with cap 255, testing 10,194,052 larger sets in 158,174,056 nodes. The scalar replay at 67 matched all counts in 171.51 CPU s with cap 220. The inner minimum is therefore within **17–19 shared signs**. In the joint receipts, limit is the best total reached or the original target minus one if no witness reached target. It is an upper bound on exclusive count only when complete is 1.

### Follow-up 11 results

`moduli.py tiny` matched all 200 small decisions and 300 full-length schedule checks. A selected period forbids two different bit values in any residue digit of the active cuts. Conversely, if all chosen cuts agree modulo that period, adding every other cut in the same residue class cannot introduce a bad window. The smaller relaxation (`moduli.py inner 11 0`) hit the conflict cap at 3,000,320 conflicts, 407.39 CPU seconds. The exact menu (`moduli.py inner 0 0`) hit the 450 s cap at 1,922,560 conflicts. Independent periods remain **UNKNOWN**. No actual periodic witness came from the mixed searches.

## Limits

These tests concern a single global assignment of observed trigram signs, ordinary forward order and the specified resets. They leave open changing assignments, different reading orders, hidden strokes and rules on a plaintext alphabet. A common-period failure does not settle different periods. The controls show how readily unrelated packets fail this restriction. No fitted cipher key, plaintext, significance claim or recovery-gate credit.

I launched at most two search jobs at once. During cut proof replay I also ran streaming checker subprocesses concurrently with their producers, so more than two processes could use CPU during that step. To reproduce within a strict two-process ceiling, run each check.py alone. All generated executables are rebuildable. No staging, commit or push. The fixed rule, its run threshold and the whole-body shared-sign minimum are decided. The unresolved extensions would need fresh search budgets.

## Next

* To settle independent periods, split the residue proof by the panel forced to use period 3, 4 or 5. At least one such panel is necessary by the spacing-six result. Budget about 1–2 CPU hours and retain UNKNOWN on caps.
* To narrow the inner shared-key interval, branch on how many exclusive signs each side gets before enumerating occurrence constraints. Budget about 2 CPU hours for targets 65 and 66, with no guarantee of completion.

WORK_SUMMARY id=W613 verdict=NOTHING readable=no gate=none eye_data=yes minutes=57
