# W623 — Gate a reversible split of a rank into a bit and a residue (Codex worker, GPT-6, 2026-12-13T09:58:23Z–2026-12-13T10:54:38Z UTC)

## Result

W623 passed the frozen synthetic gate on all four packets. It recovered every suffix and all four coefficient pairs.
Three texts were exact. The fourth changed T to N at all nine initials, giving 1,018/1,027 correct. Both texts re-encrypt exactly.
None of the eight random Euler twins sustained readable language. A deliberately selected development twin did retain readable Finnish.
The cipher discards the first letter. The score has to guess it, and letter-only alternatives can be numerous.
This is a tool for a separately assigned frozen run. No Eye data were read or fitted.

## Test as fixed before running

Synthetic only. Batch 30 G and K. Targeted searches of notes/IDEAS.md and data/research-map.json for Feistel, 2×41, unequal width and parity found related 1103-RANK_FEISTEL (7×8), IM7-R02 (cycle walking), 1145-FEISTEL83 (blocks), LC4 and rectangular pair grids. W582 used literal pair rounds. I found no identical split. Reuse W594 primary protocol and code with W623 namespace, transform and coefficient menu replaced. The current direct assignment authorizes synthetic work. No Eye inputs or historical answers.

- W372 source and RNG conventions, namespace W623. NFC uppercase alphabetic K within runos of Gutenberg 5186 EN and 7000 FI. Train I–XVI separately. Development salt development, XVII–XX and XXI–XXV per language. Fresh XXVI–XXXVII and XXXVIII–L per language once, new secret 256-bit salt after freeze. Draw independent uniform a,b in 1..8 per packet. Common h from eligible length-136 starts weighted by frequency. Hold these through 256 proposals, sample disjoint windows starting at h by uniform rejection in natural body order, 10,000 attempts per body. First full-support packet. Two distinct uniform directed Euler twins per parent on [24,end) fixing both endpoints in each panel and preserving prefix, directed pairs and counts. Require ≥199 of 793 mutable cells changed per packet, ≤256 proposals per twin. Exhaustion fails without replacement.
- Lengths 98,102,117,101,136,123,118,119,113. No raw frame. Require union 0..82, no within-panel doubles. Alphabet A–ZÅÄÖ, space, then remaining printable ASCII ascending to total 82. Initial h in 0..28 emits 66. For each suffix reset t=1. Write x=2q+r, u=(q+a(r+1)+t) mod 41, v=r XOR parity((bu+t) mod 41), z=2((u+bv+a) mod 41)+v. Emit (z+17t) mod 82 as index in ascending 0..82 excluding previous wire symbol. Internal 66 ordinary. Remove deletion and clock, recover v from z, subtract bv+a, undo XOR then subtract a(r+1)+t. Thus every suffix step is bijective given its predecessor. All 29 h give the same wire for fixed suffix, so plaintext is never unique under cipher legality.
- Exhaust 1,856 (a,b,h) even with nonletters. Mean of 1,000 within-body conditional add-one tetragram log probabilities by math.fsum with log(1e-9) outside alphabet. Maximize over EN26 and FI29, EN first for a language tie. Abstain on distinct-text best ties, lexicographically first key for duplicate best text, no threshold. Limit 180 CPU seconds per ticket. Any cap fails qualification and leaves the search UNKNOWN.
- Before freeze enumerate 64×41×82, check inverses by direct reversal and independent forward lookup, classify equal full tables and restrictions EN26/FI29 and individual development source suffixes. Check repeated inputs, full-support walk from 66, framing faults, ties, development recovery and rejection controls. Separately count aliases on each actual fresh synthetic suffix and alternatives under letter-only restrictions after reveal. Independent replay with deletion lists and separate counts, additional rational likelihood check.
- Pin protocol, input rules, counts, code and budget before drawing. Hold answers in evaluator memory, commit by hash, shuffle 12 anonymous wires, send only one wire and training counts per isolated child. Seal all outputs and read every selection before answer reveal. Readable requires sustained English or Finnish in two bodies with coherent continuation through at least a sentence or several clauses in a third. Fragments or preserved starts alone fail.
- Require complete tickets and independent replay, ≥3/4 plants with ≥1,007/1,027 correct, exact for unique plaintexts, every difference certified by both legal keys re-encrypting both respective texts exactly on all nine bodies and no readable twin. Pass earns TOOL for one later frozen run only and ends this task. Summary readability concerns an actual Eye reading.

<details>
<summary>Follow-up rules recorded before each diagnostic</summary>

### Follow-up A — Alphabetic ambiguity across natural sources

Before fresh work, exhaust every overlapping K start in each development band with room for at least 98 letters. Count for each of the 4,032 ordered coefficient rivals the longest prefix with the identical suffix text, with any EN letters and with any FI letters, capped at 135 ticks or runo end. For all nine lengths count complete survivals. For a surviving pair require a common first letter, disjoint intervals and full support for a real packet. Check feasibility by backtracking in ascending candidate count, at most 1,000,000 nodes per pair, band and head. A miss at cap is UNKNOWN. Cross-check prefix counts independently via reverse tables and shifted occurrence sets. This tests the source restriction, separate from the score. No change to G.

### Follow-up B — How many keys can one letter-only wire support?

Drop the K-window condition but keep all nine lengths, framing, resets, full support and h=0. For EN26 and FI29 separately, classify all 2,016 unordered pairs by whether some wire admits both as letter-only decodings, and separately by whether both can give exactly the same letter sequence. A necessary local test intersects the two permitted unclocked output sets at every tick mod 41, retaining only equal preimages for the second test. For each survivor try to construct a full-support packet by prioritizing uncovered labels, then maximizing different letters, using W372 rng_for('W623','letters',size,mode,i,j,attempt) and at most 64 trials. Check independently by decoding and re-encrypting both texts. For two-decoding hits record whether >20 letters can differ. Misses after local feasibility remain UNKNOWN. Then find the maximum simultaneous key count per alphabet and mode by exhaustive subset extension with the same local tests, capped at 10 million subsets per question. If a legal packet attaining this bound is found, the maximum is exact. Count distinct text readings separately. This diagnostic cannot change the gate.

### Follow-up B2 — Close the support gap

Some same-text pairs passed the local tests but did not yield full support in B. For each alphabet and equality mode compute the exact reachable wire symbols per tick by propagating all previous labels from {66}. The union must contain all 83 ranks. Independently enumerate feasible subsets using unclocked bit masks, including every pair and any subset larger than B’s constructed lower bound. Stop extending when a tick has no allowed output or the reachable union is incomplete, since adding constraints cannot restore reachability. Verify positive packets by replay. For undecided pairs or top subsets, try targeted paths to missing ranks (at most 1,000 repairs per candidate) and report unresolved cases as UNKNOWN. Cap at 10 million subsets per question, using a count of visited subsets separate from B. A matching constructive lower and proved upper bound gives the exact maximum simultaneous coefficient count.

### Follow-up B3 — Branch on output ranks

B reached the subset cap on EN26 for distinct readings. For each tick generate the 82 sets of keys decoding each output inside the alphabet. A feasible set is contained in at least one such set per tick. Intersect these constraints, discarding strict subsets when testing local feasibility only. Separately require coverage of each wire rank using unions of the clocked choices immediately below or at that rank, with predecessor ordering as an additional filter if needed. Branch on the tightest requirement, stop when the largest remaining set is witnessed or exhaust all larger sets. Independently validate the best lower bound by decoding and re-encrypting all keys and upper bounds by fixed-order intersection. Cap at 10 million states per traversal and 1,000 witness attempts per candidate. Report any gaps. No K or scoring assumption.

### Follow-up C — Does the language score separate natural packets?

Alphabetic decryption is only a necessary condition for a natural reading. For every development start and ordered pair bound the rival score using a free perfect head, the best possible per-term log probability in the appropriate training table, and the fixed penalty for every nonletter tetragram. Refine possible wins by actual scores in both languages on the decoded suffixes. Compare against the planted language and planted head. Aggregate by panel length, source band, common h and key pair, first granting independent windows with replacement. A strictly negative upper margin (<−0.01 total log units) certifies the pair cannot win. For remaining bounds use actual shared rival heads and disjoint intervals or construct legal counterexamples. Cap at 1,000,000 search states per unresolved problem. Independently recount signs with a second implementation. Distinguish coefficient selection from shared initial selection and abstention. No changes to the selector.

### Follow-up A2 — Interval feasibility

If A is slow or capped, cross-check with an exact disjointness relaxation. For each rival, band, head and alphabet, concatenate runos only for interval scheduling, keeping within-runo starts. For each subset of panel lengths store the earliest occupied end, trying each possible last panel at its first eligible start after the previous end. Failure to schedule all nine disproves feasibility. For feasible schedules test wire support directly, then search alternate intervals under A's node cap, pruning when remaining possible ranks cannot fill the missing ranks. Independently re-encrypt positive examples. A cap cannot disprove feasibility.

### Follow-up C2 — Independent margin check

For an independent sign check compute complete log costs in double precision using inverse strip charts and W372 training tables. Stop exploring a start once both rival costs exceed even the longest available planted cost by 150 total log units, retaining any shorter length already evaluated. Report the exact closest margin per length within this cutoff, allowing the rival a perfect first term. Recompute the maximizing examples by direct replay with both physical encoders. Demand >0.01 clearance for any claim. If all margins clear, then for every valid development packet coefficient ambiguity cannot defeat the scorer, regardless of the free h. An abstention on h still counts as a failure.

### Follow-up D — Can the source itself disambiguate h?

Test all ordered development band pairs including the same band. With coefficients fixed, two source windows producing the same wire must agree at all suffix cells. For each of the nine lengths group equal suffixes by observed left letters and source band. Require at least one pair of different left letters usable at every length with common heads. For survivors check the nine disjoint intervals separately on each side and full wire support under some pair, with at most a million assignments per band/head pair. Check longest differing-left-letter equal-suffix examples by direct comparison and an independent sorted suffix scan. This finite K question differs from cipher legality. Also test fresh parents after reveal by listing possible h for each decoded suffix in each allowed fresh band and intersecting across panels. No source lookup by the selector.

### Follow-up E — Separation with a 20-letter tolerance

For any two packets from the development bands with different coefficients, test the distance between unclocked labels on their first 24 suffix ticks. At total distance ≤20, some panel differs in ≤2 ticks, so at least one of three disjoint 8-tick blocks agrees. Group all eligible length-98 starts ×64 keys by exact block values and check cross-key collisions on the other 16 ticks. Independently repeat with offsets interleaved mod 3. Count pairs of starts once, allowing all cross-band and same-start pairs and ignoring heads. If no close pairs, this would exclude ≥98% recovery under a wrong pair of any development K packet from any Euler twin. If there are hits, test whether enough disjoint windows with common h exist for both packets by summing optimistic per-panel minima within each band/head/pair, using cost three on all unlisted windows. Retain up to 2 million close pairs for refinement, cap each pass at 500 million cross-key candidate comparisons. For a second check apply the same pigeonhole test to 97 ticks in five blocks, allowing four errors, testing a possible 40-error overlap for two coefficient pairs. No assertions beyond the lengths checked. These are unclocked Hamming distances, not wire Hamming distances.

### Follow-up F — Can matched controls preserve a near-copy?

For all development windows and coefficients, count the longest constant run of clocked pre-deletion ranks. After a changed rank, any consecutive wire differences caused solely by deletion must use a constant rank. Indeed, the first same-rank mismatch emits d and d+1, and only the same d can separate that pair next time. Thus each source edit affects at most one plus that longest run of wire cells. Compare 20 times this bound to the required 199 changes, under the parent key. Independently search for constant runs by shifted equality masks. For a different key check how many errors the fixed prefix alone forces relative to the parent by direct inverse replay and E's bound. As a stronger diagnostic, on the four development texts under all supported keys find the exact maximum wire distance attainable with ≤20 suffix changes under the parent pair, relaxing Euler edge counts, fixing [0,25) and the last wire cell. Maximize over paths on 83 wire states and total cost. Backtrack and replay one maximum per source, check every value independently by an alternative dynamic program. A result below 199 rules out 98% copies of that parent. It cannot certify unreadability.

### Follow-up G — Exhaust letter-only matched twins

For each development parent under every supported coefficient pair, count all qualifying endpoint-fixed directed Euler alternatives that can be read entirely within FI29 and separately the parent language alphabet with some pair. Test every pair on the fixed prefix, retaining alternatives even if they change the first 24 suffix letters. For each panel branch only over distinct successor labels that have remaining edge multiplicity and legal preimages. Verify independently by proposing plaintext letters and testing edge multiplicity. Multiply the per-panel distance generating functions, report counts per key (do not assume unions are disjoint), maximum achievable distance and number with ≥199 changes. Require exact agreement on both traversals, at most 5 million nodes per panel per traversal. Keep caps UNKNOWN. On a hit, read the maximum-distance example per development source, breaking ties by smallest generating and decoding pair, then ascending-label depth-first order, with the frozen-form selector. This is separate from the random null requirement.

### Follow-up G2 — Can a twin imitate other K windows?

E rules out another coefficient pair at 20 errors, and F bounds distance from the parent under its own pair. For each of the 256 development source/encoding combinations, allow the target to be any development K windows, even mixing bands and repeating windows. Relax heads and interval disjointness. For each panel find the minimum Hamming cost on ticks 1..24 to an alternative suffix, ignoring exact duplicate suffixes. For each alternative charge at least this much, allow its entire mutable panel to change and bound unchanged-source panels by F. If inconclusive, also require the candidate's decoded letters to be consistent with some directed walk on the observed edges from tick 24 to the fixed end, allowing edges to be reused. Bound the maximum attainable wire distance at every cost ≤20 and combine across panels. Independently validate a negative via reverse reachability or an even looser bound. A strict upper bound <199 certifies that no legal matched twin can be within 20 errors of any development K packet. A bound ≥199 is inconclusive, not a witness.

### Follow-up G3 — Resolve capped Euler cases

The first G search capped on some settings. On those settings only enumerate trails backward from the terminal symbol, pruning if the remaining graph cannot reach the current vertex from the fixed start, or remaining edges have no compatible tick. Independently search forward with residual feasibility pruning. Up to 20 million nodes per panel and direction. Include the four previous extremal settings as checks. Compare complete distance histograms and replay any new highest-distance selections using the G rule. Keep disagreements or paired caps UNKNOWN. Report readable examples separately from the random trial. No change to G's inherited gate.

### Follow-up G4 — Tighten the bound for FI17

G2 gives 202 instead of <199 on FI17. For every path with e mismatched parent ranks, the first two changes in each affected segment cost at least one error, and each additional changed cell requires adjacent equal parent ranks. Use 2e plus the count of such adjacencies, combined with the previous bounds and actual error budgets. Bound alternatives separately for costs 0..10 using their minimum walk cost and tail discrepancy. Allow one arbitrary panel costing ≥11 and reallocate the budget exactly. Check independently by direct path DP with constrained costs, requiring the second bound to be no higher. A result <199 closes the G2 question only.

### Follow-up G5 — How representative is the selected all-letter twin?

For each of the four original development parents compute exact directed trail counts on each mutable panel by outgoing Laplacian cofactors and factorials with parallel edge correction. Check independently by modular elimination and tiny exhaustive walks. Lower-bound the accepted sample space by fixing some panels to draws that already give ≥199 changed cells, allowing every possible trail on all others. Use both existing development twins plus 32 additional seeded Euler draws via W372 rng_for('W623','space',case,replicate). Maximize the proved lower bound over subsets. Divide the summed FI29 qualifying counts by this lower bound less one (second twin distinct), capped at one. Where G3 remains capped, bound each uncounted panel by unrestricted trail count and other panels by any completed exact counts. Also bound the chance that three entire panels survive, counting their unchanged trails and granting every other panel complete freedom. These are conservative upper bounds for specific events under the random control law, never a readability probability.

### Follow-up H — Does the free initial cause abstentions?

C establishes coefficient separation on the development bands. The remaining selection question is h. For each of the four development bands, generate 4,096 independent proposal streams using W372 rng_for('W623','head-risk',band label,replicate,...) in the draws.py sampling law, including a and b and the support test. Record failures without replacement. Assess both languages and all 29 h for the true pair, as justified by C. Use exact rational likelihoods to audit ties and test every observed abstention, and the first exact and wrong-head examples per band, through the complete selector. Report exact, wrong, abstain and sampling failures as descriptive counts only. Separately search for legal abstaining examples with nine disjoint windows using a single repeated opening suffix trigram and common h. For each tied-best trigram under the source language, try greedy earliest-finish disjoint windows for each common initial in decreasing length order. Verify full support and the complete selector, including competing language. A miss cannot prove absence. No change to G.

### Follow-up I — Do 20 in-alphabet substitutions break coefficient selection?

For the four development texts under all 64 pairs, allow any 20 suffix substitutions within the planted language, h fixed. Compare each rival pair and language with the planted pair and language. For every original tetragram, retain the exact margin if untouched and grant the rival a perfect term and charge the planted text its worst possible alphabetic term if touched. Minimize the resulting packet margin by covering terms with up to 20 edits. Use the top-20 individual gains (allowing double-counting) as an independent weaker bound. Refine undecided cases by accounting for unavoidable nonletters at untouched sites in affected terms, or enumerating one-edit term minima. Replay weak cases by direct single edits. Demand >0.01 total log clearance, report any gaps without regrading. This tests the same scorer on near-source packets. h errors and abstentions are separate.

### Follow-up I2 — Check the overlapping terms independently

I's top-20 bound is inconclusive on 11 English comparisons. Recompute the exact relaxed coverage bound for all 32,256 settings with an independent DP over the age of the last edit and remaining budget. Use integer costs rounded against the claim, reverse strip charts, and verify counts and minimum gaps. No calibration on fresh data.

### Follow-up G6 — Improve the control-space bound

G5's fixed-three-panel denominator makes the intact bound vacuous. For each of its selected panels sample 2,048 Euler trails via W372 rng_for('W623','products',case,panel), deduplicate them, and convolve the exact observed distances. Count all qualifying combinations, allowing every possible trail on free panels. Verify by direct counting with sorted pair distances. For FI21's capped case use each completed panel's alphabetic trail count, relaxing a capped panel to its unrestricted count. The probability calculation assumes ideal independent uniform trail draws without a sampler interruption.

### Follow-up G7 — Merge identical partial trails

For remaining G3 caps, replace trail enumeration by a directed acyclic graph with one node per unused multiset of edges (the endpoint and total degree imbalance determine the current vertex). Use at most 2 million states per panel per direction, pruning disconnected states. Compute distance polynomials by adding shifted child polynomials. Repeat in reverse and check with a completed G setting. Exact if both traversals agree. If one direction caps, retain the upper bound from G6 for the original parent. Keep other capped counts UNKNOWN. Replay and read new extremal selections if any.

### Follow-up J — Shortest natural prefix that separates coefficients

E only establishes a sufficient length. For the same all-start K universe, find the longest suffix prefix that can be shared under distinct coefficient pairs with ≤0, ≤1 and ≤2 unclocked differences. An explicit witness gives the lower bound. To prove the upper bound, check every length-17 prefix with ≤2 errors by three exact blocks. Use the already observed 16-tick zero-error witness as a floor. Confirm by interleaving blocks and replay extremal witnesses directly, allowing repeated source windows and ignoring full support. Cap each traversal at 500 million cross-key comparisons. Compare the result to the length needed if the very same source window must be used. This is a finite K statement only.

### Follow-up G8 — Assign edge types to ticks

G7 is reaching its state cap on some long panels. For unresolved cases encode each mutable tick as a variable over distinct directed edges with the original multiplicities. Alternate pruning by adjacent endpoint consistency, mandatory or exhausted edge counts, and fixed start/end. Branch on a smallest remaining domain. Test independent reverse order and compare polynomials against prior completed cases and tiny exhaustions. Limit to 150,000 branch nodes per direction and panel initially, stop after 600 CPU seconds overall. Use this only to fill gaps with two agreeing complete results. Report remaining cases as UNKNOWN. For new selections replay using G's original ordering.

### Follow-up K — What does a single tick conceal?

Under a uniformly random one-use coefficient pair, tabulate exact possible input letters given each unclocked rank at each tick for 26, 29 and 82 equally likely inputs. Compare Bayes exact guesses to 1/N and to the value for a uniformly random permutation, both 1/N. Check the same calculation with actual per-letter training frequencies, weighting by the observed counts, compared with the best prior single guess. Average over 41 tick residues. Independently tally via inverse chart and forward histograms. Do not equate this experiment with actual plaintext recovery. For known input, find the shortest chosen sequence starting at tick 1 distinguishing all 64 coefficients, and the shortest that still distinguishes after one wrong unclocked output (minimum distance three). Enumerate increasing lengths to six over each alphabet, pruning tied pair distances that cannot reach the target. At most ten million visited nodes per question. Replay witnesses and independently verify shorter-length impossibility via position-wise pair masks or branch and bound. Any cap leaves minimality UNKNOWN.

### Follow-up G9 — Decide existence even where counts cap

The 11 remaining G8 counts concern additional EN development encodings, not the four original parents. For each, run exact propagation with a node budget of 250,000 per panel per direction, collecting already completed valid leaves even if the total caps. Combine partial distance histograms as lower bounds, selecting the largest distance witnessed. Verify qualifying witnesses physically. Require forward and reverse full agreement before reporting an exact count. Separately count any packet as feasible if a single complete qualifying twin is replayed. Keep unfinished counts UNKNOWN. Read any new record selection per band. This closes the secondary control question without treating a count cap as a negative.

### Follow-up L — Explain the alias structure algebraically

At known x and output z=2w+v the final column satisfies w−q−t = (r+2)a + vb modulo 41. Classify compatible ordered observations by the three row directions (v=0), (r=0,v=1), (r=1,v=1). Two directions determine a and b. Therefore a same-text alias requires one direction throughout, plus satisfaction of the parity equations. Classify B's unordered pair counts by this criterion, and independently enumerate allowed single-direction output sets for each pair and tick to repeat the pair reachability test. For each development start and key find the first direction change and the maximum length without a change, ignoring parity as a recovery constraint. Replay the maximal examples. Compare this sufficient known-input test to J's exact prefix bound. The gate selector receives no known letters.

### Follow-up G10 — Check the one missing existence answer

Ten of the eleven capped settings already have legal witnesses. EN21 generating index 8, reading index 2 has none yet. A single completed empty panel is decisive even if other panels cap. Test each independently under the same G8 tick assignment rules, reporting panel counts and checking negatives both ways and by independent walk enumeration if feasible. If there is no completed empty panel, search for just one qualifying example using the same constraints with values ordered toward panel distance, at most 250,000 nodes per direction and panel. Do not reinterpret a partial count as an exclusion.

### Follow-up G11 — Factor the remaining ten positive counts

Try to complete the remaining counts by splitting the tick assignment problem wherever two sets of unfixed ticks share neither an edge type nor a live neighbor constraint. Cache repeated residual subproblems and multiply independent distance polynomials. Use opposite branch order as a check and include a completed case. Limit 360 CPU seconds per band, 2 million nodes per panel and direction, bound cache memory and check arithmetic overflow. Accept a count only with agreement on both traversals. Otherwise retain the earlier physical lower bound. Replay any higher maximum witness.

</details>

## What was run

Run from the root using Python 3.9.6 on PATH as python3, with bytecode disabled. No downloads. K is the two repository reference texts. All new scripts are in scripts/work/W623 and receipts in results/work/W623. No Eye inputs were opened. W372 supplies framing checks, runo boundaries, the RNG and uniform Euler sampler. The W594 gate code was adapted locally. The primary codecs are running.py (direct reversal), replay623.py (rotate two lists and swap partners) and certificate.py (independent forward table, inverse index, explicit eligible-rank count, rational products). restrictions.py runs on the evaluator side only.

To rebuild development diagnostics use a clean W623 output directory in a separate checkout. The receipts are exclusive-create. Build each .cpp with clang++ -O3 -std=c++17 to the corresponding basename in generated/work_W623, also used as TMPDIR. Run python3 -B on these scripts in the stated groups. The times are CPU seconds rounded to the nearest second, combining driver and native counters. Implementation checks are outside the 180-second selector limit.

|Part|Scripts in run order|CPU seconds|
|---|---|---:|
|Controls|develop.py, gate.py rehearse, restrictions.py|21, 12, 4|
|A/A2|windows.py with windows.cpp and schedule.h|432|
|B/B2/B3|letters.py, support.py, maxima.py|219, 148, 2|
|C/C2|score.py, margin.py|249, 246|
|D|heads.py|29|
|E/J|distance.py, prefix.py using distance.cpp|79, 30|
|F|damage.py using runs.cpp and damage.cpp|27|
|G/G3|trails.py, pruned.py|75, 474|
|G2/G4|near.py, tight.py|15, 140|
|G5/G6|space.py, products.py|5, 16|
|G7/G8|merge.py, assign.py|195, 211|
|G9/G10|exist.py 0, exist.py 1, last.py|94, 124, 19|
|H|initial.py|202|
|I/I2|robust.py, age.py|10, 11|
|K/L|leakage.py, direction.py|17, 9|

The G3/G7/G8 drivers share trails.py after consolidating their common traversal harness. Native kernels also use the matching script stem unless indicated. Overlapping diagnostics used at most two heavy processes. Timings exclude the abandoned first feasibility pass, 192 CPU seconds of the first G7 attempt, and compilation. A cap gives UNKNOWN for that search.

The gate used gate.py freeze, fresh once, then inspect in a separate process while fresh awaited the 12 reading flags. Do not redraw this suite. The frozen gate.py verify regenerates the same cases but has a tuple/list comparison defect. Use verify_receipt.py for the canonical replay described below. All pins are in freeze.json with the protocol snapshot in protocol.md. Each isolated solver child gets one wire and training counts through stdin, with the working directory in generated/work_W623. No answer files or salt are supplied to it. This is process and data-flow separation, without adversarial host isolation. A later assigned frozen run would call gate.ticket once with the pinned counts and a reconciled E packet in the stated order, retain the exact selection or abstention, and use replay623.verify. This worker stops before E.

G11 used factor.py 0 and 1 (284 and 363 CPU seconds including setup, native limits separately). check.py reconciles the receipts. preflight.py (14 CPU seconds) also confirms all twelve development selections with exact rational products. An initial interactive import resolved a different gate module after importing draws. Use the script directly or import W623 gate first with scripts/work/W623 first on the path, as in preflight.py. The independent solver child never imports gate.

## Results

### Fresh synthetic gate

I read every selection in full, 108 panels in total. Before reveal I marked tickets 4 and 11 as sustained English and 7 and 12 as sustained Finnish. The other eight had recognizable openings followed by mixed symbols and broken text. The sealed flags were `NNNYNNYNNNYY`. After reveal those four tickets were precisely the plants. All four passed the union and no-double checks on proposal 1.

|Ticket|Source runos|Planted a,b,h|Selected a,b,h|Correct / 1,027|Twin tickets and wire distances|
|---:|---|---|---|---:|---|
|11|EN XXVI–XXXVII|2,6,S|2,6,S|1,027|5 (748), 9 (758)|
|4|EN XXXVIII–L|7,1,T|7,1,N|1,018|8 (746), 2 (763)|
|7|FI XXVI–XXXVII|8,4,I|8,4,I|1,027|10 (750), 3 (740)|
|12|FI XXXVIII–L|4,5,V|4,5,V|1,027|1 (751), 6 (733)|

On ticket 4 the differing coordinates are exactly (panel,0) in all nine panels. T and N are legal initial values 19 and 13. Both emit 66 and never enter a later round. Holding (7,1) and the suffixes fixed therefore proves equivalence for all nine changes together. Direct and independent physical encoders reproduce all nine original wires from both texts. grade.json records the coordinate-level certificate, independent panel digests, exact score cross-checks, selection details and source windows. The 1,018 correct letters give 99.12%, above the required 1,007.

Each fresh ticket gave 1,856 distinct texts with no duplicate pair on the same suffix. On each plant exactly one pair produced a wholly FI29 suffix. On English plants it also fit EN26. The other 28 heads under the same pair are legal regardless of the K drawing law. Evaluator-only lookup of disjoint windows across all four fresh bands recovered the planted h alone in every case. The scorer was given no window locations. On the nulls even the minimum number of cells outside FI29 ranged from 476 to 512.

### Freeze, budget and verification

All times here are UTC on 2026-12-13 from date -u. The protocol froze at 10:51:29, before generating the salt. The evaluator committed to the answers and shuffled wires at 10:51:36. All outputs were sealed at 10:51:49. The reading record was written before the reveal record, both at 10:52:04 at one-second resolution. The controller reads the flags before writing either record. Reproduce from [the frozen protocol](../../results/work/W623/protocol.md) and [the pins](../../results/work/W623/freeze.json). Inspect [the selections](../../results/work/W623/sealed.json) with `python3 -B scripts/work/W623/gate.py inspect`.

Each ticket exhausted 1,856 keys and 3,712 language evaluations in 0.499–0.558 CPU seconds (6.373304 total, limit 180 per ticket). All 12 selections were unique, no gate caps. Independent score enumeration agreed on all 22,272 key evaluations and exact rational products agreed on all winners. All 108 selected panels re-encrypted. Fresh generation, solving, grading and replay used about 36 CPU seconds in the parent and children combined.

**Reproduction caveat.** The extra frozen `gate.py verify` command failed at its final in-memory comparison. The only differing field was aliases, built as Python tuples and loaded from JSON as lists. No frozen file, score, flag or grade was changed. Run `python3 -B scripts/work/W623/verify_receipt.py` instead. It checks all commitments, regenerates the same draws, independently grades the sealed outputs and verifies that the entire recomputed grade serializes byte for byte to the saved grade. This took 22 CPU seconds. [Verification receipt](../../results/work/W623/verification.json) and [grade](../../results/work/W623/grade.json).

<details>
<summary>Development evidence and limits of the synthetic result</summary>



Index p denotes (1+floor(p/8),1+(p mod 8)). EN17, EN21, FI17 and FI21 denote the two bands in each language. An initial is at position 0. Ticks 1 through 24 are fixed in every twin. Letter-only results concern suffixes, with any valid common initial added separately.

The exhaustive table check passed on 215,168 input, tick and pair combinations. Every tick permutes 0..81. Each of the 64 tables was a singleton class over each of 82, 29 and 26 symbols and separately over each of the four sampled suffix packets. The clock has period 82 even though the internal table has period 41. Direct round reversal and a chart built by rotating two parity strips and swapping column partners agreed on all 5,248 constant input streams of 135 ticks. A full-palette cyclic wire walk round-tripped for every pair (65,728 cells). Wrong head, length, double, range and missing support all rejected. A flat score gave 1,856 distinct tied texts and abstention. Rehearsal rejected changed digest, missing ticket, altered key, cap and a readable null flag.

|Band|Planted a,b,h|Selected h|Correct|Twin distances|
|---|---|---|---:|---|
|EN17|4,8,T|T|1,027|733, 746|
|EN21|6,8,Y|E|1,018|744, 740|
|FI17|5,8,A|A|1,027|751, 747|
|FI21|2,1,S|S|1,027|738, 736|

All four selected the planted pair. Evaluator-only lookup of disjoint K windows admitted only the original pair and head per sampled source. The nine Y→E changes are legal under the cipher even though the altered text fails the K lookup. The selector never uses that lookup.

### Natural windows versus unrestricted letters (A–D, E, J)

|Band|Eligible starts|Longest identical prefix, same window|EN26 packet rivals|FI29 packet rivals|Minimum score gap on any single panel|Sum of length minima|
|---|---:|---:|---:|---:|---:|---:|
|EN17|63,874|13|45|120|60.77|708.54|
|EN21|76,765|12|51|125|59.41|673.04|
|FI17|48,567|12|6|60|53.04|648.82|
|FI21|60,192|16|6|70|47.34|531.80|

Packet rivals count ordered generating and alternative pairs out of 4,032 admitting at least one full-support nine-panel packet from the band that also decrypts to letters under the alternative. The alternative need not be verse. EN26 here constrains the rival suffix only. The original source h is retained for comparison. No identical suffix sequence survived 97 ticks. The direct scan and shifted bitsets agreed at every prefix length. Earliest-finish scheduling over subsets is exact for disjointness since earlier completion never hurts the next interval. Every feasible schedule class yielded a supported example after searching alternative intervals as needed, with no caps. The first slow Python feasibility pass was interrupted after 465 CPU seconds. A2 completed the same question using the compiled schedule search.

Within the 249,398 eligible starts, 15,961,472 start/key choices, direct block joins and interleaved joins both found zero cross-key pairs within two mismatches at 24 ticks and zero within four at 97. With d differences, one of d+1 disjoint blocks must match. Whole-block hashes were followed by exact comparison. At 17 ticks there were ten pairs within two differences. Longest agreements with ≤0, 1, 2 errors were 16, 19, 20 ticks respectively even allowing different K windows. Runo 22, FI offset 3,572, indices 40 and 47 attains 16, and offset 3,570 indices 24 and 31 attains 19 and 20. These are local witnesses only. Any two development packets with different coefficients therefore differ on at least 27 of the fixed unclocked ticks and 45 of the first 97 ticks summed over panels. In particular two radius-20 neighborhoods cannot overlap in the latter coordinates.

Under fixed coefficients the suffix determines the wire for every initial. Source restrictions change that answer. Equal suffixes with different left letters extended 160, 110, 234 and 123 cells within the four respective bands and at most 74 across different bands. Grouping and sorted suffix scans agreed. Only EN17 and FI17 had a head pair usable at every length separately (two and six ordered pairs). None admitted nine disjoint windows on both sides. Thus the finite development K source identifies the plaintext, whereas G judges cipher equivalence with a free initial.

The score columns are conservative total log gaps rounded down. C covered 9,039,631,104 ordered window-length/rival comparisons in 1,005,572,736 start/rival scans. The planted language and true h beat both rival languages even granting a perfect rival opening term per panel. Charging only nonletter penalties already certifies many cases, with 16,449,786 scans refined by actual scores. A second implementation scored from independent charts, stopping only after both costs exceeded the largest available true cost by over 150. It reproduced every band minimum. A wrong coefficient cannot win on any such packet. A wrong h or a tie remains possible.

|Suffix alphabet|Pair admits same text|Max keys for one text|Pair admits two different texts|Maximum simultaneous distinct suffixes|
|---|---:|---:|---:|---:|
|EN26|231|3|1,839|33|
|FI29|263|4|1,924|40|

Pair columns use 2,016 unordered pairs per alphabet. These are existence questions on arbitrary letters. The columns overlap. For same text 247 and 267 pass local tick compatibility, then 16 and 4 cannot cover all ranks. For two readings 1,890 and 1,963 pass locally, then 51 and 39 fail coverage. Every remaining pair has a physical witness, with at least 1,009 and 1,011 suffix differences respectively for the two-reading constructions. For a clocked rank d the wire value is either d or d+1, so the extreme reachable predecessors suffice to test whether each value can occur. Direct reachable sets agreed. Coverage is necessary, and the witnesses separately establish sufficiency here.

Subset search proved the same-text maxima but hit 10 million subsets in both unrestricted-text searches. B3 closed those gaps. Any simultaneous key set must lie inside one permitted-key set at every tick and allow every wire label somewhere. Intersect these necessary constraints and discard inclusion-dominated subsets. Adaptive and fixed-order intersection left five size-33 and two size-40 candidate sets and no larger sets. Physical packets achieved both maxima with minimum pairwise distances 435 and 410. This quantifies ambiguity of letter-only inputs without attributing language to them.

### Initial selection and robustness (H, I, I2)

|Band|Exact|Wrong h only|Abstain|Draw failures|
|---|---:|---:|---:|---:|
|EN17|3,570|526|0|0|
|EN21|3,393|702|1|0|
|FI17|3,337|759|0|0|
|FI21|2,976|1,120|0|0|

Only the nine opening terms depend on h. In 16,384 development draws using the proved coefficient separation there were 13,276 exact texts and 3,107 with nine errors. EN21 replicate 1,288 tied on J, Q, V and X. Full-menu and rational-product audits agreed on all nine sampled checks and four constructed ties with repeated opening trigrams. Those constructions tied on 3, 3, 2 and 19 initials.

For each of 32,256 comparisons on the four sampled texts (64 generating pairs × 63 alternatives × 2 rival languages × 4 texts), permit up to 20 suffix substitutions within the planted alphabet. Each affects four or fewer consecutive terms within a panel. Giving a touched rival term log score zero and charging the planted term its worst legal cost is conservative. Summing the 20 largest individual losses double-counts overlaps and leaves 11 English gaps. Maximizing actual coverage by disjoint intervals of up to four terms closes them. Overlaps can be split into disjoint intervals without increasing their number. A second DP tracks the age of the last edit and rounds costs against the claim. Minimum remaining gaps exceed 421, 488, 1,094 and 2,340 total log units respectively. Also checked 2,120 individual substitutions. This result leaves the initial and abstention risk open.

### Matched controls (F, G2, G4)

Across all 15,961,472 development start/key combinations the longest constant run of clocked pre-deletion ranks is three. After an input edit any further mismatch caused by deletion alone emits d and d+1. Another unchanged rank can separate these neighbors only if it too is d. Thus 20 edits affect at most 80 wire cells. Forward and backward optimization on the 256 supported encodings of the sampled texts gives exact maxima 40–60 with prefix and endpoint fixed while relaxing edge counts and full support. All maximizing paths replayed.

At different coefficients the fixed 24 ticks already force at least 27 errors against any development K target. At the same pair allow even repeated windows and mixed bands. At most one panel costs more than ten errors. Every other target must match at least one of eleven disjoint prefix pairs, which generates a complete candidate list. Test each candidate on the observed directed edges, allowing arbitrary reuse. A first bound left FI17 at 202. Counting two wire differences per changed rank plus one for each adjacent equal parent rank, and combining budgets across panels, gives upper bounds 146, 150, 151, 145. Independent backward walk maximization gives 124, 124, 123, 124. All are below 199. No qualifying twin of these 256 encodings can be within 20 errors of a development K packet. A partial reading is still possible.

### How much the split conceals (K, L)

A single unclocked rank already leaks some information. With equally likely keys and known tick, the best one-letter guess under uniform inputs succeeds on 17.61% for EN26, 16.38% for FI29 and 7.59% for all 82. The prior-only and independent uniform-permutation rates are 3.85%, 3.45% and 1.22%. With empirical training frequencies the English rate rises from 12.96% to 29.31%, Finnish from 11.75% to 30.84%. These are exact averages of the largest input mass per output over the 41 tick residues. They are not predictions for real Eye letters.

Two chosen input letters CA distinguish all 64 pairs at ticks 1–2. Five letters ABINQ give minimum unclocked distance at least three, enough to correct a single unclocked error. The minimum lengths are two and five in all three alphabets. Forward equality-mask searches and reverse shorter-word checks agree. These probes are neither natural-language cribs nor proposed Eye fits.

The split explains the ambiguities. For known x and z, (r+2)a + vb = w−q−t modulo 41. The coefficient rows have only three directions, namely (1,0), (2,1) and (3,1). Two directions determine the pair uniquely over the field. Thus distinct keys giving the same text must have v=0 throughout, or v=1 throughout with r constant. This is necessary only. Imposing the parity test and reachable ranks in those three modes reproduces the 231 EN26 pairs as 197+9+25 and 263 FI29 pairs as 207+25+31. Across all development starts and keys the longest single-direction prefix has 26 ticks (FI runo 22, offset 3,570, index 31). The earlier exact separation at tick 17 uses the parity test as well.

### All-letter Euler controls (G, G3, G5–G11)

**A deliberately selected twin can read as verse.** At the first G cutoff the FI21 source encrypted and read under index 11 had a distance-291 twin, selected as (2,4,S). I read all nine panels. Panels 2, 3 and 6 retain sustained Finnish, including the passage about the youngest sister. This counts as readable in a stress test. The complete wire and selection are in trails.json, examples index 3. This was selected for distance conditional on all-letter decoding, on development data, outside the eight random gate controls. The gate cannot establish that every legal Euler twin is unreadable. The retained wording comes from the source.

Of 256 × 64 FI29 and 128 × 64 EN26 encoding/decoding combinations, 407 passed the 24-tick letter check. The original enumeration completed 356, giving 65 positive and 291 negative. Endpoint and deadline pruning added 18 positives. Residual multiset caching did not close the remaining 33. Its first wrapper incorrectly required that a previous positive finish in this algorithm too. The repeat recorded caps as UNKNOWN and checked agreement on completed controls. Edge-to-tick assignment with multiplicity propagation closed 22 more, with opposite traversal checks. Of the 11 remaining, 10 yielded complete physical witnesses even with capped counts. EN21 index 8 read at index 2 has zero trails on panels 3 and 8 separately, confirmed by direct forward and backward checks. Thus **115 settings have qualifying all-letter twins and 292 do not**, counting alphabet and key combinations separately. All existence questions in this menu are decided. Counts sum over keys and need not represent disjoint sets of wires.

I read all development distance selections. The first maxima by band were 582, 612, 476, 291. Later searches raised the known lower bounds to 693, 749, 655, 593. The largest-distance examples at those four bounds have recognizable openings but fail sustained reading across three panels. Intermediate FI21 examples retain substantially more text. None of these adversarial controls is evidence of a puzzle solution.

On the four original development parents only, the FI29 counts of qualifying all-letter wires are 0, 0, 0 and 5,718,998,990,859,951. In each case only one pair passed the fixed prefix. Directed spanning-tree cofactors, outgoing factorials and parallel-edge correction give the unrestricted vertex-string counts. Modular determinants agree with integer elimination, also checked on all 384 seven-edge no-double ternary strings. For the accepted denominator fix three panels, then count distinct combinations of sampled trails on those panels already making 199 changes, with all other panels free. Between 6.65 and 8.45 billion qualifying combinations were verified per source. After subtracting one for second-twin sampling, the largest upper bound for preserving any three entire panels is 2.22×10⁻¹⁰. Before the FI21 count completed, granting capped panels unrestricted trails bounded the all-letter chance by 6.86×10⁻³⁶. The count from G8 lowers it to 4.19×10⁻⁷⁶. These are bounds under ideal uniform sampling for these specific encodings. Neither event defines readability.

G11 factored independent tick sets and cached repeated subproblems. Seven more positive counts closed, giving 404/407 exact. The three remaining positive counts are UNKNOWN beyond lower bounds, namely EN17 0→0 and EN21 0→0 and 8→8 under FI29. The EN17 maximum witness improved from 693 to 697. I read it in full. Aside from preserved openings it is garbled.

</details>

## Limits

The 4/4 result concerns the specified source, tiny coefficient menu, shared initial convention and random twin law. The control stress test shows why recognizable copied passages alone can mislead. The three capped secondary counts neither affect gate tickets nor exclude a cipher. Development bounds do not extend automatically to other books, noisy wires or the Eyes. The additional counting work ended after the existence question was settled. Further counting would only refine multiplicities of already witnessed controls. The gate passed, so this item stops before any Eye run.

## Next

One separately assigned frozen Eye run under the saved settings, with a 180 CPU second solver cap plus roughly 10 minutes for independent framing, replay and full reading.

WORK_SUMMARY id=W623 verdict=TOOL readable=no gate=passed eye_data=no minutes=56
