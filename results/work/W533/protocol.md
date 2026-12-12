# W533 — Gate separate delays for rank parity and quotient (Codex worker, GPT-6, 2026-12-12T10:19:59Z–pending UTC)

## Test as fixed before running

Synthetic only. Targeted IDEAS and research-map searches for I2147-3, W517, split rank, parity stream, delay with parity, circular delay and predecessor deletion found route motivation in I2147-3 and unrelated parity tests. [W497](WORK_W497.md) used running seeds and [W517](WORK_W517.md) permuted six columns. I found no identical two-delay gate. Adapt W517's running, draws, gate and independent replay and keep its [protocol](../../results/work/W517/protocol.md) conventions.

* K is PG5186 EN26 and PG7000 FI29 via W372, NFC uppercase letters within runos. Train separate quad counts I–XVI, develop XVII–XX and XXI–XXV, fresh once each XXVI–XXXVII and XXXVIII–L per language. W372 rng_for with W533 namespace and fresh evaluator-only 256-bit salt. Draw independent uniform u,v in 0..15 and shared h weighted by eligible length-136 starts. Hold all three through up to 256 proposals, first full support accepted. Draw disjoint uniform within-runo windows starting at h in body order with up to 10,000 attempts per body. Two distinct W372 directed Euler twins per plant on [24,end) fixing both endpoints in each body, preserving prefix, directed pairs and counts. Require ≥199 of 793 mutable cells changed from parent, ≤256 proposals per twin. No replacement after exhaustion.
* E1,W1,E2,W2,E3,W3,E4,W4,E5 lengths 98,102,117,101,136,123,118,119,113. No external raw 0. Require union 0..82, leading 66 in each body, no within-body adjacent repeats. Internal 66 ordinary. W517 alphabet A–ZÅÄÖ, space, then remaining printable ASCII ascending to total 82. First letter h in 0..28 emits 66. For zero-based suffix x of length n, at t=1..n emit index (2 floor(x[(t-1-v) mod n]/2) + x[(t-1-u) mod n] mod 2 + 17t) mod 82 into ascending 0..82 excluding the preceding wire symbol. Reset each body. Invert deletion and clock, take parity at i+u and quotient at i+v circularly to restore x[i].
* Score all 256 × 29 = 7,424 keys, no pruning even if nonletter counts differ. W517 mean of 1,000 within-body conditional add-one tetragram log probabilities by math.fsum, log(1e-9) outside language alphabet. Maximize over EN26 and FI29, EN first for a tie on one text. Abstain on distinct-text best ties, lexicographically first (u,v,h) for duplicate best text. No cutoff. Limit each ticket to 180 CPU seconds. Any cap fails qualification and leaves the search UNKNOWN.
* Before freeze verify every delay pair by tagged component indices and a full legal all-83 walk, check framing faults, ties, corruption, development, and rehearse rejection. Freeze protocol, inputs, counts, code and budget before drawing. Hold answers in evaluator memory, commit by hash, shuffle 12 anonymous wires, send only one wire and counts per isolated child. Seal all outputs and read every selection before answer reveal. Readable requires sustained English or Finnish in two bodies with coherent continuation through at least a sentence or several clauses in a third. Fragments or preserved starts alone fail.
* Require complete tickets and independent replay, ≥3/4 plants with ≥1,007/1,027 correct, exact for unique plaintexts, every difference certified by legal keys re-encrypting both texts exactly on all nine bodies and no readable twin. Every h alone is free on the wire so the plaintext class is never trivial. Pass earns TOOL for one later frozen run only and ends this task. No Eye data. Summary readability concerns an actual Eye reading.

### Follow-up A — Relative delay versus common phase

Before fresh draws use the four development texts under every generating pair. Report full support and condition on it. For each of 256 generating pairs, exhaust all 256 rivals and heads. Tabulate relative delay (u-v), absolute pair, exact text and gate-level accuracy separately, with ties abstaining as above. Independently replay the winners for the original development keys and the closest wrong relative delay per packet. Count how many suffix quads are common to all simultaneous shifts and derive what can distinguish them. This diagnostic cannot alter the gate.

### Follow-up B — Do repeated openings weaken phase recovery?

Before freeze draw 128 paired development packets in each of the four language/band strata (512 pairs). Use W533 development sampling with seed parts W533, paired, index, language, band.start. For each proposal also take an extra disjoint 24-letter donor starting at h from the same band using rng_for with added 'donor' and proposal number. In the paired arm replace the first 24 letters in every body with this one donor. Keep both only if both wires have full support. Report exhaustion without replacements. This stress arm deliberately sacrifices natural continuity at the splice. It probes reliance on nine independent opening contexts. No gate credit.

Evaluate the entire 7,424-key menu in each arm. Factor by relative delay and score circular suffix quads once, subtract the three wrapping quads per body for each cut, then add the shared-head terms. Recompute any contender within 1e-7 total log points by independent literal inversion and fsum before selection. Cross-check the full winner sets with the unmodified solver on index 0 of each stratum in both arms and the first phase failure per stratum/arm if present. Count relative and absolute delay, exact text, gate-level accuracy, abstention and paired changes. Also compare the true pair with its diagonal rivals at fixed true h versus optimized h. Report finite counts only. No ranking changes.

### Follow-up C — Controls with intact letter support

For each original development text draw nine distinct integers from 0..15 using rng_for('W533','mixed',case index). Use delay pair (k,k) per body. Require full support, first accepted of 256. There is no common generating pair. Run the literal selector and independent verification. Read each offer in full under the same reading rule and record exact suffixes and whether the selected pair was even used. Compare to the contrasting arm (k,0) on the same nine k, requiring both arms to have full support. Readability in either arm shows a limit of inferring a common key from readable text. This is a deliberate model violation outside the Euler gate.

### Follow-up C reading record

In mixed.json arm order (diagonal, parity-only per case) I read all eight as Y N Y N Y N Y N. All four diagonal offers have coherent long interiors across the packet despite broken edges. In the last Finnish diagonal case (5,5) was never used and zero suffixes are exact. Each parity-only arm has just one sustained passage (bodies 2,5,3,6 respectively, one-based). The scattered intact words elsewhere do not suffice. All selections independently replayed and re-encrypted. A good reading can identify the relative offset while misidentifying the generating process.

### Follow-up D — Can a distance-qualified Euler twin avoid all nonletters?

Before freeze use only the four original development parents. Adapt W497/trails.py. For EN26 every unclocked rank must be <26 and this suffices for every pair. For FI29 every rank must be <30 and a quotient 14 must receive a zero parity bit from the position shifted by u-v in that body. Enumerate endpoint-fixed directed Euler trails from index 24 in both directions under the necessary <30 test. Verify matching sets, compare tiny exhaustive instances, then filter whole trails jointly by each difference in -15..15 and both alphabets. Require one common difference across the packet. Count all distance-qualified distinct packets per difference by convolution and check the maximum total distance independently by direct witnesses. Cap at one million visited nodes per body/direction and 300 CPU seconds total. Unfinished counts stay UNKNOWN. This checks how hard the matched null is for this model, without equating a letter-only text to a reading.

### Follow-up E — Bidirectional Euler completion

D hit the node cap on all four parents. Keep those results as UNKNOWN. On the same targets, assign edges from both ends of each suffix, choosing the end with fewer legal continuations. Reject disconnected unused edges. Independently validate the set by a second traversal with a different end policy and explicit rank lists. Compare tiny cases and D's exact counting rule, with up to 5 million nodes per body per route and 600 CPU seconds overall. If any distance-qualified all-letter twin exists, take one maximum-distance witness per parent (prefer EN26 if tied, then lowest difference and lexicographically greatest wire), apply the literal selector and independent verification and read it. These witnesses are adversarial diagnostics only.

### Follow-up F — Count rare controls without storing every path

The first two development bodies alone yielded 37 and 6,880 trails under the necessary bound in E. Before the new run, switch to a streaming histogram per body, distance and admissible relative delay, with independent forward and backward passes. Test necessary rank bounds, multiplicities and residual reachability. Compare histograms and maximizing witnesses, validate on small brute-force groups. Allow 500 million nodes or 60 CPU seconds per body per direction, 1,500 CPU seconds overall. A capped body contributes no exact count. For a constructive lower bound use only the unchanged body there, and for an upper bound allow every Euler trail there. Record which bounds are exact. Combine distances at each common difference and alphabet separately. Count all Euler trails by the W372 last-exit formula. Upper-bound the chance of any all-letter proposal among 2 × 256 random attempts per parent by the product of necessary-bound trail fractions times 512, truncated to one. This union bound covers proposal attempts, not the conditional distribution given successful acceptance.

For a separate stress, among the completed bodies' trails, maximize distance with every body changing by at least one cell at a common difference under FI29. If infeasible, instead allow unchanged bodies. Prefer the lowest difference, then lexicographically largest wire. Check any ≥199 witness directly, solve, replay and read. No selector or gate change. C++ helper built locally with temp/cache/binary under generated/work_W533, driven by Python.

### Follow-up G — Locate the phase information

B confounds repeated starting contexts with an interior splice. Before testing this explanation, condition on the true language and relative delay for B's 512 accepted draws. Compare all common shifts and heads by the exact circular cancellation identity. Vary copied opening length including h from 1 to 19, plus 24. Separately copy 0..18 trailing letters, or both ends, from the same donor (its last letters for suffixes). For overlapping donor snippets the pasted source may repeat. This is a deterministic intervention on text, with no wire admission or gate credit. For each of the 56 distinct designs (1 baseline, 18 per arm, plus opening 24), report strict true phase wins, losses by sign and ties after maximizing h. Compare to B at baseline and opening 24, and check opening lengths 19 and 24 give identical phase contrasts. Predict a stronger harm from copying starts for positive shifts (cut into the shared start) than negative shifts. Reverse the prediction for copied ends. Compare counts at 18 copied suffix cells per side. Validate by independent full-text scores on the first two draws per stratum at all lengths, treating absolute gaps below 1e-8 total log points as ties. The test isolates boundary dependence and cannot tune selection.

### Follow-up H — Can all nine bodies change substantially and retain a reading?

Before testing, try to construct a stronger Euler witness on each original development parent. For every body enumerate all single exchanges of two edge paths with the same ordered endpoints within [24,end), including adjacent loops. For vertices i<j≤k<l with c_i=c_k and c_j=c_l, replace the path blocks A B C by C B A. Include only candidates changing at least a quarter of that body's mutable cells. Each body must change, and the total automatically exceeds or meets 199. Select independently per body by maximum planted-language score at the planted key with W517 terms, lexicographically first wire on ties. Require exact pair inventories and independent inversion and re-emission. Run the literal selector and independent verification, then read all offers. This adversarial test favors coherent passages by construction and is outside the gate. Failure to find a witness in this one-exchange set gives no general impossibility. Cross-check maximum scores by direct count-table evaluation and independent path generation.

### Follow-up H reading record

I read the four selected development exchanges as Y Y Y Y despite corrupted stretches. Examples of sustained meaning include Kapo's seedling instructions, tying the horse in the stable, the Finnish account of binding bears and the description of the son-in-law's height. These readings extend past preserved starts. All four selected the original key and changed 258, 275, 248 and 260 wire cells respectively. These are deliberate high-score choices with the planted key supplied to the designer. They are not random twins and do not enter the gate.

### Follow-up I — Random local edits without the planted key

H used the true key to select exchange paths. To remove that advantage, sample two independent controls per development parent with rng_for('W533','local',case index,twin index). Draw uniformly from the sorted distinct eligible body wires of H, re-propose the second full packet if identical to the first, up to 256 times. No scoring or planted information in construction. This is a different distribution from uniform Euler trails, with the same histogram and pair invariants and stricter per-body distance. Run the literal selector and independent verification. Read all offers under the gate rule. Compare number readable and selected pair matches to H. Report the exact proportion of distance-eligible local exchanges that avoid nonletters at the true key in each body, counted over all candidates. Do not extrapolate to uniform Euler draws.

### Follow-up I reading record

I read local.json in parent and then twin order as N Y N N Y N Y N. The second has the fir tree, beer preparer and seedling passages. The fifth has coherent Finnish about beer fermenting and the pike, with a continuation about the moon and Väinämöinen. The seventh has sustained passages about departure and the son-in-law on horseback plus the cap. The fifth and eighth are borderline, with substantial Finnish fragments in the eighth but less clause-level continuation. This is a subjective development reading with the original content familiar. Five of eight selected the true delay pair. In every packet at least one body has zero eligible exchanges retaining its source alphabet under the planted key. Exact ratios are in local.json.

### Follow-up J — Bound long literal source preservation under uniform Euler draws

I shows that nonletters need not prevent coherent fragments. Before computing a quantitative proxy, fix lengths 32 and 48. Ask whether any one of the 256 delay pairs (any h) can retain an aligned, exact, contiguous planted span of that length in at least three bodies, somewhere in [25,body length−15) in each. This excludes the fixed prefix and circular wrap. It is neither necessary nor sufficient for human reading.

For a span starting at i and hypothetical u,v, the unclocked ranks at times i+max(u,v) through i+length−1+min(u,v) are fixed by the required characters. From the first such rank there are at most two emitted vertex paths under predecessor deletion. Relax to occurrences anywhere in the randomized suffix. Reject paths exceeding any edge multiplicity. For each distinct path bound the probability by the exact expected number of marked occurrences. Contract the path into a distinguished edge, use W372's last-exit count adjusting for parallel copies, divide by the total number of Euler words. Verify the contraction formula on tiny brute-force multigraphs and check path generation using explicit deletion lists. Sum bounds over paths in each body, cap at 1, combine independent bodies for at least three successes at fixed pair, then union bound over 256 pairs and 512 proposals per parent. Report both the single-proposal and whole-budget bounds. Compare to the actual selections of H, I and the eight development Euler controls by literal scans. No inference about unaligned or partly damaged readings, and no selector changes.

### Follow-up K — Allow displaced passages

Before running, repeat J with each target span anywhere in [25,body length−15) but its source anywhere contiguous within the same body's original suffix. Keep lengths 32 and 48 and the same three-body rule and proposal budget. Exploit that for fixed difference and source span the required consecutive unclocked ranks do not depend on the target cut. Share paths among all compatible pairs, deduplicate per pair and body. Independently validate the path sets on the shortest body per development packet by literal cut loops. Compute maximum shared substring lengths for the same selected controls by dynamic programming and check by substring membership. Count pairs and differences with nonzero relaxed bounds. Predict more absolute pairs survive than in J, potentially without allowing a wrong difference. This still does not cover approximate, inter-body or boundary-crossing readings.

### Follow-up L — How short can distinguishing passages be?

J and K left only the true difference at lengths 32 and 48 under a relaxation. Find the longest exact passage length a wrong difference can preserve in three bodies on these same four development parents, under K's same-body displacement and window. First bound it above even allowing reuse of directed edges and ignoring distance. Require a walk from the correct suffix start to the correct end at the right clocks in the suffix digraph. Constrain parity on [i+u,i+u+L) and quotient on [i+v,i+v+L) from the source passage. Test all 256 pairs and all starts. Compute the maximum over wrong differences of the third-largest per-body maximum. Independently check the boundary with an alternative search. For a lower bound take the longest common substrings at wrong differences on unchanged bodies. Keeping three such bodies fixed is allowed provided the others can supply ≥199 changes. Verify any claimed threshold witness by constructing the whole legal matched control, inverting and re-emitting with explicit lists. Report gaps as UNKNOWN. No statistical claim, no gate credit.

### Follow-up M — Close the gap by exact Euler completion

L left gaps of 10–11 characters. Starting at each relaxed upper bound and descending to one above the attained lower bound, generate all quotient-compatible starts with spancheck.py, add all compatible parity offsets, and test only pairs supported in at least three bodies. Require actual multiplicities on the constrained walk. Remove that segment. Enumerate the shorter outside path at its exact length and check the remaining trail by Euler traversal. Use either end when equally short. For feasibility require three completed bodies under one pair and ≥199 total changes using the first existing twin on the other six. A failed distance construction is UNKNOWN. Verify resulting inventory, recovered segments and both directions independently. Test completion against tiny enumerated trails. Allow two million nodes per candidate and 900 CPU seconds total. Keep unresolved upper bounds on caps. A successful construction is an existence witness at the specified key, not a claim that the language selector would offer it.

### Follow-up N — Independent sharpness check

M reports exact maxima 17,17,18,17. Verify each attained lower bound by decoding the entire witness, longest common substring comparison and manual inventory checks. Independently search one character above each claimed maximum, generating walks in quotient-first order from a trie of source quotient substrings, extending parity at either end and requiring physical edge multiplicities throughout. Test each completed segment for a split into the two remaining walks by a separate residual connectivity search. Reject the upper certificate if three bodies are feasible at the same wrong-difference key, even without the distance rule. Cap at 600 CPU seconds and preserve unresolved cases.

### Follow-up O — Shared wire openings, full selector stress

B shared 24 plaintext letters. With circular delays this need not share 24 wire glyphs. Before testing, use the same 512 paired development draws. Measure how often B's copied starts do share the first 24 wire glyphs. On each natural parent, copy only the parity and quotient components needed for all bodies to match body 0 through wire index 23. For each of the 23 post-head times, map each component to its actual cyclic source position in both donor and receiver. Keep untouched components unless this creates FI rank 29, then take the donor's full rank at the corresponding signed source position. Check by a second construction splicing the first 24 wire symbols then recomputing deletion for the unchanged unclocked ranks. For the FI exception update any affected later ranks as well. Require exact prefix agreement, alphabet, round trip and full support. Count failures without replacement.

Use the actual solver and full independent score replay on every admitted packet. Report relative delay, absolute pair, exact text, gate-level accuracy, abstention and changes versus B, split by language and by min(u,v)=0 versus positive. Predict lower absolute recovery than B's copied-plaintext arm because both ends can now be shared. This is an intentionally extreme distribution shift, not a reconstruction of actual opening groups. No inference about the Eyes. Never use these perturbed cases for gate credit.

### Follow-up P — Positive finite checks for the streaming counter

The stream.py five-vertex alphabet produced only ten negative groups, despite the larger checks in D and E. Before freeze construct short legal examples from actual development wire segments and from deterministically generated walks. Include repeated edges, solutions accepting only some differences and multiple orderings. At most ten mutable edges, enumerate all Euler strings, check exact distance histograms and maximizing witnesses for all 33 slots against both C++ directions, plus total against W372. No change to F's counts, caps or gate.

## What was run

All code is in scripts/work/W533. Receipts and pre-draw protocol are in results/work/W533. From the repository root use Python 3 on PATH with -B. Each writer creates new files exclusively. Regenerate in an empty output tree. No downloads or installations. The development runs and diagnostic bounds do not enter the gate.

* Run development.py and gate.py rehearse. Tagged inverses across 256 × 9 suffixes, the full 1,027-cell cyclic walk under all pairs, 83 × 82 local transitions, malformed start, double and range faults, tied and duplicate offers and one legal substitution all passed. A copied W517 metadata constant for duplicate keys was corrected from 720 to 256 after the assertion had already verified 256. Rehearsal rejected digest, missing-output, key and cap faults and a forced readable twin. The four development plants were exact and the eight twins had minimum out-of-chart counts of 254–445 above rank 28.
* Run census.py, paired.py EN and paired.py FI, mixed.py, trails.py, complete.py. For the two compiled helpers, set TMPDIR to the absolute generated/work_W533 directory and CLANG_MODULE_CACHE_PATH to its cache subdirectory. Build each of stream.cpp and spans.cpp with clang++ -std=c++17 -O3 and -o generated/work_W533/stream or generated/work_W533/spans. The compiler launcher reported a blocked external xcrun cache write and produced both binaries inside the allowed directory. Run stream.py, edges.py, exchange.py, local.py, retained.py, displaced.py, spans.py, spancheck.py, bridge.py, sharp.py, openings.py EN and openings.py FI, positive.py. At most two compute processes together. The capped histogram subsets can vary with CPU speed. Scripts record seeds, settings and regeneration. Only local compiler products in generated/work_W533.
* For the blind gate use gate.py freeze, then gate.py fresh once. At the prompt use gate.py inspect separately, read every body of every selection and enter twelve Y/N judgments in the original process. After reveal, gate.py verify reconstructs the committed packet and repeats the independent scoring and grade without another solver run. Gate freeze pins include two public K books, W372 counts digest, transitive source dependencies, protocol, selector and evaluator. An isolated Python child gets a single wire and counts over stdin, with no salt, IDs or plaintext on disk before sealing.

## Results

### Development and follow-ups

A. In census.json all 1,024 encodings of the four fixed texts had full support and exact winners. The closest wrong-difference offsets (candidate minus true) were (14,−9), (−3,7), (−15,10), (−10,−5). The mean log-score gaps were 1.2800, 1.1793, 1.0910 and 0.9817. Simultaneous one-step shifts can cost just 0.0106–0.0150. The repeated orders are dependent tests of four texts.

For a fixed difference d=u−v the 16−|d| pairs rotate a single decoded suffix per body. Of 1,018 circular quads, the cut removes three per body and h adds one per body. For m consecutive possible cuts their excluded start sets cover m+2 indices per body. Thus 1,018−9(m+2) suffix quads are common across that diagonal, at least 856. Only the excluded terms and nine head terms distinguish cuts within one language. Over the union of all 31 relative shifts of a planted diagonal across possible generating pairs, 721 starts survive. The full score always has 991 suffix terms and nine opening terms.

B. Across paired_{EN,FI}_{17,21}.json, 509 draws accepted the first proposal and three the second. No exhaustion. Each row has 128 packets per arm. Correct pair coincided with ≥1,007 correct in every row.

| Band | Natural pair | Natural exact | Copied pair | Copied exact |
| --- | ---: | ---: | ---: | ---: |
| EN XVII–XX | 124 | 103 | 98 | 34 |
| EN XXI–XXV | 125 | 104 | 93 | 34 |
| FI XVII–XX | 127 | 109 | 103 | 34 |
| FI XXI–XXV | 126 | 90 | 94 | 25 |
| Total | 502 | 406 | 388 | 127 |

All 512 natural and 511 copied selections had the correct difference, with one copied abstention. Both arms recovered the pair on 382 draws, only natural on 120, only copied on six and neither on four. At fixed true h and difference the phase wins were 506 and 401. With optimized h they were 502 and 388. Literal checks of the first and first losing cases matched the factored winner sets. A single abstention with tied heads can cost credit even when the phase is correct.

G. Among 512 draws at fixed language and difference, independent full-text comparisons at 56 designs on eight packets agreed within 4.55e−13 total log points. No phase ties. Copying 18 start cells beyond h gave identical phase contrasts to copying 23. Thus an interior splice beyond this range cannot affect the within-language comparison. One copied case differed in phase-win status from B's joint selector including ties.

| Copied suffix cells at start / end | Correct phase | Positive error | Negative error |
| --- | ---: | ---: | ---: |
| 0 / 0 | 502 | 3 | 7 |
| 1 / 0 | 405 | 105 | 2 |
| 18 / 0 | 389 | 116 | 7 |
| 0 / 18 | 365 | 5 | 142 |
| 18 / 18 | 261 | 122 | 129 |

D–F. trails.json and complete.json each retain four UNKNOWN packet counts after node caps. Both passed 672 tiny groups. stream_0.json through stream_3.json have 27/36 full body counts checked in both directions. Zero-based capped bodies by parent are [2,4,6], [4], [4,5,6], [4,6]. Keep them unchanged for lower bounds, unrestricted for upper bounds. At the selected differences −13, −15, −6 and −14, the FI29 lower-bound ensembles have at least 6.52e20, 6.36e30, 7.75e16 and 2.20e15 distance-qualified controls respectively. The constructed wires change 479, 666, 466 and 514 cells. I read all four selections as N. The fourth retains two intact bodies and only fragments elsewhere. Probability bounds for even one all-letter candidate in 512 uniform proposals are ≤7.18e−32, 3.60e−46, 3.33e−35 and 1.13e−44. Those apply to a strict alphabet event across all pairs, not human reading. See also the separate C, H and I reading records. H considered 13,951 eligible distinct body alternatives out of 15,099 exchanges after deduplication.

J–K. 43,770 tiny occurrence checks passed. A marked path collapses to a distinguished edge. Conversely, specifying the distinguished occurrence among any parallel copies lets us expand uniquely. This counts occurrences, an upper bound on the number of trails containing the path. Deleting the predecessor allows either rank r or r+1 as first vertex, then all later vertices are determined. The at-least-three-body computation uses independent suffix draws before acceptance. Table entries bound the probability over 512 attempts including the pair menu, rounded up. Single-proposal numerators and denominators are in retained.json and displaced.json.

| Parent | Aligned 32 | Aligned 48 | Displaced 32 | Displaced 48 |
| --- | ---: | ---: | ---: | ---: |
| EN 1 | 2.29e−7 | 1.81e−14 | 3.76e−6 | 1.94e−13 |
| EN 2 | 1.63e−7 | 1.81e−14 | 1.98e−6 | 1.49e−13 |
| FI 1 | 7.70e−4 | 3.61e−11 | 7.49e−3 | 3.31e−10 |
| FI 2 | 2.73e−6 | 5.82e−11 | 5.99e−5 | 7.08e−10 |

Only the actual pair had nonzero aligned bounds. Allowing displacement left 15,14,9,16 pairs respectively, all on the original diagonal. For both tests the third-longest matching spans in H were 48,45,41,39. One of eight I controls reached 32 and none reached 48. No selected development Euler control reached 32. The qualitative reading rule and exact-span test measure different things.

L–N. Among all wrong differences the unchanged-body witnesses reached 10,9,10,8 characters. Directed walks allowing repeated use of edges bounded the lengths above by 20,18,21,19, independently confirmed at each boundary. Exact Euler completion passed 14,904 tiny checks and gave the following sharp limits at three bodies with the prescribed target window. An independent quotient trie and residual connectivity calculation allowed only 2,2,1,2 bodies at one letter longer. The other six bodies can come from the first twin. No language selection is assumed.

| Parent | Maximum wrong-difference span | Witness pair | Changed wire cells |
| --- | ---: | --- | ---: |
| EN 1 | 17 | (0,15) | 636 |
| EN 2 | 17 | (0,14) | 665 |
| FI 1 | 18 | (15,0) | 652 |
| FI 2 | 17 | (0,14) | 680 |

Diagnostic runtimes in seconds, CPU except spans.py elapsed, are development 37.3, A 58.4, B 246.2, C 48.3, D 21.3, E 372.4, F 1,292.6 including children, G 59.7, H 38.2, I 55.0, J 58.0, K 113.8, L 11.0 plus 30.8 for spancheck, M 49.6 and N 3.6. F's 60 s cap is polled every 65,536 nodes and small overshoots count as caps. These diagnostics have separate budgets from the blind tickets.

P. The new small-path harness initially called a full-wire validator on artificial fragments starting at 9. Switching its oracle to explicit deletion lists exposed a negative C++ remainder in the F diagnostic for suffixes shorter than 15. Corrected stream.cpp from (i+d+n)%n to (i+d+15*n)%n. On all 31,558 full-size (body,index,d) combinations the old numerator is nonnegative and both residues are identical. F's original ten tiny groups were negative, with no qualifying path. The corrected helper agrees with exhaustive enumeration on 102 positive groups, 562 Euler words, 12 groups with multiple qualifying orders, 47 with differing admissibility by relative delay and 55 with repeated edges (positive.json, 4.4 CPU seconds). No change to full-size F results or Python gate code.

O. openings.py used 2,371.3 CPU seconds including independent score verification. Run summary.py to aggregate opening_*.json. Only one copied-plaintext arm in B actually shared the first 24 wire glyphs. All 512 forced-wire packets had full support. Nineteen FI repairs in 18 packets. Pair recovery fell from 388 to 239 (199 losses, 50 gains). All 506 offers had the right difference, but only 77 were exact. Six abstentions. This control is unusually severe and does not change the natural-source qualification rule.

| Stratum | Draws | Difference | Pair and ≥1,007 | Exact | Abstain | B copied pair |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EN | 256 | 251 | 124 | 39 | 5 | 191 |
| FI | 256 | 255 | 115 | 38 | 1 | 197 |
| At least one zero delay | 65 | 64 | 46 | 13 | 1 | 45 |
| Both positive | 447 | 442 | 193 | 64 | 5 | 343 |
