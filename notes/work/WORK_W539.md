# W539 — Bound reader demand for alternating end insertion (Codex worker, GPT-6, 2026-12-12T11:26:10Z–2026-12-12T12:45:45Z UTC)

## Result

All 12 alternating schedules require 62–67 shared positions on 83 cards. Even the best forces 62 from returns alone, so none can use 27 or 30.
Allowing separate schedules through period 24 still fails. East 3 and West 3 alone cannot share 30 readers.
Even with the opening ignored and extra unseen cards allowed, no common schedule that avoids three same-end insertions in a row can use 30 positions.
On 83 cards, even one wrong-end insertion in such a schedule cannot suffice.
These are capacity bounds. They supply no plaintext and leave more general updates open.

## Test as fixed before running

The primary plan was recorded before Eye measurement. Each follow-up was added before its own run. Use batch E including every body head (exclude raw 0 only), reconcile physical triangles, JSON and CSV per scripts/corpus.py. Distinct cards on 83 sites, one shared anonymous set of absolute zero-based read positions, arbitrary choices from it, independent initial orders. After emission remove that card and insert at the specified end. Restart the schedule at each panel. Use all phases of both orientations of FB, FFB, FBB, FFBB (24 declarations, 12 distinct schedules), plus F and B as controls. No deck fitting or plaintext search.

For a repeat count distinct intervening cards last sent to the same end as the prior occurrence, reflect back distances to absolute positions. For a first visit take the untouched interval between the two piles. Count distinct forced points and add a minimum stabbing set of the remaining intervals by earliest finish. Save disjoint witnesses and verify via independent pile simulation and latest-start greedy. Reject at 30 only with >30 disjoint demands, also tabulate compatibility at 27. All schedules excluded gives NOTHING, survival gives compatibility only. Incomplete work or failed checks give UNCLEAR. The deterministic bound has no sampling assumption.

Exhaust n=1..6, lengths 0..5, all binary insertion strings, all physical walks and initial orders (label symmetry allowed), checking the full product of legal positions and minima by subset enumeration. Check supplied 27 and 30 site packets on all schedules, with shared reset deck, fixed head 66 and no doubles. For the batch structural control benchmark use 24 positives per size (two per distinct mixed schedule) and 24 matched negatives per size (N1 shuffle of each), recompute the minimum complete demand over the mixed menu against 199 independent N1 surrogates per packet. Require ≥18 positives and ≤2 false calls per size at demand ≤size and inclusive lower p≤.05. This checks sensitivity separately from exact impossibility. SHA256(W539|arm|case) big-endian seeds. No statistical Eye claim.

Prior overlap: notes/IDEAS.md endpoint compatibility preflight (results/tier1_endpoint_deck_preflight_20261010/RESULT.json) reports 59 full / 56 body16 single-end ranks. 1163-MTFRANK27 prints ranks directly. W057 treats holds, I2295-4 gap floors. Targeted ledger and research-map searches found no identical two-end test. Here the last insertion side matters and first visits count too.

### Follow-up 1 — independent panel schedules

Fixed after the common mixed minimum of 62. Allow each panel to choose any of the 12 mixed schedules independently, then any binary word of period ≤4 (deduplicate primitive rooted words, include both constants). Retain the common bank. Compute both exact packet minima by branching on panels with monotone forced unions and first-visit constraints, certifying the winning combination by disjoint demands. Independently rule out smaller values in a different panel order and check small submenus by brute force. Also give per-panel minima to test even private banks. Reject only certified demand above budget. No inference from counts of equivalent descriptions.

### Follow-up 2 — longer binary periods

Allow every rooted binary word of lengths 1 through 24 (the last common head cut), resetting at body clock 0. Count all descriptions, including nonprimitive ones, pairing global complements by deck reflection. Compute exact minimum forced and full demand by period for the shared law, with an independent count of forced minima and full replay of winners. Separately let every panel have both its own bank and its own word of length at most p. Find the first p at which all panels can individually meet 30 and 27, or prove no such p through 24. For that relaxation only, stop increasing p once both thresholds are met. Preserve winning words and replay. No unknown deck or source search. Test the enumeration against direct scoring on short words and supplied-reader packets. A surviving demand certifies only the anonymous relaxation.

### Follow-up 3 — let the reader choose either end

A shared reader could count from the moving end instead of a fixed front. Allow *any* per-event choice of counting end, independent of the insertion rule. For each of the 12 schedules and both constants test all deck sizes n≥83 with distinct cards, allowing never-emitted cards. Fold each position r to min(r,n−1−r) and take the image of the whole first-use interval. Prove when this stabilizes. Compute exact forced and full folded minima with disjoint witnesses and a direct two-orientation feasibility replay. Check synthetic walks using randomly reflected readers, small-deck subset enumeration, and the original fixed-front menus for all n as comparison. Reject only by certified demand >30. If the folded test still excludes the 12 words at n=83, also check the return-only folded bound for every common period through 24 at 83, replaying the best words independently and checking first visits wherever ≤30.

### Follow-up 4 — how many reads must break the rule?

For the original 12 schedules and both single-end controls at n=83, permit a draw outside the shared bank but keep every insertion unchanged. At 27 and 30 maximize covered events by exact interval dynamic programming. Compare with the independent bound from keeping the most frequent forced sites alone, and replay via a second optimization from the other end. A positive deficit excludes up to one fewer exceptional reads than the minimum. Verify on exhaustive small interval systems and supplied walks. Also locate the shortest single-panel contiguous span forcing >30 sites under every original phase, treating preceding positions as entirely unknown. Repeat with starts ≥24, report absence if none. Verify the length boundary by an independent scan. The result is a deterministic local obstruction or an exact exception count, with no claims about corrupted glyphs, skipped updates or statistical rarity.

### Follow-up 5 — locate the private 27-reader boundary

East 3 alone still fails at 27 through length 24 in Follow-up 2. Continue just that panel, unchanged and with both implementations, at lengths 25 through 30 (largest requested reader count), stopping at the first full minimum ≤27. Replay any crossing. A miss closes only this finite extension.

### Follow-up 6 — isolate the effect of sharing the bank

At period cap 24 the individual 30-reader obstruction disappears, while a common schedule still requires 57. Keep only a shared 30-reader bank and let each panel choose any rooted word of any length 1–24 separately. Test the necessary pair E3 and W3, the last panels to reach 30 individually. Enumerate every individually feasible return mask, retain both reflections for W3, and test union size ≤30. Independently enumerate mask populations and check pair compatibility a second way. If any pairs survive, apply full interval stabbing on those pairs. Zero compatible pairs would exclude every packet combination. A surviving pair only leaves the packet open. Verify on two-panel supplied walks and brute tiny menus.

### Follow-up 7 — arbitrary switches between opposite-end pairs

Relax FB/BF to an arbitrary common sequence of two-clock blocks, each independently FB or BF. This also covers FFBB with a suitable phase. Check both alignments (paired from 0, or arbitrary singleton at 0 then paired from 1), including a free final singleton. Test 83 fixed-front sites at 30 with identical resets. Use any contiguous clock range shared across panels as a necessary condition, counting only returns wholly inside it. Select the most return-rich block-aligned span of 60 clocks per alignment (ties earliest), then grow by adjacent whole pairs if necessary, taking right first when possible. Branch on pair orientations, cutting a subtree only on >30 forced sites. Use complement symmetry. Record visited leaves or subtree counts by depth. Replay independently with different bit updates and check short exhaustive and planted cases. A complete cover by rejected subtrees certifies exclusion for arbitrary tails. Cap at 600 seconds per implementation per alignment, incomplete remains UNKNOWN.

### Follow-up 8 — remove the period assumption for the whole original menu

Every original mixed word avoids FFF and BBB cyclically. Test every common schedule obeying just that run limit, with no bound on period. Use forced returns alone on a contiguous span. Choose an efficient nested sequence of spans by estimates of live search nodes on deterministic trial words, then enumerate exactly by extending one side at a time, retaining both choices unless a triple would form. This ordering cannot alter a valid rejection. Prune only on >30 forced sites in fully assigned gaps. Use reflection and count all pruned completions by a suffix/prefix recurrence. Independently re-enumerate with alternate rank calculations, test both on short brute cases and positive walks. Initial target length 64, grow up to 128 if a necessary-condition survivor remains. Cap each implementation at 1,200 seconds, UNKNOWN if incomplete. No schedule fitted for recovery and no statistical claim from traversal estimates.

### Follow-up 9 — which relaxation permits the original words?

The original menu still needs 33 if a common reader may count from either end. Conversely even private schedules in the original menu require 59 fixed-front sites. Combine both changes at n=83, retaining a shared bank. Find the exact folded return and full minima across 12⁹ choices and, separately, 22⁹ using all words of period ≤4. Use the same two independent optimizations and exhaustive three-panel checks as Follow-up 1. Replay both orientations directly. A minimum ≤30 or ≤27 demonstrates compatibility of this relaxation only.

### Follow-up 10 — can a common clock supply the reading direction?

The 30-reader folded survivors at periods 22–24 assume free orientation at every draw. At n=83 enumerate every common word through 24 with ≤30 folded returns, then retain all with full demand ≤30. Independently enumerate the forced survivors by Gray order. Test one arbitrary binary reading direction per **absolute body clock**, shared across panels. This includes any periodic read clock. Where the returns alone exhaust 30 distances, each noncentral distance must use exactly one of its two sites. Each forced read thus fixes an XOR between that site's orientation and the clock direction. Check consistency by parity components and independent propagation. Any contradiction excludes the word even without first visits. For consistent return systems, also test the more restrictive equal-period read clock and report the scope of any remaining ambiguity. Validate on supplied reflected walks with known bank orientations and on small complete parity systems. No Eye recovery. No statistical selection.

### Follow-up 11 — does the nonperiodic obstruction require the opening?

Treat clocks 0–23 as unconstrained on every panel, with any independent incoming order. Test the identical no-three rule only from clock 24 onward. Use the same two independent return certificates on a new traversal inside [24,136), optimizing contiguous search order as before. Use a longer 36–64 planning range, 256 trial words per width and a zero estimate for cells with no survivors (estimates affect order only). Stop only on complete rejection, a return-only survivor at full span, or 1,650 seconds per implementation. If expected traversal exceeds 30 billion live nodes, restrict the irregular search to opposite-end pair blocks on the suffix, both alignments, by the already verified two block methods with the same 600-second caps. Report the exact scope. This is a robustness check for unknown opening treatment. No change to the primary frame.

### Follow-up 12 — do unseen cards affect the irregular proof?

For each successful run-limited obstruction, maximize the same-end depth of every forced return over all schedules without a triple. Fix its anchor to F by reflection. Check by dynamic programming and a separate combinatorial calculation using the gaps in the selected insertion times. If all depths are ≤41, front/back coincidences can only disappear on increasing n beyond 83, so the same proof excludes every n≥83. Otherwise report only the depth bound unless a stronger proof follows. Check all tiny interior subsets and legal words through length 10. This tests transfer of the exact exclusion without rerunning the large search.

### Follow-up 13 — one wrong insertion, including all its downstream effects

A single flipped end in an otherwise common no-three schedule can create triples only at starts u−2,u−1,u for the flipped clock u. Test the larger family in which all equal-triple starts lie within distance two of one another (one run of length 3–5 at most). Keep the original absolute shared positions at 83. The obstructions at [0,68) and [33,99) force at least one triple start in each of [0,65] and [33,96], inclusive. Thus the earliest triple starts between 31 and 65. Split at 45. If earliest ≥45, every start is in [45,67]. Otherwise every start is in [31,46]. Use the existing nested orders, respectively the prefix and post-opening traversal, allowing these local triples and unknown exterior words. Check only fully assigned gaps. Extend past the original rejecting depth as necessary, up to 128 and 112 assigned clocks. Reject only if both arms are covered by >30-demand subtrees. Repeat with the independent gap calculation and separate logic for detecting triples. Verify pruned branch counts by a finite-state recurrence and test on short exhaustive words. Cap each traversal at 2,400 seconds, with a combined wall cutoff for this follow-up of 3,600 seconds. Preserve any incomplete arm as UNKNOWN. Stop widening after this test.

## What was run

Run from the root with Python 3.9.6, assertions enabled, and C++17 at -O3. The [scripts](../../scripts/work/W539/) write [compact JSON receipts](../../results/work/W539/). Compiler outputs go to generated/work_W539/. The two traversal directions ran concurrently where possible. The reproduction wrapper runs each pair sequentially except for the final two arms.

```sh
d=scripts/work/W539
python3 -B "$d/screen.py" exhaustive screen controls
python3 -B "$d/private.py"
sh "$d/native.sh"
python3 -B "$d/fold.py"
sh "$d/native.sh" --fold
python3 -B "$d/exceptions.py"
sh "$d/native.sh" --extend
sh "$d/native.sh" --pair
sh "$d/native.sh" --blocks
python3 -B "$d/order.py"
sh "$d/native.sh" --runs
python3 -B "$d/private.py" --fold
sh "$d/native.sh" --clock
python3 -B "$d/order.py" --suffix
sh "$d/native.sh" --runs --suffix
python3 -B "$d/depth.py"
sh "$d/native.sh" --burst
python3 -B "$d/check.py"
```

Elapsed seconds including controls, excluding compilation. The benchmark includes all surrogates. Concurrent timings overlap.

| Run | Seconds |
|---|---:|
| Tiny enumeration, primary screen, benchmark | 6.0, 0.6, 346.8 |
| Independent words, periods through 24, E3 extension, E3/W3 | 2.1, 173.1, 184.0, 24.2 |
| Mirror sizes, mirror periods, private mirror choices, clock test | 47.8, 95.3, 1.7, 98.1 |
| Read exceptions and windows, paired blocks from 0 and 1 | 13.9, 15.6, 11.8 |
| No triples, order planning then both searches | 70.3, 251.9, 240.6 |
| Post-opening order and searches, depth transfer | 46.7, 548.0, 536.5, 0.4 |
| Wrong insertion, starts 45–67 then 31–46, both implementations | 1257.7, 1303.2 and 1168.5, 1220.8 |

Sorting physical cells by triangle and digit within row pairs agrees with the JSON values, scripts/corpus.py triangle function and every CSV field on 1,036 triangles. Drop index 0 from each panel, retaining all nine 66 heads. Natural lengths are 98,102,117,101,136,123,118,119,113. No boundary is a transition. Period receipt rows give length, panel index (0 placeholder when pooled), forced count, forced witness word, full count, full witness word and independent forced witness word.

### Proof of exactness

Before each draw, the deck consists of a front pile (newest first), untouched cards in their original relative order, and a back pile (newest last). Each seen card occupies the pile of its most recent insertion. Removing it preserves every other card's relative order. Reinsertion restores the invariant, starting with empty piles.

If g last appeared at a, the cards between g and the end chosen at a are exactly those with latest visits later than a and sent to that end. Only the last insertion of each distinct intervening card counts. With count k, the forced site is k from the front for F, or absolute position n−1−k for B. A new g is somewhere in [f,n−1−b] for pile sizes f,b. A repeat switching ends can shift this interval without any first visit.

The domains are jointly sufficient. Imagine distinct blank slots for untouched cards. When a new glyph leaves the middle, assign its identity to that chosen blank, which never needs another assignment. The next pile state depends only on the emitted glyph and side. Give leftover blanks the unused labels. Reading the assignments back at their original slots establishes existence for any compatible choices. This argument uses independent initial orders and arbitrary anonymous draws from one bank. No Eye order is constructed.

Keep one singleton witness per forced site and discard all intervals meeting those sites. For the remaining interval of smallest right endpoint h, choose h and discard every interval containing h. The rest start after h, since none ends earlier. Iteration gives mutually disjoint witnesses also disjoint from the forced points. Each requires a separate reader, and the selected readers hit every demand. This proves both inequalities. The verifier sweeps the other way and checks the lower and upper certificates against explicit simulation of the seen piles.

## Results

### Primary screen

The 1,027 draws comprise 469 returns and 558 first visits. Swapping F and B reflects all sites about 41 and preserves both counts. In each row the two schedules have identical minima. Neither budget admits any schedule. The last two columns give the minimum number of draws that must go outside the bank if every update is kept (Follow-up 4).

| Words | Forced positions | All visits | Exceptions at 27 | Exceptions at 30 |
|---|---:|---:|---:|---:|
| FB, BF |64|64|148|125|
| FFB, BBF |63|64|158|136|
| FBF, BFB |62|62|146|125|
| BFF, FBB |64|64|149|126|
| FFBB, BBFF |66|67|158|135|
| FBBF, BFFB |64|64|148|125|
| F, B (controls) |59|60|153|132|

[Screen witnesses](../../results/work/W539/screen.json) give [low, high, panel, clock, previous clock or −1] with zero-based natural indices. The single-end return count on this frame happens to match the historical full-frame number. The first-visit increment matters even there. No language outputs were generated.

### Controls and corrections

The identity deck suffices because permuting its labels carries every walk to the same equality pattern. For n=1…6 and every length 0…5, the 430,772 explicit walk/schedule cases represent 209,737,035 with all deck permutations. All 8,166 size/schedule/pattern groups had exactly the predicted Cartesian product of possible walks. Direct reader-subset minimization agreed on every group.

Using Python Random with the stated seeds, sample sorted readers, shuffle a shared deck, exchange label 66 into a sampled starting site, reset both per panel and redraw immediate doubles. Plant arm names are size-word with case 0 or 1. N1 shuffles the tail of each panel, rejecting every adjacent double including the head join. Negative and surrogate arms prefix the plant arm by neg-, pos-null- or neg-null-. Each surrogate recomputes the whole mixed menu, using reflection to halve work. All 56 supplied packets passed site-by-site and hit-set checks, including eight single-end packets. All 48 mixed packets used the full supplied bank.

| Bank | Mixed positive demand | N1 negative demand | True calls | False calls |
|---|---:|---:|---:|---:|
|27|19–25|57–66|24/24|0/24|
|30|24–26|58–68|24/24|0/24|

All 48 positives had inclusive lower-tail p = 1/200. The 96 benchmarks used 19,104 surrogates. Calls require both the tail and capacity checks. These are control diagnostics only.

The original plan miscounted the mixed declarations as 26. The four words yield 2×(2+3+3+4)=24 before deduplication, or 26 including the two constants. The 12 distinct mixed schedules and controls were unchanged.

A development assertion caught the invalid idea that only the last new visit matters. The main screen always used all intervals. The accelerated control comparison retains every first visit and the private search removes only redundant supersets. Two early control attempts stopped at a separate overstrict assertion that every sampled site was used. With doubles forbidden, site 0 in F and 82 in B cannot be reused after the opening. Three single-end plants used k−1 sites. The requirement is that each draw be supplied by the bank. The final rerun recorded usage with unchanged seeds, menus and thresholds.

### Follow-up 1 results

| Schedules per panel | Packet descriptions | Minimum returns | Minimum complete | Individual complete minima in panel order |
|---|---:|---:|---:|---|
| 12 | 12⁹ |58|59|26,25,33,26,39,34,32,33,32|
| 22 | 22⁹ |58|58|24,25,33,26,38,34,32,32,32|

The 22 include all primitive rooted words through length four. Six panels individually exceed 30 in both menus. The optimizer keeps every inclusion-minimal first-visit interval, fixes one reflection, and prunes when the current union or covering cost cannot improve. A second search allows both reflections, uses sets and the opposite interval sweep, and branches on the fewest remaining legal words. It refuted optimum minus one for each column on both menus. Direct products on the first three panels agreed. The best 22-word solution uses FBF, FFB, FBFF, FBFF, FFBF, FFBF, BFFF, FBFF, FBFF.

### Follow-up 2 results

Lengths 1–24 give 33,554,430 rooted descriptions including periods repeated under longer names. One implementation stacks residue bit masks for last intervening draws and counts front bits. If the gap has q distinct cards and f were last inserted at front, absolute rank is f after front or f+82−q after back. The second scans each gap backwards and updates rank frequencies as one bit flips in Gray order. They use opposite representatives of each reflected pair and agree on every forced minimum. Full minimization evaluates first visits whenever a forced count can improve the incumbent. Both complete and return winners were replayed with separate physical piles. Full brute checks cover lengths 1–4, including two supplied controls.

| Word length | Forced minimum | Full minimum |
|---|---|---|
|1–10|59 each|60 each|
|11–14|59 each|60 at 12, 59 otherwise|
|15–19|58,58,58,57,58|58 each|
|20–24|57 each|57,57,58,57,57|

A first 57-site full example is FBFFFBBBBFFBBFBBBFFB at length 20. With both private schedules and private banks, the first lengths reaching 30 are 1,1,7,1,19,9,6,7,6. At 27 they are 3,2,7,2,>24,23,14,13,11. East 3 forces the private 30 threshold and is the only panel unresolved at 27 beyond length 24.

### Follow-up 3 results

A reader counted from either end represents a mirror pair, so distinct useful readers are indexed by the smaller distance. Folding an integer interval gives an interval because the distance changes by at most one. Its minimum is the smaller endpoint distance and its maximum is the larger one unless the interval crosses the middle, when the maximum is floor((n−1)/2). Explicit tests of both orientations agree on every event.

The largest distinct panel inventory is 68. At n≥137, two opposite-end piles of up to 68 can be separated by a common middle site. Forced depths are below 68 and stable. A first visit [f,n−1−b] then admits a front forced depth d exactly when d≥f and a back depth d exactly when d≥b. Every remaining interval shares the middle. Folded first visits similarly extend from min(f,b) to the middle. Hence testing all 55 sizes from 83 to 137 suffices.

| Word or reflection | Folded at 83 | Least folded over n≥83 |
|---|---:|---:|
|FB|33|33|
|FFB|42|41|
|FBF|39|39|
|BFF|41|40|
|FFBB|35|35|
|FBBF|36|36|
|F|41|41|

Both folded columns coincide for return and complete minima. The fixed-front minima over all n match the primary table. All 8,160 nonempty tiny patterns with schedules pass direct two-ended subset enumeration, as do 28 supplied reflected-reader packets.

For a common folded bank at 83, full demand first reaches 30 at length 22 with FFBBBBFBFFFFBFBFFBBFBB. The forced minimum is already 30 at lengths 19–21, but the complete minimum is 31 for each. All lengths 1–18 require at least 31 even on returns alone. Lengths 22–24 reach 30, none reaches 27. This extension gives the reader an extra side choice at every event.

### Follow-up 4 results

Keeping the most frequent forced sites alone gives unavoidable misses of 140,150,139,141,150,141,146 at 27 and 118,129,118,119,128,119,125 at 30 in primary table order. For successive chosen points i<j, the new intervals hit at j have i<low≤j≤high. Maximize the sum over k points from sentinel −1. Independently minimize intervals wholly missed in each open gap including both tails. Both methods agree and recover zero deficit on 28 supplied packets. All 18,569 four-interval multiset and budget checks through size five agree with exhaustive enumeration. Even 124 exceptional reads cannot suffice at 30. A skipped insertion could affect many subsequent ranks and is outside this count.

With unknown starting decks, E2 [0,101) is a shortest single-panel obstruction to every mixed schedule. Requiring a start ≥24 gives E3 [29,135), length 106. Both minima across phases are 31. Containing spans inherit an obstruction since any allowed schedule restricts to another allowed phase and the unknown incoming order is arbitrary. This permits bisection, retaining shorter panels at their full eligible length. Independent right-to-left packing checks every window at the preceding length (or panel maximum) and rechecks the winning span.

### Follow-up 5 results

For E3 at lengths 25,26,27,28 the forced minima are 28,28,27,26 and the complete minima are 29,29,28,27. At 27 the first visits still prevent a 27-reader fit. At 28 the word FFBFBFBFFBFBBBBBFBFFFBBBFBBB fits in the anonymous model. Thus 28 is the first cap accommodating every panel at 27 with both schedules and banks private.

### Follow-up 6 results

At cap 24 the two implementations returned identical lists of word and forced-mask pairs at every length. Only 113 E3 descriptions after reflection and 14,952 W3 descriptions with both reflections force ≤30 individually (113 and 14,942 distinct masks). **Zero of 1,689,576 pairs** have a union of size ≤30. Direct union counts agreed with indexing W3 candidates by site and tracking which use at most 30−|E3 mask| sites outside E3. Consequently a shared 30-reader bank is impossible for all nine even with unrestricted panel-specific word choices through period 24. Supplied 27- and 30-reader pairs each passed a full feasibility check. Direct enumeration at lengths 1–4 reproduced the filtered control lists.

### Follow-up 7 results

The densest aligned 60-clock windows start at 0 and 1 (165 and 164 returns). For pairing from 0, after reflection 28 of 2²⁹ words still pass the return bound at 60 clocks, then 24, 18 and zero pass at 62, 64 and 66. For pairing from 1, zero pass at 60. Thus [0,66) and [1,61) suffice, including arbitrary unknown history before the latter. The counts cover all 2³³ and 2³⁰ pair orientations respectively before reflection.

A forward traversal cancels complete intervening pairs and counts partial ones. A reverse traversal assigns physical end bits from the right and counts same-side draws after each anchor. Each checks that rejected subtrees plus surviving leaves cover the entire binary tree. Both match direct enumeration of all 1,024 ten-pair orientations at thresholds 3,6,9,12 on four supplied cases and accept their longer 16-pair checks.

### Follow-up 8 results

**No common schedule avoiding three consecutive insertions at one end can use 30 fixed positions.** The proof uses only insertion clocks [0,68) and returns up to and including draw 68. These clocks have 235,338,060,921,988 legal words before reflection. There are 97 surviving reflection classes at 67 clocks and zero at 68. This eliminates nonperiodic choices with the same run limit, including every initial phase of every original word.

Each assigned contiguous span activates exactly the returns whose prior insertion and entire open gap are assigned. Its forced set can only grow. The first traversal uses forward last-use masks and records the outer run lengths. The replay scans gaps backwards, counts same-side bits directly, starts in the opposite reflection and checks triples explicitly. Both visit 5,925,170,962 nodes, cut 2,251,331,013 subtrees and agree on every count by depth and outer run state. For a span of at least two clocks, each side independently allows F(m+2) extensions of length m if its terminal run is one, F(m+1) if two (F(0)=0, F(1)=1). Multiply these counts per rejected subtree. Adding surviving words gives F(n+1) at every depth n after reflection. All 1,220 legal 14-clock words per supplied test agreed with brute force over all attained thresholds. Both longer planted checks pass.

The traversal order begins at 17, using 384 seeded probes per width 36–56 to estimate computational cost only. A dynamic program selected contiguous extensions with low estimated total work. The exact enumeration includes every word, independent of this estimate. For this test a span of n insertion clocks also determines returns at the next draw, unlike the paired-window convention in Follow-up 7.

### Follow-up 9 results

With a free counting end at each draw, private word choice still needs 33 shared readers for both returns and all visits. This holds for 12⁹ and 22⁹ combinations. Both optimizers agreed, and a separate CSV checker sorted cards by signed last-use time to verify 36 saved lower and upper certificates across the fixed, folded and panel-specific searches.

### Follow-up 10 results

At lengths 19–24 there are respectively 2,5,2,7,15,11 forced survivors modulo complement, all using exactly 30 mirror distances. Both enumerations agree on every word and mask. The full counts fall to 0,0,0,2,7,4. None of those 13 admits a common direction even when it may change at every clock. Parity union-find and independent graph propagation agree, including 4,096 tiny systems and 24 positive supplied walks.

A two-event proof suffices in every case. Each of the 30 distances must have exactly one reader, so two returns requiring opposite members of one mirror pair at the same clock are contradictory. For FFBBBBFBFFFFBFBFFBBFBB, clock 58 forces site 79 on E1 and site 3 on W1. Both need distance 3. Even a direction determined by both clock and distance fails. The CSV-only rank replay in check.py prints the corresponding conflicting pair for each of the 13 words.

### Follow-up 11 results

The post-opening obstruction uses only insertion clocks [33,99) and 188 returns from those clocks through draw 99. Thus **any** starting order at 33 and any choices at clocks 0–32 are harmless to the exclusion. No common schedule without a triple in this span fits. Of 89,891,140,425,706 possible 66-clock schedules before reflection, neither traversal leaves a survivor. At the preceding 65-clock span [33,98) exactly one reflection class still clears the return bound.

Planning estimated 8.006 billion live nodes, so the fallback was unnecessary. Both traversals visit 13,147,238,114 nodes each including 5,001,072,461 pruned subtrees, agreeing on all count records. The order starts at 45, extending right and left. These overlapping proofs do not give independent statistical evidence. They force a triple start in each of [0,65] and [33,96] for any feasible common schedule at 30.

### Follow-up 12 results

For a return starting at a and ending at t, mark a and every last intervening draw in [a,t). A run of k consecutive marks needs at least floor(k/3) back choices when the anchor is front. This is attainable with both endpoints front. Place that many isolated backs between front runs of length one or two, which can total k−floor(k/3). Fill gaps between marked runs with bits beginning and ending back (one or two backs, then alternating as needed to avoid triples). Thus the maximum front depth is marks minus those required backs minus the anchor. A last-two-bit dynamic program agrees on all returns and exhaustive enumeration agrees on 1,023 tiny subsets.

Across the 206 prefix returns, the greatest possible depth is 36 (W2, 0→64). Across the 188 later returns it is 33 (W4, 36→98). Hence absolute front and back ranks are disjoint for every deck size ≥83 and all within-side equalities stay unchanged. **Both nonperiodic exclusions transfer to arbitrarily many unseen distinct cards.**

### Follow-up 13 results

The two cases allow all triple starts in the stated inclusive ranges, also allowing no triple locally. Group active words by both boundary runs (one versus at least two), plus the first and last triple starts. At each extension, keep the different-end choice. The same-end choice either makes a pair or contributes a new triple start. In the latter case check the permitted range and require last minus first ≤2. The second traversal checks neighbors directly, with the opposite reflection and a backwards gap scan. A Python recurrence propagates the live counts by state and subtracts the rejected branch counts. Separately, check.py counts all allowed words by compositions into runs of length one or two, plus the option of one run of length three to five whose triple starts are permitted. Every depth agrees. All 4,300 legal 14-clock controls per traversal match brute force over all attained thresholds.

| Permitted triple starts | Insertion clocks sufficient | Word classes modulo reflection | Visited nodes per traversal | Surviving classes |
|---|---|---:|---:|---:|
|45–67|[0,70)|2,685,094,193,835,268|27,093,644,103|0|
|31–46|[33,99)|253,552,797,726,940|25,352,750,501|0|

Both independent runs agree at every depth for each arm. The two local relaxations can overlap. Their word counts must not be added as distinct packet schedules. The ranges cover the possibilities because both earlier obstructions require a triple somewhere in their respective spans. In particular a common schedule with one erroneous insertion relative to any no-three schedule cannot fit on 83 cards. This result counts the downstream effects of changing that insertion. It also implies that every feasible common schedule must contain two disjoint stretches of at least three same-end insertions, possibly within one longer run.

## Limits

The original 62-reader minimum is exact for anonymous choices and independent initial permutations. A shared starting permutation, named letters or grammar can only impose further constraints. No deck order, key, language or plaintext was inferred. The owner recovery gate was neither attempted nor needed.

The irregular proof assumes a common insertion schedule by clock. Its one-error extension covers a shared flipped insertion on 83 cards, not separate errors per panel. More general data-dependent insertion, repeated labels on different cards, within-panel resets, other list edits and changing reader banks remain open. The folded survivors allow an extra per-draw decision. They give no evidence that the Eyes use that device.

## Next

No further test is needed for the four requested words. A distinct follow-up could ask whether a shared bank survives independent, nonperiodic panel schedules with bounded runs. Start with E3/W3 mask compatibility, budget two CPU-hours for a feasibility pilot and treat an incomplete search as unknown.

WORK_SUMMARY id=W539 verdict=NOTHING readable=no gate=none eye_data=yes minutes=79
