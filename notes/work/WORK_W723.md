# W723 — Reconstruct shuffles abandoned at the first duplicate reader (Codex worker 1, GPT-6, 2026-12-14 11:38:15–12:37:57 UTC)

## Result

No 74- or 82-row table stopped exactly at the published deal when a duplicate reader caused an immediate restart.
The largest table that stopped there had 6 rows without the final singleton draw and 48 with it.
Letting the program delay the restart gave 6,592 complete numerical readings. Each needs at least 74 letters under cycling or 65 under fresh shuffled bags.
That rules out the proposed 27-, 30- and 37-letter systems in this search. It does not identify a plaintext or explain how the deal was made.
The result is limited to 65,536 draws before the deal. A looser model with separately depleted bags still has open cases at 37.

## Test as fixed before running

Fixed 2026-12-14 11:39:31 UTC before running the new test. Start supplied by the job.

[Batch 40 and W723](IDEA_QUEUE.md#batch-40-2026-12-14t110626z-ranking-job-by-worker-4) give the model. The nine dealt cards and the openings are public controls. There is no held-out panel. Targeted searches of notes/IDEAS.md and data/research-map.json for duplicate readers/tops, inverse shuffles, early rejection or abandonment, 234899046, 16807 with shuffle and homophone bags found no exact test. [W695](WORK_W695.md) rewound whole rejected rows and explicitly left early abandonment open. Here an abort changes the state starting the next proposal. [W688](WORK_W688.md) motivates checking singleton consumption. [W683 D](WORK_W683.md) checked pair schedules for different streams. Here the symbols are identities of accepted inverse rows.

* Use p=2147483647, S=234899046. For each d=1..65536 start empty at S·16807⁻ᵈ mod p. Advance s←16807s mod p before each draw. Shuffle a fresh identity of 83 cards, swapping i=82 down to 1 with j=floor((is+floor(p/2))/p). On the first j=0 the inverse reader is i. If used, discard immediately including that draw, even at i=1. Otherwise finish and keep the inverse. No hit means finish and reject. Completed proposals, including no-hit rejects, cost either 82 or 83 throughout, the extra draw being i=0. No singleton on abort. No gap to S. Count only **first** reaching A=74 or 82 at S, both milestones on one trajectory per cost. No incomplete row counts. Four cells, 262,144 start and size tests.
* Precompute first hits by start. Check every distance at S with independent direct draws through the endpoint or reaching 82, recording 74 along the way. Check exhaustive tiny tapes, leading zeros and last-swap duplicate aborts. Use Python Random(723) per Batch 40, drawing 99 randrange(1,p) terminals first, in order, and repeat the same horizon and menu for descriptive counts. A boundary alone earns no credit. Regenerate each successful S bank physically, checking accepted permutations, rejects and the subsequent deal.
* Use W695 rewind.py and physical.py. Verify results/work/W671/deck.json, D9/D after 9/82 draws (1465118639/278659395), c0 from slots 74..82, messages.json vs trigrams.csv digits under data/derived, E1 W1 E2 W2 E3 W3 E4 W4 E5. Reset to each B per panel and keep earlier fields verbatim at each raw start c1,c3. For each accepted q emit deck[q[0]] and gather by q. Unique readers force row identities. Replay all available prefixes and first missing sites independently. Check 66,5 and both long openings wherever included. Count ordered and unordered banks and duplicate packets.
* Only complete packets go to W683 bags.cpp and bags.py on the **whole payload** in each panel. For any two rows sharing a letter, cycling (free phase) requires alternation. Fresh shuffled bags require AB or BA in each pair from the first projected visit with a possible final singleton. Reset per panel. Independently check conflict clique edges and compare sizes to 27,30,37. Test both rules on disjoint pools for English and Finnish using Batch 40 normalization of data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt. Include known legal generator starts and a forced missing read. No fitting, naming or language search.
* No boundary, a missing reader anywhere or a verified clique larger than the alphabet excludes that cell. If all fail, NOTHING for this bounded family. Compatibility alone is UNCLEAR. Any unresolved checks remain UNKNOWN. No inference of authorship, language, or starts beyond 65,536. No recovery gate.

### Follow-up 1 — How selective is the endpoint, and can a different table size rescue it?

Fixed 2026-12-14 11:43:47 UTC after the zero at S and 3/99 positive controls.

Retain immediate abandonment, S, both costs and the exact horizon. Record **all** sizes 1..82 that first finish at S and the closest earlier end for each requested cell (diagnostic distances only, no gap banks tested). For each exact end check its last reader is new, regenerate and apply the same body conditions where relevant. Fewer than 27 rows cannot fill 27 nonempty pools. Check for a shorter certificate by computing the maximum attainable size at S. Use two routes, chronological per-start lookup and a sweep that batches all starts meeting at a proposal boundary. For the latter, membership tests are bit operations over origins. Compare exact lists. Verify that delaying a leading cut past a whole initial no-hit proposal preserves the end and rows.

Repeat the four original cells by a second implementation for all 99 terminals. In addition take the first random terminal as origin of a separate calibration window. On the next 131,072 draws count **each** of the last 65,536 terminals with a full 65,536-draw lookback. No Eye body tests on these. Report multiplicity distributions and how many starts share an end under uniform terminal vs weighting by successful starts. These overlapping windows describe clustering, with no independent-sample or p-value claim. Check the sliding count against direct single-window tests at spaced endpoints. This control does not alter the original decision rule.

### Follow-up 2 — Does the timing of the duplicate check decide the result?

Fixed 2026-12-14 11:46:11 UTC after the all-size scan.

Immediate checking and W695's full shuffle are two endpoints. Test delayed detection **only** on duplicate proposals. A program may check a flag as it finishes a loop block, unroll part of the shuffle or defer the retry by a fixed number of draws. Keep A=74/82, the two full costs, no-hit rule, same tape, all starts d=1..65536, first finish exactly at S, deal verification, body conditions, no names and thresholds. No gap. No statistical claim.

Number draws from 1. For c=82,83 take the union of the following fixed schedules, identifying schedules by the 82 lengths they charge for a duplicate detected on draw h=1..82. Check at c in all cases. For the first three families abort on the first checkpoint at or after h.

1. Choose zero, one or two arbitrary checkpoints among 1..c−1.
2. Check periodically at b, b+m, … before c for all periods m=1..82 and b=1..m.
3. Check every draw in any one nonempty contiguous interval within 1..c−1.
4. Instead charge min(h+k,c) with fixed latency k=0..c−1.

Count duplicate schedules, start aliases and banks separately. Use two implementations including a last-reader early exit vs distinct-reader simulation. Compare exact successful start indices per schedule. Check menus independently and test delayed decisions with tiny tapes and full-size positive controls. Only verified exact ends may enter this follow-up body test. On complete streams a directly verified set of 38 mutually conflicting rows suffices for all three thresholds. Use the same criteria as above, with independent conflict and physical replay. Any incomplete computation stays UNKNOWN.

### Follow-up 3 — Can initially depleted bags rescue complete streams?

Fixed 2026-12-14 11:50:17 UTC after finding complete 82-row streams with delayed checking, before measuring their conflicts.

For every complete packet from Follow-up 2 allow the first bag of a letter to be partly used. Subsequent refills are fresh. Test (i) one common initial consumed subset for the nine panels and (ii) arbitrary initial subsets by panel. Keep disjoint fixed pools. For a pair of rows in the same pool, every prefix count difference, including 0, plus an initial offset from {−1,0,1} must stay in [−1,1]. Check range ≤2 pooled across panels in (i) or within each in (ii). Use W683's partial projection in (ii). Check all reported cliques independently, including direct projection checks. Validate on known initial partial bags of both kinds. Only lower bounds above 27,30,37 exclude. A smaller bound leaves the respective alphabet unresolved. Do not recover a partition. This weakens the schedule condition only, with no change to the fresh-bag judgement.

### Follow-up 4 — Weigh entire possible pools for the difficult partial-bag cases

Fixed 2026-12-14 11:52:17 UTC after the first clique pass left 1,145 independent-depletion packets at or below 37.

For exactly those packets, tighten the lower bound without selecting a partition. Use [W683 E](WORK_W683.md) single-pool feasibility and nonnegative integer weights. Restrict its LP to a growing set of individual pool constraints for speed. Try to make total weight exceed 37 times the heaviest permitted pool. A candidate proof counts only after an independent integer capacity check. The second check may project one proposed pool at a time onto each panel and enumerate possible positions of the first refill instead of initial consumed sets. Compare on exhaustive short words and known legal pools. Use at most 5 million candidate extensions, 10,000 pivots per proposal, 50 LP rounds, 10 million verification nodes per packet and 20 CPU minutes in all. Caps and failed checks leave only the earlier bounds. No optimality claim, no assignments recovered and no change to the original verdict.

### Follow-up 5 — Is the obstruction local to the end of the stream?

Fixed 2026-12-14 11:54:28 UTC after the forward maxima of 6 and 48.

Return to immediate abandonment. Seek a short independent certificate by rewinding from the last required acceptance. Keep the set F of readers already accepted in the suffix, forbidding every earlier proposal that touches F, including duplicates. A completed no-hit is neutral. An earlier acceptance enlarges F. A duplicate abort must end at this boundary and leaves F unchanged. For an upper bound ignore whether that duplicate was actually available. Count maximum depth in draws and acceptances on this relaxed graph within the same horizon. If that is too weak, intersect with the requirement that every duplicate needs an earlier acceptance, or a reader already present at the beginning of the suffix. Record maximal feasible suffixes for an arbitrary entering set versus empty, respecting final capacities. Evaluate exact maxima only on exhaustion and distinguish obstructions from attainable constructions. Cap each reverse search at 5 million states. Check by tiny exhaustive forward enumeration and independent replay of any decisive certificates. No new body tests or claims outside the lookback.

### Follow-up 6 — Compress suffix constraints instead of enumerating paths

Fixed 2026-12-14 11:56:47 UTC after the explicit 83-cost reverse search capped at distance 1,456.

For a bound on the **oldest possible proposal boundary**, drop F supersets at each distance. Every continuation allowed by a larger forbidden set is also allowed by a smaller one. With arbitrary starting contents and final size 82, the bound is exact. Supply initially every nonzero reader outside the accepted suffix. For 74 the same witness works if at most 74 distinct readers are touched in that suffix, filling up to 74 with untouched ones. Otherwise the result remains an upper bound for 74. Reconstruct the longest witness and simulate it forward. Check both costs with direct incoming edges based on card positions and a separate backward checker using draw thresholds. Include short exhaustive controls. Cap each at 5 million retained states. If this succeeds, the older all-path cap stands for those separate counts. Keep initial contents separate from the empty-start primary claim.

### Follow-up 7 — How many distinct initial bag configurations are needed?

Fixed 2026-12-14 11:59:29 UTC after the 572 partial-bag gaps at 37.

A common depletion pattern is already excluded. Between that and nine independent patterns, a header or message type might choose among a few possible initial consumed subsets. Keep arbitrary refills and arbitrary assignment of panels to types. In the 572 open cells test every set partition of nine panels into 1..9 initial configurations. Require one common **set of already consumed rows**, across all letters, for each block. This implies common offsets within blocks and independent offsets across blocks. Do not select or retain a partition. Count how many partitions can be excluded by a verified clique of at least 38. A node with unassigned panels as singletons covers every continuation by monotonicity. Check witnesses with the direct binary projection automaton and count covered partitions by independent enumeration. Validate legal shared and independent configurations. Use a deterministic greedy clique, no claim of maximality. Any nonexcluded case stays unresolved. Stop at 20 CPU minutes for this step, reporting incomplete cases if any.

### Follow-up 8 — Require the same initial bag subset within a block

Fixed 2026-12-14 12:01:46 UTC after the partition clique screen.

Apply Follow-up 4 to every uncovered six-, seven- and eight-block case, grouping initial constraints across panels in the same block. Keep those same per-case caps and 20 CPU minutes for this extra pass. Verify positive weight certificates independently by enumerating possible first-refill lengths and requiring common unconsumed sets in the first block. Test that verifier against direct initial subsets on tiny words, and legal common-subset plants. Account for all cases with or without a new proof and keep only counts by packet and number of types, never a recovered partition. All other results stand.

### Follow-up 9 — Symbolic suffix check for the capped 83 case

Fixed 2026-12-14 12:04:47 UTC after the minimal-mask implementation reached its cap.

Represent all suffixes together with a reduced binary decision diagram. Define g_d(X) to mean that some relaxed suffix at distance d accepts no reader in X, where X is a set of already used sites. For full final size 82 an existential path is realizable by supplying every site outside its accepted set at the start. At a nonzero hit r, evaluate both continuations with r inserted in X. Only the accepting edge requires r initially outside X. For the duplicate edge allow preloading r, with the recursive test ensuring that r will never have to be new later. Keep the 65,536 horizon. Compare against exhaustive tiny preloads and the 82-draw certificate. If the diagrams exhaust the horizon, independently check the final upper bound using another variable order or a closed family of restrictions, and replay a maximal witness. Use up to 8 million live diagram nodes and 10 CPU minutes per order, ordering sites numerically first and by first appearance backwards second. No upper bound from incomplete work. This is a new representation of the capped suffix question only.

### Follow-up 10 — Could a few exceptional panels explain the conflicts?

Fixed 2026-12-14 12:07:33 UTC after the full-packet cycle and fresh-bag failures.

Ask how many of the nine panels could be ignored even if different exceptions were chosen for each table. For each of the 6,592 complete packets from Follow-up 2, test cycling and fresh bags separately at 37. Retain the entire scored part of each included panel, keeping fresh parity valid. Delete panels in every combination. From eight down to one retained, try to prove a 38-clique on **every** subset of that cardinality. Start from the verified full-packet bound. Stop a packet and rule at the first unproved subset, recording the last universally certified cardinality. Supersets preserve every clique. Check masks from projected adjacency against prefix balances, verify every positive certificate, test planted disjoint pools and compare cardinality traversal to brute force on small graphs. Set a limit of 20,000 search branches per subset and 18 CPU minutes overall. This gives a sufficient number of panels, without claiming minimum size or finding a coloring. For incomplete tables report the maximum number of complete panels instead.

### Follow-up 11 — How much hidden pool activity could change the result?

Fixed 2026-12-14 12:10:43 UTC after the omission check.

Bound the cost of making initial bags differ without changing any observed row or deck. Keep the externally dealt c0 and both frames exactly as before. Start from any one common depletion pattern. Allow up to three hidden pool consumptions per panel, before the first scored visit or, separately, anywhere in the observed stream. These are hypothetical pool events only. For each complete packet compare the common clique lower bound minus 37 with the total budget 27. Removing every distinct hidden row from the clique leaves a valid common-phase projection on the rest. Pre-panel consumption also obeys the independent partial bounds. Where needed for arbitrary placements, test whether the same calculation on subsets of panels, or a stronger clique among all rows, suffices. For a subset of k panels the allowed hidden budget is 3k. Test every subset if necessary, with 20,000 clique branches per subset. Check pair conflicts independently and verify the removal argument on legal hidden-event plants, including repeated hidden rows. A failed bound remains inconclusive. This is a robustness calculation on the forced streams only.

## What was run

From the repository root run `sh scripts/work/W723/run.sh` with Python 3 and Clang C++17. The [driver](../../scripts/work/W723/run.sh) builds in generated/work_W723 and uses at most two compute processes. No installation. [Manifest](../../results/work/W723/manifest.json) gives byte counts and SHA-256 for the regenerable large files. The [replay](../../results/work/W723/replay.json) pins inputs, both decks, the 36 shared-prefix checks and every primary control boundary.

| Step under scripts/work/W723 | Work | Measured seconds, rounded |
|---|---|---:|
| boundary.py, scan.cpp | Tiny tapes, S, 99 terminals | 0.6 + 15.5 + 10.6 |
| verify.py, pairs.py | Plants, physical reconstruction and inputs | 8.2 + 1.4 |
| window.py, window.cpp | Second counts, sliding window, all sizes | 13.0 + 2.9 |
| delays.py, delays.cpp | Two searches on the same retry schedules, concurrent | 111.2 and 915.0 |
| bodies.py, audit.cpp | Bank and panel verification by two routes | 39.1 + 2.8 |
| W683/bags.cpp, W683/sharedbags.cpp, certify.py | Graphs and certificate validation | about 24 + 27 + 260 |
| weight_run.py, weighted.cpp | Independent initial subsets | 85.5 |
| ancestry.py, short_check.py, short.cpp | Reverse paths and minimal masks | 9.6 + 25.5 |
| groups.py, types.cpp, blocks.py, blocks.cpp | Grouped starts and verification | 7.9 + 244.1 |
| diagram.cpp | Two variable orders | 6.3 and 8.6 CPU |
| omit.py, omit.cpp, hidden.py, hidden.cpp | Panel omissions, hidden draws | 49.2 + 1.1 |

These are stage durations from the first working runs, excluding compilation and orchestration. W683 sources are reused in place. checks.py also replays the sliding window via rolling.cpp and compares both complete retry lists byte for byte.

**Control order.** Batch 40's specific seed overrides the general queue default. Python Random(723) supplies all 99 terminals before any bank or passage draw. In cost then size order, sample a nonzero seed until there is a leading zero reject and a final-swap abort within the horizon. For each bank take English then Finnish, cycling then fresh, D9 then D, c1 then c3. Shuffle row identities into strided nonempty pools. In panel order draw the normalized passage offset, then initial cycle phases or shuffled refills in visit order. The normalization is NFC, uppercase, runs outside A–Z (also ÅÄÖ for Finnish) replaced by a single space, outer spaces stripped. Each later control suite restarts Random(723) independently. W683's own embedded tests keep their original seeds. All these are supplied-data controls without blind recovery credit.

## Results

### Immediate restart

When the first j=0 occurs at i, card zero moves from slot 0 to slot i. Every remaining exchange has both indices below i. Thus the inverse really has q[0]=i. No hit through i=1 leaves q[0]=0. Swap number h=83−i can be identified by the integer inequality 2is<p. A used reader costs h draws, even on a hit at i=1. A new reader costs the whole shuffle and is counted only at its end. At a fixed start both requested sizes therefore lie on a single deterministic path. The milestone time is strictly increasing with acceptance count.

[Boundary receipt](../../results/work/W723/boundary.json). “Reached” includes earlier finishes. Gap is the nearest strictly earlier finish in draws, a diagnostic only.

| Full cost | A | Reached by S | Exactly at S | Gap | Positive terminals / 99 | Control starts |
|---:|---:|---:|---:|---:|---:|---:|
| 82 | 74 | 48,902 | 0 | 6 | 2 | 99 |
| 82 | 82 | 17,533 | 0 | 12 | 0 | 0 |
| 83 | 74 | 47,931 | 0 | 5 | 1 | 8 |
| 83 | 82 | 19,862 | 0 | 93 | 0 | 0 |

All 131,072 trajectories at S agreed with direct Schrage draws on **every acceptance time**, including the 74th and 82nd, the stopping state and reject counts. There were 4,288 starts with a complete leading no-hit reject at each cost. Of 23,888,173 and 23,275,176 duplicate aborts, 1,631,112 and 1,577,785 respectively occurred on swap 82. There were 1,950,128 and 1,847,414 completed zero-reader rejects. These are counts across starts, which can revisit the same state. There were zero unresolved primary cells, zero banks to test on the bodies and zero outputs to read.

The physical deal replay checks every draw and both tails, 50 80 36 76 63 34 27 77 33. All 1,036 labels agreed across base-five digits, triangles rebuilt from rows and stored values. All panels start their body with 66,5. Pairwise body prefix lengths 2, 5, 9, 20 and 24 occur 18, 9, 3, 3 and 3 times. This includes the 24 shared by E1/W1/E2 and the 20 by E4/W4/E5. Inversion preserved those lengths after adjusting for the frame and stopping at any earlier failure. The known openings carry no discovery credit.

**Controls.** The tiny test uses one representative per joint rounding interval at all possible draw widths. It exhausted 4⁹ tapes for three cards and 6⁸ for four cards, all nonempty suffixes and both costs, 31,592,448 comparisons. It exercised both no-hit and last-swap rejects. All 107 positive control starts regenerated exactly. The 62, 37 and 8 cuts at terminals 992132270, 1927883128 and 1946149773 gave 57, 36 and 8 different ordered banks, with the same counts after ignoring order. No control terminal entered the Eye body test.

[Planted checks](../../results/work/W723/controls.json). Each original start and the start after dropping its first no-hit reject were recovered.

| Cost / A | Initial state | Terminal | Draws | Last-swap aborts | Starts recovered at that terminal |
|---|---:|---:|---:|---:|---:|
| 82 / 74 | 1198381705 | 1319206660 | 17,225 | 18 | 740 |
| 82 / 82 | 1833527158 | 1740137371 | 27,253 | 29 | 2,703 |
| 83 / 74 | 134328905 | 1196233472 | 15,273 | 17 | 35 |
| 83 / 82 | 330217698 | 39758699 | 33,015 | 37 | 328 |

The first run caught a control-generator error. It randomized the first cycling phase but restarted in the original order at refill. I fixed the phase across all passes and reran all controls. The boundary algorithm was separate and unchanged. All 64 legal packets (32 per rule, 576 panels, 65,152 letters) then recovered the planted rows. All 576 forced doubles failed at the expected site 0. All 4,528 planted within-pool pair tests passed. Two additional impossible sequences gave cliques of the full 74 and 82. There were 198,726 distinct pair checks across these 66 packets. For 74 rows, padded vertices in W683 were removed before comparing clique sizes.

### Follow-up 1 — all sizes and calibration

[All sizes](../../results/work/W723/sizes.json). The chronological replay labels a reader with its last start ID. A separate sweep holds bit masks of starts meeting at a proposal boundary, splits them on previous membership and schedules them into future buckets. They agree on all terminal hits, earlier gaps and numbers reaching each size. The second reader calculation scatters every draw to all origins for which it can hit zero, keeping the earliest hit. It matched all 400 original terminal cells.

* Cost 82 has exactly one start for each size 1..6. The final reader is 9. Cost 83 has 355 cuts, 340 distinct banks, sizes 1..48 and final reader 19. The 15 leading-zero aliases reproduce the same rows after removing the initial reject.
* Even allowing all sizes gave **zero complete panels** in 1,444 packet settings before removing aliases. The best individual prefix was 13 at cost 83, size 45, d=5409, D from c3, W2. The 27/30/37 sizes had 10/10/4 cuts, all cost 83.

[Calibration](../../results/work/W723/calibration.json). From control 1165221389, sum multiplicities over the four cells for every terminal after draws 65,537 through 131,072. Each gets the same full lookback. Only 2,543 terminals have positive counts. The total is 276,457 starts, the median among positive counts is 9 and the maximum is 13,525. A uniform terminal sees an average of 4.22 starts. A uniformly sampled successful start sees 3,364.36 at its terminal, since a terminal of multiplicity m enters the second average m times. The independent replay matched all counts, including zeros. The windows overlap heavily. This explains why many successful starting states can coexist with very few reachable terminals in a sample. No p-value or inference about the author follows.

### Follow-up 2 — delayed checks

The [schedule controls](../../results/work/W723/schedules.json) agree for 12,582,912 tiny tape/cost/checkpoint cases and 16 full-size plants. The tiny variant deliberately includes impossible first-hit combinations so there is no dependence on the generator producing a rare transition. Two independent constructions agree on the length vectors and the family multiplicities. At cost 82 the four families contributed 3,322 / 3,403 / 3,321 / 82 declarations before merging. At cost 83 they contributed 3,404 / 3,403 / 3,403 / 83.

One search stops if the final reader would already have occurred before the last proposal. The other tracks the number collected and the draws still needed, with no final-reader shortcut. Skipping starts shorter than 74c is exact since only a completed shuffle adds a row. The [cuts](../../results/work/W723/cuts.tsv) agree exactly across the two searches. The 1,886,388,224 nominal tests include the immediate and whole-shuffle endpoints.

| Full cost | A | Distinct schedules | Schedules with an exact end | Starts at S |
|---:|---:|---:|---:|---:|
| 82 | 74 | 7,108 | 995 | 3,008 |
| 82 | 82 | 7,108 | 39 | 86 |
| 83 | 74 | 7,284 | 3,214 | 15,762 |
| 83 | 82 | 7,284 | 471 | 1,692 |

An index in cuts.tsv is the zero-based lexicographic position of the length vector for its cost. Index 0 is immediate. The last index is whole. Neither of those endpoints has any of these 74/82 starts. The 20,548 hits give 17,367 distinct ordered tables and the same number ignoring order. A table ID follows first occurrence in cost, index, size and increasing distance order. Packet IDs append the deck and first scored raw index. Rows are numbered by increasing reader for the pool check, so a change of acceptance order cannot change a certificate.

[Body counts](../../results/work/W723/delayed.json) and [independent audit](../../results/work/W723/audit.json). Inversion locates the requested glyph in the deck, looks up the unique row at that site, then moves that card to the top by the gather. A missing site gives a contradiction whatever the row names. A second implementation drew every one of the 407,830,373 setup draws across successful starts. It reconstructed 1,534,776 accepted rows, discarded 3,642,318 duplicates, verified both deals, applied each accepted row by physically undoing its swaps and compared table aliases, 11,900,351 matched positions, 565,880 first missing sites and every complete row stream. All 625,212 panel checks agreed.

* **74 rows.** There were 15,719 distinct banks and 62,876 packet settings. E1 failed in 62,874. For the other two, 3835-D-3 needs glyph 20 at unserved site 75 in W1 at raw c36, and 5351-D9-3 needs 81 at site 13 at c29. Only four individual panels finished and no packet did. The longest prefix before failure was 115 at 2577-D-3 in W4, then glyph 40 required site 57 at c118.
* **82 rows.** All 1,648 banks × four settings gave distinct complete packets. All 82 nonzero sites are available. After a successful read only the previous glyph is inaccessible, and the payload has no adjacent repeats. Numerical completion therefore says little. No row names or candidate plaintexts were produced or selected for reading.

### Follow-ups 2–4 — pool certificates

If rows a,b belong to a common letter, delete all other visits. Each complete refill contributes one a and one b. Cycling gives strict alternation and fresh shuffling permits either order from the first pair onward. A conflict excludes a,b from the same pool. In a clique every two members conflict, requiring at least one separate letter per member.

For a second calculation let x be the number of a visits minus b visits in each prefix, including the empty prefix. Cycling requires max x − min x ≤1 per panel. Fresh bags require |x|≤1. A partly used bag allows an initial difference of −1, 0 or 1. Thus the range may reach 2 per panel, or 2 over all panels together for a common initial difference. Each test is necessary regardless of other pool members. Membership in these bounds alone establishes no full assignment.

[Conflict counts](../../results/work/W723/conflicts.json) and [certificates](../../results/work/W723/cliques.tsv). Each hexadecimal bit j denotes reader j+1. The calls to W683 bags.cpp use start argument 3 because the packet is **already sliced** at the selected c1 or c3. This preserves the first two visits in a c1 test. W683's 8,191 finite binary tests passed. bags.py rechecked 20,773,085 cycle, 17,660,461 fresh and 5,212,418 independent-depletion edges directly. The shared-bag automaton and prefix counts checked another 16,993,270 common-depletion edges. The partial controls gave 5,056 within-pool ordered pairs per initialization model.

| Schedule | Range of certified lower bounds | Packets excluded at 37 |
|---|---:|---:|
| Cycling, arbitrary phase | 74–82 | 6,592 |
| Fresh bags | 65–81 | 6,592 |
| Common depleted subset | 62–80 | 6,592 |
| Independently depleted, pair bound | 31–53 | 5,447 |
| Independently depleted, including weights | 32–53 | 6,020 |

Every row of the table excludes 27 and 30 throughout. The weakest cycle certificate is 3072-D-1, cost 83, index 161, d=40539. One weakest fresh certificate is 7746-D-3, cost 83, index 2001, d=42542. Of 6,592 full packets, 6,582 visit all 82 rows and ten visit 81. Dropping the unused row from those ten leaves at least 75 cycle and 69 fresh clique vertices. The extended pooled analysis assumes all table entries belong to pools.

[Integer weights](../../results/work/W723/weights.csv) and [bounds](../../results/work/W723/weighted.json). Within one proposed pool let zᵢ be 1 for an initially consumed row and 0 otherwise. Its prefix count plus zᵢ must differ by at most one from that of each other member. If row i ever leads j by one, require zⱼ≥zᵢ. A lead of two forces zⱼ=1 and zᵢ=0. Larger leads are impossible. Close implications to test each single pool, extending only potentially legal subsets. Any allowed subset extends to an enumeration leaf, sufficient for nonnegative weights. A linear program proposes weights with constraints added for heavy leaves. All proof decisions use integers.

If every legal pool weighs at most M, total weight greater than 37M rules out 37 letters. An independent verifier prunes by weight and pair bounds and tests potentially overweight sets by trying each first-refill position on the projected stream. It discards a set only when no offset works in some panel. The two tests and direct simulation agree on 97,733 short words. All 1,145 weight checks completed. The largest counts were 4,017,903 extensions, 10 rounds and 235,250 verification nodes. The 10,000 pivot limit applies separately to each proposal. Another 573 packets exceeded 37 and **572 remain unresolved** in this relaxation.

### Follow-ups 5, 6 and 9 — a short obstruction for cost 82

The [reverse search](../../results/work/W723/ancestry.json) makes an earlier proposal impossible if its reader will be newly accepted later. This includes earlier duplicate aborts, because they too imply the reader was already used. Working backwards from S with cost 82, the only possible successive distances and accepted readers are

| Distance in draws | 82 | 164 | 246 | 328 | 410 | 492 |
|---|---:|---:|---:|---:|---:|---:|
| Reader | 9 | 8 | 13 | 29 | 21 | 44 |

At each distance d the [independent check](../../results/work/W723/suffix.json) tries a completed proposal starting d+82 draws back and every possible abort length h=1..82. An abort needs the first hit at exactly h and a reader outside the forbidden set. No such abort is possible here. After 492 there is no permitted completed predecessor either. This six-row proof agrees with forward enumeration. The reverse controls covered 813,120 tiny suffixes with arbitrary initial contents.

For cost 83, allowing an arbitrary initial set makes the reverse question much harder. Both explicit reverse searches stopped before distance 1,457. Discarding supersets of forbidden sets reached 5,005 before hitting the cap at 5,006. A forward witness there needs five new readers, with the others already supplied for final size 82. The independently checked initial portion through 1,456 has 2,313 transitions. These figures are separate from empty starts.

The [symbolic check](../../results/work/W723/diagram.json) uses the disjunction of the two successor functions. On a nonzero hit r, the duplicate can continue with r already used, while acceptance can continue with r added only if initially absent. The last proposal must itself be an acceptance. A maximal allowed input set for this decreasing Boolean function supplies all readers except those accepted in a witnessing suffix. All four recorded witnesses were replayed physically. Both variable orders reproduced the cost-82 obstruction and passed 515,688 tiny comparisons. Both hit the eight-million-node cap at cost 83, after distances 3,106 and 3,136. **The oldest possible suffix with arbitrary initial contents remains UNKNOWN for cost 83.** No primary conclusion depends on this stronger bound.

### Follow-ups 7 and 8 — sharing initial configurations

A type means one set of already consumed rows across all pools. It fixes a common initial difference for each pair within the type. Panel assignments are arbitrary. A conflict using only some equality requirements persists as more panels are given the same initial conditions.

The [group test](../../results/work/W723/types.json) covers all 21,147 partitions of nine panels for each of the 572 packets left at 37. The program constructs groups by adding one panel at a time. On reaching a 38-clique it verifies the 703 edges with an independent pair automaton, then counts every continuation. A separate enumeration by choosing the whole next block checked every terminal assignment exactly once, including the required equalities. There were 66,205 certificates, 46,542,115 verified edges and 18 controls with known shared subsets.

| Number of types | Partitions per packet | Packet × partition cases open after cliques | Open after weights | Packets still open |
|---:|---:|---:|---:|---:|
| 1 through 5 | 18,002 combined | 0 | 0 | 0 |
| 6 | 2,646 | 2 | 0 | 0 |
| 7 | 462 | 885 | 19 | 7 |
| 8 | 36 | 3,503 | 594 | 141 |
| 9 | 1 | 572 | 572 | 572 |

[Grouped weights](../../results/work/W723/block_bounds.json) use the union of the initial-bit requirements inside each type. The independent verification tries an initial remaining length h. Until the first refill, every panel in that group must draw without replacement from the same h rows. The union of their observed initial members therefore has size at most h. Each later block again has no repeated member. Direct initial-state enumeration agreed on 132,496 pairs of ternary words and all legal common-subset controls passed. All 4,390 additional checks finished. The seven packet IDs with an open seven-type case are 3071-D9-1, 4153-D-3, 8003-D-1, 9885-D-3, 12482-D9-3, 15115-D-1 and 16378-D9-3. No feasibility witness is implied.

### Follow-ups 10 and 11 — exceptions and unobserved visits

[Panel omissions](../../results/work/W723/omissions.json). Any **four** panels suffice to reject cycling and any **six** suffice to reject fresh shuffled bags at 37 across all complete packets. For cycling, three suffice for 5,772 packets and four for the remaining 820. For fresh bags the corresponding counts for four, five and six are 313, 6,265 and 14. These are sufficient sizes. The search examined 4,778,109 subsets, certifying 4,764,925 by a 38-clique with 3,349,742,275 edge checks in total. Neither cap was reached. It also checked 35,840 small graph decisions and 48 legal pool plants. Among the incomplete packets, 62,872 finished no panel and four finished only one.

[Hidden consumption](../../results/work/W723/hidden.json). Suppose unseen draws leave the observed deck trace unchanged. Delete every distinct row consumed in secret from a common-phase conflict clique. No surviving pair lost any visit to either member, so every remaining edge is still an obstruction. A clique of size b on k panels therefore needs at least b−37 hidden events on those panels. In 6,587 packets the nine-panel bound already needs at least 28, above the budget of 27. Four more have a 62-clique on eight panels, requiring 25 events where at most 24 are allowed. The last, 14377-D9-3, has a 59-clique on seven panels, requiring 22 where only 21 are allowed. All 96 legal hidden-event plants passed. Thus even three hidden pool draws per panel, from a common original depletion pattern, cannot explain these complete streams. This argument allows the draws anywhere but does not permit hidden deck moves.

### Reproducibility

A clean rebuild with `python3 -B scripts/work/W723/recheck.py` enabled Clang undefined-behavior traps and compared a separate run against all 23 receipts. All scientific fields, text tables and bulk hashes agreed in 1,484.9 seconds. Timing fields were excluded. I then changed the book path keys to repository-relative form and verified the same digests, controls and replay records. The 23 result files total 2,368,924 bytes, largest 643,484. Direct checks covered the unstaged files. The repository budget checker also passed on the empty index diff. No staging, commit or push.

## Limits

The primary result assumes a fresh identity on every proposal, the stated integer draw law, an empty table, immediate duplicate abort, unbroken stream and first completion at S. The published deal identifies the tail. It does not establish how many cards were shuffled or how the author made a table. The timing extensions cover only their listed schedules. The backward caps concern arbitrary entering contents, separately from the fully checked empty starts. All pool conclusions assume fixed disjoint membership, one observed visit per payload glyph and the stated reset rule. Even the partial-bag bounds leave cases open at 37. This was a structural screen, with no row naming, fitted key, readable output, attribution, gate or independent holdout claim.

## Next

For the 19 remaining seven-type cases, test whether conditioning on a single pair sharing a pool or being separate gives two independently checkable weight contradictions. A joint contradiction would raise the minimum number of initial configurations again. Estimated cost 45–60 CPU minutes. This concerns only the independently depleted extension.

WORK_SUMMARY id=W723 verdict=NOTHING readable=no gate=none eye_data=yes minutes=60
