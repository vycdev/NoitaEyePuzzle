# W811 — Can ordinary word changes hide all seven edits? (Codex worker, GPT-6, 2026-12-15 02:30:30–03:29:25 UTC)

## Result

**UNCLEAR.** Ordinary equal-length word choices preserved the bits for all seven returns more often than swapping character spans. At depth four the rates were 0.400% versus 0.0096% in English and 0.292% versus 0.0136% in Finnish.
The eyes fell in the lowest 1% in 32 of 36 word comparisons. Even the best comparison detected only 396 of 500 practice cases from the alternative cipher (NC50), short of the required 400.
Adding the positions of matches caught more NC50 cases but also flagged most shuffles that preserved the visible returns.
The specified token-count weights heavily favor very short words. Shared spaces help preserve bits but make it hard to explain why all 19 edited ranks differ.
Choosing words with knowledge of the bits helped on practice passages. This does not show that the author chose words this way or that the eyes use these readers. Nothing was decoded.

## Test as fixed before running

Tier 1, W811 only. All nine panels, the tree, returns and W794's eye statistics are already exposed. The new prediction concerns the sampling distribution when whole words are chosen before drawing any bits. Targeted searches in notes/IDEAS.md and data/research-map.json for word changes, equal-length words, class-preserving words, seeded readers, permanent bits and same-clock matches found earlier related work including 1948 on same-clock calibration and IM21-ANAG on reordered words. [W763](WORK_W763.md) imposed vowel patterns and used different windows. [W780](WORK_W780.md) tested the five-edit schedule with shifted links. [W794](WORK_W794.md) dropped those links and used character spans, including a follow-up that selected them using the bits. I found no previous suffix-weighted word-pair test of these seven changes. No fitted key, literal reading or recovery gate.

* Use W794 base checks, W780 header and W721 readers as in batches 46 and 54. Reconstruct data/derived/messages.json from the base-five digits in data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json from identity with s=234899046, p=2147483647, advance by 16807 mod p before each descending swap i with round(i s/p). Check D9 after nine draws and D after 82 and 83 including singleton (states 1465118639, 278659395 and 1914101305). Check slots 74–82, 66,5 and the 24/20 splits. The W780 header also checks results/eye_passage_context_atlas_20261029/ATLAS.json, with no shifted ties used here. Each panel starts at c1, clock 0, c0 external. SD deletes the predecessor from fresh B, initially B[0]. M reads r>0 as r−1, swaps with zero then rotates the tail left by zero (U0) or r (U1).
* Normalize the two whole data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt books as in W794 (NFC, uppercase, runs outside A–Z plus ÅÄÖ in Finnish collapsed to a single space, trim, space last). First floor(N/2) words give the counts, second portion rejoined with single spaces gives the excerpt book. Verify against W763's word boundaries. Use W794 lengths and tree. Set c16 to space in both paired roots before copying it to their partners and E2/W4, leaving unrelated panels alone.
* Word source. Draw E1/W1 c17–49 and E4/E5 c17–42 independently as sequences of ordered equal-length word pairs each followed by exactly one shared space, ending exactly at the boundary. All characters agree outside E1/W1 (start,width) (25,4),(33,4) and E4/E5 (21,4),(28,1),(32,3),(36,2),(41,1). Require disagreement at both ends of each span, allow agreement including aligned spaces inside. Each step has mass count(left) × count(right) × total suffix mass, including equal words. Use integer draws. Report globally completable pairs touching each edit, including split words, marginal and sampled concentration. No support leaves that source untested.
* Draw the rest by W794 fresh.py's second-half excerpt ranges and prefix splices. Require all pairwise first splits, E1/W1 c50 different, no extra c43 restriction. E2 copies through c24, W4 through c20, redraw their excerpts against both preselected c25 or c21 siblings so word probabilities stay fixed. Comparison source uses the same c16 rule but W794 second-half base excerpts and independent second-half span substitutions with endpoint checks and original panel order. Use 50 tries per panel and 200 per packet, record retries. Keep any capped scope UNKNOWN.
* For each source, language and m=2,3,4 draw independent packets, then fresh permanent fair letter bits including space and independent uniform injections into ranks 0–81 by clock and preceding m bits (available history only). Share tables across panels and encode the same ranks on six readers. Use distinct slash-labelled Random streams rooted at 811, NumPy seeds from 128 bits. Check small inventories by independent enumeration, bit probabilities by connected components of required letter equalities, and at least 100 packets per law by direct histories, injection constraints, physical encoding and inverse reads. Replay decisions independently.
* M counts rank mismatches on the 28 copied cells c29–32,37–49 and c25–27,29–31,35,38–40,42 respectively. R counts adjacent matches within W794's 3,514 outside comparisons (both cells eligible, same pair, consecutive clocks, overlaps allowed). K counts single matches there, descriptive only. Train on 10,000 packets per law. Multiply the separate inclusive lower fractions for M and R. Using 9,999 fresh calibration packets per law, p=(1 + number with product no larger)/10,000. Include ties even at zero. Use 500 fresh own packets and 500 valid NC50 packets per source and language for the alternate model (own packets fresh per depth). Draw W780 half-active keys on that same source, encode each on the matching deck, redraw forbidden starts, reuse across depths. Include eight common body relabellings and eight random deck heads preserving the deal, plus W794's paired memory-zero control. Run controls before scoring eyes. This reuses the W794 encoder unchanged.
* Primary menu 2 languages × 3 depths × 6 readers = 36 comparisons. NOTHING only if **every** word comparison gives p≤.01, ≤10/500 own flags and ≥400/500 NC50 flags. Otherwise UNCLEAR. The separate 36 span comparisons and later diagnostics cannot change the rule. No significance claim from individual cells.

Fixed 2026-12-15 02:31:47 UTC before computation.

### Follow-up 1 — independent support and sampling checks

The raw products favor many short words. Verify every table by inclusion and exclusion over required differences, group sums of token counts squared, and unit counts for distinct pairs. Recompute the complete support, total mass and split probabilities forward. Check distinct pairs at the two single-letter edits by a separate direct spelling scan covering all feasible word placements. Check observed usage of the ten most likely pairs (allow ties), history probabilities against actual bits, the c16 span change against the same random W794 starts and both packet splices against direct absolute letter indexing. Independently reconstruct the outside mask, physical readers and decision counts, including controls. Any discrepancy needs resolution. This checks implementation only.
Fixed 2026-12-15 02:35:24 UTC.

**Implementation corrections.** The first pre-target NC50 check stopped immediately on a c50 equality because the imported assignments omitted fresh.py's following explicit append. Restored that append and restarted controls from the beginning. After the first decisions I found the sampled concentration counter pooled E1 c28 with E4 c28. Index that descriptive counter by edit start, replay the identical streams, compare all primary scores and controls to the first receipts and keep the original inference.
Recorded 2026-12-15 02:35:55 UTC.

### Follow-up 2 — how shared spaces affect the observed rank differences

All six eye traces have rank differences at all 19 edited cells, including the seven optional interiors. For each book compute the **exact** distribution of the 7-bit mask of interior letter agreements under the fixed word law. Group each transition by that mask and accumulate integer path weights. Verify by a separate inclusion-exclusion calculation for all subsets of the seven positions. Compare with a counter-hypothesis using token **frequencies** in place of counts, dividing each word pair's mass by the square of the token total. That is the probability law for independent token draws conditioned on the same boundaries and spelling constraints. The distinction matters when the number of words varies. Also compare the primary weights with no spaces inside edits, still allowing interior letters to agree.

For each of 128 masks, m and distinct 47-cell eye rank pattern, allow an arbitrary bit difference at every differing letter occurrence. Reject a matching history if rank agreement disagrees with letter agreement. Charge a clock when unequal histories must yield equal ranks, counting that clock just once across pairs. Minimize over these relaxed bit choices. Check by enumeration and a joint two-pair recursion. For fixed bits independent of the injections each such clock costs at most 1/82. Average 82^(-minimum) over the exact masks, treating contradictions as zero. Report the resulting ceiling, mass with zero charge and effect of ignoring coincidences. This only bounds the pattern before selection and ignores R. It cannot change the primary decision.
Fixed 2026-12-15 02:37:40 UTC.

### Follow-up 3 — distinguish word counting from word choice

The four-bit SD ceiling is sensitive to how we weight the number of words. Compare the raw-count, frequency and no-interior-space word laws of Follow-up 2 on fresh packets. Repeat the two-count test more precisely. Add a separate statistic for **which** ranks match. For each of the two pairs in isolation, average 82^(-minimum) over that pair's exact interior distribution for the packet's own rank pattern. Use their product Q solely for ordering packets. This product is not a joint probability. Use exact integer comparisons, no float tie breaking. Multiply the inclusive lower training fractions for M,R,Q and calibrate as before. Score impossible patterns as zero. Check costs by independent bit enumeration and replay decisions by separate counting. For each procedure print the same .01, 2% own and 80% NC50 criteria on each comparison, with no change to W811. These diagnoses use exposed windows.

Use 100,000 training, 199,999 calibration, 2,500 own per law and 2,500 fresh valid NC50 with paired zero-memory on the corresponding source per language. Use W794 fresh whole-clock rejection, verify 100 physical packets per law and the first 100 NC50 in both deck orders. Keep fresh labelled streams and both SD/M deck variants. Store M,R,K and the two masks to replay. Compare the marginal distribution of actual interior agreements with Follow-up 2, mean number of words, and empirical versus component bit preservation. Each test spans 3 sources × 36 comparisons. If a timed first law projects over 35 minutes on two processes, halve training and calibration denominator for all laws before looking at any scores. No additional decision on the eyes.
Fixed 2026-12-15 02:39:36 UTC.

### Follow-up 4 — second null preserving visible returns

Before scoring the larger comparison, condition on the visible pattern as in W794 matched.py. Draw 19,999 fresh W771 membership shuffles with W778 factored rejection. Preserve c0–2, openings, first differences, no doubles, all panel histograms and exact equality/inequality windows E1/W1 c25–55 and last triple c21–42. Check these directly. For each of three word sources and each of the two Follow-up 3 scores, take the largest calibrated rank over 36 comparisons within a packet. Compare the eye maximum against these maxima by inclusive plus-one lower rank, with sixfold adjustment. Record all-comparison flag fractions ignoring power. This asks how much the screens merely rediscover already selected copy windows. It gives no fresh discovery credit. Also score the batch's eight relabellings and eight deck controls.
Fixed 2026-12-15 02:40:45 UTC.

### Follow-up 5 — require an actual continuous source window

The raw products give almost fifteen words in 33 English cells. As a stronger language check, enumerate every second-half word start with a real following space at the exact end of the 33- or 26-character interval. Leave the left window as observed. Allow unchanged words even if absent from the first half, but require every word with an edited endpoint to have a first-half replacement under the exact masks, with changes only inside the spans. Count the surviving starts, unique base strings and distinct replacement choices, and separately require no spaces within edits. Also check how often both aligned strings occur as continuous second-half intervals (both orientations, including duplicate offsets), requiring the changed right words to be in the first-half inventory as before. Independently scan candidates by length. No support on either side leaves the joint source untested. If both sides have support, sample each base uniformly from eligible starts, each substitute by first-half token count. Keep W811's other rules. Use the same primary 10,000/9,999/500/500 test on both languages with support, as a diagnostic only, and the same component and physical checks. Only the version permitting interior spaces is simulated.
Fixed 2026-12-15 02:43:14 UTC.

### Follow-up 6 — joint probabilities when words really preserve all seven histories

The primary score does not tell how often preserving the bits also keeps outside matches scarce. For each of the three word weightings, the second-half span comparison and any supported continuous left source, estimate the joint law under the original fair bits. H means identical histories on all 28 copied positions. On fresh practice packets join the letter pairs required by H and draw one bit per component. Weight by 2^(-number of merges), including all packets in the denominator. This integrates over the original fair-bit draws without selecting replacement words by class. Reuse texts across depths, with separate bits and tables. Record the forced outside count from identical inputs and the actual R, R≤1 and K≤56, all 19 edited ranks different, and the 47 SD glyph comparisons agreeing exactly with the observed pattern including all edits. Report combinations with H and R≤1. Only D.SD has the observed M=0 required under H. These are probabilities of specified practice events before selection. Compare the estimates of H to unconditioned component calculations, verify forced matches, physical ranks and glyphs on 100 per law. Give batch standard errors and effective sample sizes. Below 20 effective contributing cases keep the corresponding ratio unresolved. For m=4 prove the stronger no-interior-agreement requirement for the joint rank pattern.

Target 2,400,000 fresh texts per language and source with 24 batches. Time 10,000 per source per language first. Choose the largest of 2.4M, 1.8M, 1.2M, .6M, .24M projecting at most 30 minutes on two processes by the slower language total, before studying scores. Pilots use separate streams and do not count. A second implementation will check the most consequential probabilities. The primary decision stays fixed.
Fixed 2026-12-15 02:44:53 UTC.

### Follow-up 7 — check the four-bit joint result by exact partition counts

At depth four under H every edited character pair has equal bits. Hence on the whole 47 positions, histories are identical within each edited pair. Reproducing the D.SD rank pattern then requires all 19 letters to differ. This is too rare to sample directly in the raw word law. Condition the path sampler on every edited letter differing (including interiors) and no interior spaces, checking the exact normalizer against the all-different mass already computed. Given this condition, the raw and no-interior-space count laws coincide, retaining different unconditioned masses. Sample the count and frequency versions independently. Use W794 partition and W778 bitspace to contract the equality graph and count all assignments giving H with zero or at most one forced outside adjacency. Verify independently with parity recursion on 100 per source and finite toys. A cap contributes the entire unknown range. Average over fresh practice texts, then multiply by the exact selection masses. Compare to the forced-event counts in Follow-up 6. These are upper bounds for the corresponding R event at fixed text, averaged with sampling error. Estimate how many of the forced matches can be attributed to the two word intervals, by also dropping any adjacency touching c16–49 of E1/W1 or c16–42 of E4/E5 and the corresponding copied parts of E2/W4. This removal only diagnoses the outside count. It does not change it in any test.

Use 100,000 texts per language and conditional source. Time a 500-text pilot each, halve repeatedly if the slower language projects over 12 minutes, minimum 6,250. No regrading.
Fixed 2026-12-15 02:48:23 UTC.

### Follow-up 8 — separate accidental letter agreement from repeated letter pairs

Use the exact 128-mask distributions to compute how often all return histories would agree if each differing letter comparison kept its bit independently with probability one half. This calculation isolates the effect of repetition. Compare to the permanent-bit component means. For the two one-letter edits (c28, c41) also calculate the exact distribution of the ordered changed letters, marginal and joint. Measure the probability they are the same unordered pair, and hence the exact chance both changes keep their bits. Verify against independent forward counts for each marginal and against simultaneous Monte Carlo draws from the larger training seeds. No additional target decision.
Fixed 2026-12-15 02:49:26 UTC.

### Follow-up 9 — what if a lucky table match hides a bit change?

The H calculation leaves open matching the observed ranks with *unequal* histories. For the primary word source stratify by all 128 interior masks using their exact masses. Sample both windows conditional on each supported mask, splitting the sampler into fixed equalities and single-cell mandatory differences, verifying every normalizer. For each draw count **all** assignments of fair permanent bits, with one removable global flip per connected letter component. For each m and each observed rank pattern discard assignments that cannot make every required mismatch. A copied equality under different histories costs at least one chance match at that clock. Average 82^(-number of distinct such clocks) over assignments, and separately for positive charges only. This bounds rank-pattern probability with arbitrary chance matches under the independent tables. Check individual assignment counts by a separate scalar walk and the H mass against components. Report the exact ceiling for fixed windows and sampling error for its average over words. This replaces no earlier bound or decision.

On SD also estimate the ratio of the averaged ceiling to the mass of H with the correct visible glyph pattern G from Follow-up 6. The denominator is a lower bound for P(G). For D9.SD only, also use W794's ordered-deletion bound at its two required unequal return ranks, checked by direct slot enumeration. Only discuss ratios with effective denominators and numerators of at least 20, and label all ratio bounds as estimates. Neither R nor discovery of the windows is part of this conditional calculation.

Use 512 fresh draws per supported mask per language. Pilot four per mask and halve the count until the slower language projects below 10 minutes, minimum 32. No chosen bits retained.
Fixed 2026-12-15 02:52:20 UTC.

### Follow-up 10 — how much could choosing the words after seeing the bits help?

On practice text only, contrast blind word choice with the strongest opposite policy in the continuous-base source. Restrict to depth four and the D.SD exact rank pattern **through H**. For each of the eligible second-half base windows, an allowed replacement must change exactly the edited letters and keep each changed letter's bit. Count every base admitting such replacements under at least one partition, with the original first-half vocabulary. Use exhaustive Boolean counting for the probability over fair bits that **some** base on each side admits replacements together. Also compute the average success for one random eligible pair of bases with freedom to choose substitutes only. Anchor one global bit and omit the unchanged space. Verify the count by explicit enumeration on tiny examples and independent direct checking on random full-size partitions. Cap construction at 1.5 million decision nodes per language or 300 seconds, with a predeclared fallback of 50,000 random partitions, exact evaluation per sampled partition and binomial error on joint support. This exercise asks whether word selection could in principle account for the difference between W794's deliberate protection and W811's blind selection. It gives no cipher identification or real key.
Fixed 2026-12-15 03:00:02 UTC.

### Follow-up 11 — can deliberate protection survive the outside count?

Follow-up 10 gives a positive opposite control, with very different support for random and chosen bases. At depth four draw 1,000,000 fresh fair bit assignments per language. Use the exact support machinery to pick uniformly by offset one compatible second-half base per pair if available. Draw the changed words by first-half token counts restricted to all 19 differences and equal bits. Preserve all remaining material, first differences and injections as before. Report the support rate, P(G), R≤1 with and without G, and R≤1 with K≤56 given G, on D.SD. Under H and all 19 changes the entire rank pattern is automatic. Verify by direct candidate scans, physical traces and exact support in both languages.

Use the same sets reweighted by the product of the two numbers of eligible offsets to represent uniform bases drawn before testing whether any compatible substitutes exist, conditional on that test passing. As a paired control on the same nine texts, forget the conditioning bits, use independently fair bits weighted through H as in Follow-up 6, and report the same events jointly with H. Use 20 independent batches, common score checks, the 20-effective-case reporting rule, and compare weighted support with the exact result. This deliberately class-aware counterfactual is confined to practice packets. The actual eye decision and every original source are unchanged.
Fixed 2026-12-15 03:02:35 UTC.

### Follow-up 12 — independent rare-event replay

The natural Finnish four-bit H, exact rank pattern, G and R≤1 estimate has effective size 11. Two independent estimates of H for English without interior spaces also differ by 3.09 combined standard errors. Check both by another route. For each continuous left base calculate the exact fraction of legal first-half token choices changing all edited letters. Use these fractions to condition the blind source on all 19 changes **before** drawing bits. This is equivalent to drawing bases and ordinary replacements until the condition holds. Keep the unconditioned mass. For English no-interior-space words also sample paths backwards with prefix totals and reverse placement draws. Do this for both the original and the all-changed strata. Preserve every first difference and use the same second-half source for the rest. Rebuild equality components by propagating minimum labels, sample H with its exact weight and use the second table generator. Compare the joint H, forced R≤1, actual R≤1 and G with the earlier estimates, with batch standard errors. For continuous windows compare the probability of H with exact edited ranks, G and R≤1 against deliberate selection **including** its fixed-base support cost. Require 20 effective contributions and investigate differences exceeding five combined standard errors.

Use 2 million independent draws per language for the conditional continuous source and 1 million for each English word check. Time 10,000 fresh cases per version first. If projected over 15 minutes by the slower worker, halve these counts together until within budget. Use 20 batches. No regrading.
Fixed 2026-12-15 03:05:48 UTC.

### Follow-up 13 — add the outside count to the weakest SD bounds

At depths two and three on D.SD the rank-only ratio bounds of Follow-up 9 are loose. Keep the primary word source and the visible-pattern denominator H with G. For the numerator also require F≤1, where F counts outside adjacencies forced by identical inputs. Use this identity for any fixed assignment. If U distinct return clocks have unequal histories, the chance that independent marks of probability 1/82 cover all those clocks is 82⁻ᵁ. Thus integrate the coincidence ceiling by sampling marks and requiring equal histories at every unmarked copied clock. If a changed bit must occur among several positions to make an unchanged edited letter give unequal ranks, any return clock affected by **all** those positions necessarily needs a mark. Pre-mark such clocks, paying their exact probability. Check this shortcut against independent enumeration.

Count bit assignments exactly per sampled text and marks with W794 partition. Demand different histories wherever an edited letter agrees, duplicating each such violation in the clause list so a single allowed violation can only be an outside match. Also report the count without marks allowed. Confirm the identity and graph counts by small exhaustive cases and direct replay, compare the unmarked part with Follow-up 6. A cap contributes the full unresolved range. Report average upper bounds before and after granting G, their sampling errors, and effective contributions. Keep ratios below 20 effective contributions unresolved. This is a conditional descriptive check of the weakest remaining count-law SD cases, with no change to the original two-count verdict.

Use 400,000 fresh texts per language shared between depths, 20 batches and a separate 1,000-text pilot. Halve the count until the slower language projects below 10 minutes, minimum 25,000. No new reader or source.
Fixed 2026-12-15 03:08:54 UTC.

### Follow-up 14 — direct check of the selection contrast

The large difference between chosen and blind substitutes warrants a direct replay without the exhaustive support weights. On continuous bases enumerate the starts able to change every edited letter with a legal substitute before consulting bits. First multiply by the exact chance that two uniform eligible starts are in these smaller sets. Draw 4,000,000 independent pairs from the smaller sets per language and a uniform integer bit map per pair. Reject the pair immediately on an unsupported word. Select eligible substitutes by token count. Use physical D.SD through the windows and W794's whole-clock draws on the accepted sets. Compare overall support, R≤1, G and their intersection using five combined standard errors against Follow-up 11's fixed-base estimates. Time 10,000 proposals with separate seeds and halve study counts together until projected below 8 minutes per language. This is a replay of the selection contrast only.
Fixed 2026-12-15 03:11:34 UTC.

### Follow-up 15 — a tighter SD bound from disjoint edit endings

The FI2 D.SD ratio estimate from Follow-up 13 is near .01. Condition on the practice text, bits and the complete within-clock rank equality patterns. These include everything needed to decide R and the 47 rank comparisons. Rank names are still uniform under independent permutations for each clock. For an edit ending with unequal ranks followed by a return with equal ranks, maximize over all ordered previous slots the probability that the two emitted glyphs first differ, then agree under SD. Count by literal deletion and independently by summing mass on the two sides of each next-rank cut. Verify by direct enumeration for small alphabets and physical checks on 83 slots. Multiply this worst-case factor over disjoint selected transitions c24→25, 28→29, 34→35, 36→37 and 41→42 on D.SD. Use E4/E5 at 24,34,41 and E1/W1 at 28,36. On D9.SD omit the 24 transition and keep the two previous 1/82 factors at c25 and 38. Apply to the independent upper numerators of Follow-ups 9 and 13, using the same denominator. Report the exact factor and the estimated conditional ceilings separately. No additional testing threshold or change in verdict.
Fixed 2026-12-15 03:13:39 UTC.

For scale count how often the already generated 19,999 return-preserving shuffles also have the exact 47-position D.SD or D9.SD rank pattern on the respective decks, and how often the pattern comes with R no larger than observed. This is a separate reference population. No discovery from the exposed choice of pattern.
Fixed 2026-12-15 03:13:54 UTC.

### Follow-up 16 — isolate the boundary imposed on the span comparison

The primary span comparison fixes c16 for a matched baseline. As a sensitivity check use the literal W794 fresh.source with the book restricted to its second half and **no** forced space. Reuse exactly the primary span source seeds, bits and first-split checks. Couple injections at c16 through c16+m by drawing the needed entries for the union of both packets' inputs. Reuse identical ranks everywhere else. The difference in R must come entirely from adjacent starts c15 through c16+m, and M must be unchanged. Verify exact packet identity after overwriting c16 on the six copied panels. Report paired change in R and the frequency of a change, then evaluate the unmodified span control under the original 10,000/9,999/500/500 rule with matched NC50. This isolates an interpretation of the comparison. It cannot change the word verdict.
Fixed 2026-12-15 03:15:00 UTC.

### Follow-up 17 — paired table check on the largest replay difference

The largest discrepancy across the later checks is 3.96 combined batch standard errors for H with all 19 letters different and R≤1 in the English four-bit no-space law. Check the original 600,000 cases and an independent 600,000 forward draws. On the very same texts and bit maps run both table generators. Only cases with all 19 differences and F≤1 can contribute. For these, calculate the exact conditional mean of R before drawing tables by summing products of adjacent single-match probabilities. A single probability is 1 for identical inputs, 0 for different letters with the same history, 1/82 otherwise. Use 24 paired batches per sample. Require exact replay of the original totals. Check the table difference in the weighted event and both mean R residuals against zero with the same five-standard-error diagnostic as Follow-up 12. This tests mathematics and implementation only.
Fixed 2026-12-15 03:22:01 UTC.

### Follow-up 18 — count the complete replacements in split edits

The endpoint table does not count complete replacements when an edit spans two word pairs. For each primary edit compute both the number of ordered sequences of whole word pairs touching it and the number of distinct ordered pairs of edit substrings. Merge repeated placements in each count. At most one space can lie inside an edit. For each possible split the two sides are independent conditional on the space, so multiply their supports and conditional collision probabilities. Remove duplicate whole-word sequences across splits. Compare effective counts, top-ten concentration and collision probabilities of the substring pairs against the exact same 61,497 primary texts per language, without drawing new bits or scoring the eyes. Independently enumerate small spelling examples. No decision change.
Fixed 2026-12-15 03:25:45 UTC.

## What was run

Reproduce from the root with `PATH="$HOME/eyeloop/venv/bin:$PATH" python -B scripts/work/W811/run.py`. The initial shell had no `python` and its system Python 3 lacked NumPy. I used the existing eyeloop environment, with no installation or download. [Scripts](../../scripts/work/W811/) use [these input checks](../../results/work/W811/inputs.json) and write compact [results](../../results/work/W811/) and ignored arrays in generated/work_W811. Times below are elapsed seconds per process, with at most two heavy processes. New streams use the W811 seed labels shown in the scripts. W794's data setup runs redirected into W811 and the later definitions are loaded without running earlier jobs. The first call of the larger simulation stopped before its first draw was scored because the imported injection routine lacked its clock-count constant. Restoring W794's NCLK and restarting it used the original seeds.

| Stage | Scripts and scale | Seconds |
|---|---|---:|
| Inputs, plans | shared.py, words.py, two books and 90 tiny inventories | 2.12 for support and toys |
| Fixed screen | practice.py, main.py, 12 × 20,499 practice sets, 4 × 500 valid NC50 plus paired zero, labels and decks | word EN/FI 18.29/17.71, spans 15.05/15.07, eye 0.18 |
| Replay | replay.py, 4,000 independently assembled packets, all tests and exact support | 5.18 |
| Interior masks | interiors.py, 2 × 3 word laws, 128 masks, 3 depths, 4 distinct rank patterns | 1.64/4.16 |
| Word weights | compare.py, 18 × 302,499 packets and 6 × 2,500 valid NC50 plus paired zero | 306.39/288.78 excluding setup |
| Matched null and scoring | selection.py and score.py, 19,999 accepted draws, both tests | 9.78 and 8.74 |
| Continuous source | natural.py, enumeration and 6 × 20,499 packets plus 2 × 500 alternate pairs | 22.24/22.24 |
| Component sampling | joint.py, 600,000 texts per language and source across three depths, 18 million rank packets | EN 634.88, FI 627.81 including setup |
| Forced pairs | forced.py, 100,000 texts per language for each of two conditional samplers | 37.35/31.68 and 27.06/23.07 |
| Letter repetitions | repeat.py, exact marginals and 100,000 training draws per language per weighting | 11.61/10.93 |
| Fair bits on every interior mask | ceiling.py, 512 × 128 draws per language | 23.96/21.88 |
| Choice support | choice.py, 2²⁵ assignments each language | 24.60/5.74 |
| Selection comparison | aware.py, 1 million fresh bit partitions per language | 103.93/51.24 |
| Independent rare-event check | rare.py, 2 million continuous-base draws per language, two 1 million English reverse draws | 114.71/113.75, 51.92 and 64.85 |
| Marked clocks | marked.py, 400,000 texts per language, depths 2 and 3 | 111.93/104.77 |
| Direct fixed-base check | direct.py, 4 million reduced proposals per language | 41.74/26.42 |
| SD factor | ending.py, 6,889 ordered previous-slot pairs | 0.28 |
| Paired boundary check | boundary.py, 122,994 paired sets and matched controls | 7.49/7.46 |
| Primary rerun | recheck.py, all 12 practice laws and 72 eye scores | 19.50/19.11 |
| Paired table check | paired.py, 600,000 original and 600,000 fresh EN texts | 42.04/41.84 |
| Full replacements | replacements.py, exact projections and 61,497 original draws per language | 3.23/3.00 |

Pilot times and sizes are in the pilot JSON files. The slower five-source 10,000-text joint pilot took 24.59 seconds and selected 600,000 texts per source, with 24 batches. Other pilots stayed within the full-size projections. The [verification manifest](../../results/work/W811/verify.json) from verify.py records hashes and sizes of all 67 replay arrays. It also checks the fixed verdict and agreement across follow-ups. The 92 compact result files total 1,307,591 bytes, with a maximum of 130,243 bytes.

**Run corrections.** I added a missing math import for the small choice check. In an unscored pilot of marked.py the earlier setup had put W794 ahead of W811 on the import path. Loading its ceiling module created six input links and a library copy in generated/work_W794, outside the permitted write directory. I verified the creation times, link targets and copied content, removed just those files and their newly created directory, restored the import path in shared.py and restarted the pilot. I verified that both the output and temporary paths now point to W811. The independent recheck of all word, span and eye receipts matched apart from elapsed time. No tracked W794 files changed.

### Reader and counting checks

The books have 72,997 + 72,997 EN tokens and 35,773 + 35,774 FI tokens. The vocabularies have 6,759 and 13,078 types. The second halves have 401,446 and 266,903 characters. All 1,036 trigrams, nine deal slots, three generator stops and 36 first differences check. Lengths including c0 are 99, 103, 118, 102, 137, 124, 119, 120 and 114. Exclude every still-shared prefix, E1/W1 c25–55, and all last-triple pairs c21–42. That leaves 3,514 single comparisons and 3,478 adjacent starts. The code checks the full list and all eye ranks by literal deletion and physical deck operations.

For the primary comparison the full 500 own packets in each law were encoded and inverted on all six readers. For 100 per law the bit histories, occupied table entries in both directions and direct nested counts also agree. NC50 uses one shared shuffle with disjoint read sites and images, and a fixed swap with probability one half per letter, redrawing illegal swaps. Both physical deck orders used the same letters and key, with a second implementation moving cards to their destinations on the first 100 valid packets per source and language. The first slot was forbidden in 11/4 extra word draws and 4/9 extra span draws (EN/FI). None of the eight common relabellings or eight deck-head shuffles had a forbidden start. No packet exhausted its redraw budget.

## Results

### Word inventory and concentration

A space is part of each step. For a word pair from i through the space at j−1, group equal-length types by their required identical letters, then discard pairs equal at any required difference. Let T(i,j) be their total count product. Set Z(end+1)=1 and Z(i)=Σ T(i,j) Z(j). Drawing j with these weights and then the ordered pair in proportion to its count product samples complete paths exactly. A pair is possible only if the prefix reaches i and Z(j)>0. Counting types once instead of using token counts gives about 8.17×10²⁹ and 8.19×10²⁶ distinct aligned English windows and 1.54×10²⁷ and 5.31×10²² Finnish ones, for the two pairs respectively.

The table counts **distinct ordered word pairs** covering the first and last letters of each edit, merging repeated placements. A split edit can use two pairs. The sample columns count the last letter's word pair in 61,497 draws per language, pooling three depths and excluding NC50. Effective count is 1/Σp² for the exact marginal. The top-ten percentage uses the ten most frequent pairs in the sample.

| Language, pair, edit | First | Last | Split % | Seen | Top ten % | Effective |
|---|---:|---:|---:|---:|---:|---:|
| EN E1 25–28 | 820,892 | 822,976 | 99.999972 | 1,236 | 44.86 | 37.69 |
| EN E1 33–36 | 823,652 | 828,246 | 99.999973 | 1,104 | 45.73 | 37.51 |
| EN E4 21–24 | 781,338 | 784,064 | 99.999970 | 1,056 | 47.90 | 33.55 |
| EN E4 28 | 8,154 | 8,154 | 0 | 178 | 87.12 | 9.69 |
| EN E4 32–34 | 159,588 | 236,936 | 99.998304 | 186 | 86.98 | 9.69 |
| EN E4 36–37 | 163,352 | 163,352 | 0 | 1,106 | 36.98 | 48.31 |
| EN E4 41 | 2,244 | 2,244 | 0 | 167 | 86.87 | 9.68 |
| FI E1 25–28 | 866,540 | 866,086 | 99.57660 | 1,917 | 31.35 | 74.50 |
| FI E1 33–36 | 884,324 | 886,874 | 99.67771 | 1,571 | 38.97 | 35.76 |
| FI E4 21–24 | 837,256 | 843,842 | 99.99872 | 1,814 | 30.31 | 63.55 |
| FI E4 28 | 23,100 | 23,100 | 0 | 377 | 73.86 | 8.68 |
| FI E4 32–34 | 273,680 | 337,786 | 98.22616 | 1,033 | 67.93 | 16.60 |
| FI E4 36–37 | 295,708 | 295,708 | 0 | 2,421 | 29.80 | 67.32 |
| FI E4 41 | 6,394 | 6,394 | 0 | 250 | 53.25 | 26.22 |

A→I alone accounts for 14.98% at both single-letter edits in English, EN→ON for 22.62% at Finnish c28 and A→E for 7.67% at Finnish c41. These are practice vocabulary pairs. The whole-file normalization also retains single letters from front and back matter.

**Follow-up 1.** Independent enumeration found the same 2,188 weighted string entries in 32 nonempty toy inventories, 58 empty inventories, and 1,280 legal replay draws. Inclusion and exclusion on endpoint equalities reproduced the transition tests (853 position pairs per book), totals and splits. Independent full spelling scans confirmed both one-letter supports and concentrations. All sampled top-ten shares were within 1.85 binomial standard errors of the exact top-ten masses, a descriptive comparison with a sample-selected top ten. The corrected per-edit counter reproduced every score, control and retry count unchanged. See [support](../../results/work/W811/support.json) and [replay](../../results/work/W811/replay.json).

### Fixed score and controls

In reader order D.SD, D.U0, D.U1, D9.SD, D9.U0, D9.U1, the [eye counts](../../results/work/W811/eyes.json) (M,R,K) are (0,1,56), (1,1,69), (9,0,46), (2,0,51), (1,1,69), (9,0,40). The only D.SD adjacency is W2/W3 beginning at c12. Both U0s have E4/W4 at c65. D9.SD's copied mismatches are E4/E5 c25 and 38. U0 misses only c39. Both U1s miss E1/W1 c29 and 37 plus E4/E5 c25,29,35,38,39,40,42. With no rotation the two decks give identical equality patterns because relabelling the starting cards simply renames the occupied positions. U1's agreement here on M,R is specific to these data.

Each p entry is the **inclusive numerator out of 10,000**, with a cutoff of 100. NC50 entries are SD/U0/U1 flags out of 500, identical on both matched decks. Own and zero counts hold on every reader. H means every one of the 28 histories agrees across its copied pair. Its probability is averaged over all 20,499 sets per row by counting components, before drawing the tables.

| Source | Law | Train median M,R | P(H) | Eye numerators in reader order | Own | NC50 | Zero |
|---|---|---|---:|---|---:|---|---:|
| Word | EN2 | 7,24 | .014312 | 1 2 1 1 2 1 | 7 | 77/170/396 | 0 |
| Word | EN3 | 10,14 | .006531 | 1 1 11 1 1 11 | 5 | 29/60/207 | 0 |
| Word | EN4 | 13,7 | .004055 | 5 5 109 3 5 109 | 7 | 29/40/3 | 500 |
| Word | FI2 | 7,16 | .008163 | 1 1 3 1 1 3 | 5 | 73/153/389 | 0 |
| Word | FI3 | 10,8 | .005442 | 2 3 45 2 3 45 | 6 | 33/75/22 | 0 |
| Word | FI4 | 13,4 | .002917 | 5 7 225 4 7 225 | 6 | 34/44/1 | 500 |
| Span | EN2 | 7,14 | .001000 | 1 1 8 1 1 8 | 1 | 96/190/390 | 500 |
| Span | EN3 | 11,8 | .000235 | 1 1 29 1 1 29 | 4 | 73/106/39 | 500 |
| Span | EN4 | 14,5 | .000096 | 4 4 98 4 4 98 | 0 | 115/94/0 | 500 |
| Span | FI2 | 7,10 | .001060 | 1 1 15 1 1 15 | 11 | 59/107/314 | 500 |
| Span | FI3 | 11,6 | .000288 | 1 1 113 1 1 113 | 4 | 54/54/0 | 500 |
| Span | FI4 | 14,3 | .000136 | 1 1 131 1 1 131 | 8 | 152/98/0 | 500 |

**32/36 word and 32/36 span comparisons reached the 1% threshold. No comparison passed all controls.** Word misses are the four depth-four U1 readings. In the span arm FI3 and FI4 U1 miss on both decks. Some very small scores come from zero training tails. For example EN2 word U1 has 8,604 training values of M≤9 and no R=0. A rank of 1/10,000 here is the lower reporting limit. The largest NC50 count of 396 occurred for English depth two U1 on both decks. This is also the reader and depth with the c40 contradiction described below. Independent direct frequency counts reproduced all 72 eye numerators and 36,000 NC50, 36,000 zero and 1,152 relabelling/deck decisions. Word flags on common relabellings and random heads were 239/288 and 242/288, span flags 232/288 and 237/288. These are dependent diagnostics.

A bit equality merges two letter components or does nothing if already implied. With d independent merges its probability is 2⁻ᵈ. The last edited letters alone all keep their bits about 3.63% EN and 2.49% FI on words versus about 1.08% in both span arms. H requires the last min(m,width) comparisons in every edit, including any earlier differences still remembered across short gaps. Full histories verified this union. Independent parity elimination and W794 contraction agree. The observed fair-bit draws for these two events were within 1.09 conditional standard deviations of their expectations in all primary cells.

### Follow-up 2 results — the difference between counts and frequencies

Multiplying counts over paths of different word counts gives each extra aligned word pair a factor N² relative to multiplying token frequencies, where N is the number of tokens in the vocabulary half. To sample the frequency version exactly, multiply each count product by N^(step length−2). The remaining N^(interval length) cancels. The third law retains count weights and prohibits spaces in edits. The table gives exact word means per side and the probability that every optional interior letter differs in the two pairs together.

| Source | EN words 33 / 26 | FI words 33 / 26 | EN all differ | FI all differ |
|---|---:|---:|---:|---:|
| Count product | 14.999 / 12.000 | 11.863 / 9.723 | 2.228×10⁻²⁵ | 1.648×10⁻¹² |
| Frequency product | 5.237 / 5.492 | 3.990 / 3.224 | .38379 | .33366 |
| No space in edits | 12.999 / 10.000 | 9.999 / 8.238 | .58879 | .59256 |

Every reader has unequal ranks on all 19 edited positions. If an edited position is a shared space, its histories must differ there. If a copy then needs equal ranks under unequal histories, that match costs at most 1/82 on that clock. At each clock we only charge once, even if both pairs need a match. Holding the bits fixed keeps different clocks independent. Relaxing to different bit choices on repeated letter occurrences gives a conservative upper bound for **this exact rank pattern**, ignoring the outside count. The two routes to the minimum charge agreed on every mask. See [English](../../results/work/W811/interior_EN.json) and [Finnish](../../results/work/W811/interior_FI.json).

| Reader | EN2 | EN3 | EN4 | FI2 | FI3 | FI4 |
|---|---:|---:|---:|---:|---:|---:|
| D.SD | 1 | .01221 | 2.22e−8 | 1 | .02854 | 8.23e−8 |
| Either U0 | .01220 | .000149 | 3.29e−12 | .01220 | .000348 | 1.22e−11 |
| Either U1 | 0 | 3.03e−5 | .000149 | 0 | 1.46e−6 | .000149 |
| D9.SD | .4717 | 7.01e−5 | 1.81e−6 | .8900 | 5.34e−5 | 2.88e−6 |

These ceilings use raw counts. For D.SD at depth four about 99.9983% EN and 97.7112% FI of the source mass requires at least four distinct chance matches. The frequency ceilings there are .389 and .339. The two-bit U1 zero repeats W794's exact c40 contradiction because the two previous positions c38–39 and current c40 are copies. This is conditional on the schedule. These pattern probabilities do not include selection of the windows.

### Follow-ups 3 and 4 results — timing and the second null

The larger run used 5,444,982 fresh practice sets for training, calibration and own controls. It checked the source against all 128 mask probabilities (largest total variation .00269), both word-count means (within 2.10 standard errors), and both bit probabilities (largest absolute standardized discrepancy 3.50 over 108 checks). The minimum-charge calculation for Q agreed with direct enumeration on 416,525 distinct side masks counted separately by law. A second calculation using frequency tables and calibration tie blocks reproduced every decision. The table gives counts across 36 comparisons per row. Own and NC50 ranges use 2,500 cases per comparison. The cutoff is 2,000/200,000. Q uses the positions in addition to the counts.

| Source and score | Eye flags | Largest p | Own flags | NC50 flags | Matched shuffles flagged on all 36 | Adjusted lower rank |
|---|---:|---:|---:|---:|---:|---:|
| Count M,R | 32 | .021995 | 18–31 | 0–1,934 | 3 | .1938 |
| Count M,R,Q | 36 | .002980 | 17–35 | 2,259–2,499 | 16,980 | 1 |
| Frequency M,R | 32 | .015530 | 22–30 | 2–1,704 | 262 | .2001 |
| Frequency M,R,Q | 36 | .003645 | 21–35 | 2,359–2,500 | 17,357 | 1 |
| No interior space M,R | 34 | .013025 | 16–27 | 1–1,982 | 266 | .1974 |
| No interior space M,R,Q | 36 | .003300 | 23–27 | 2,323–2,500 | 17,787 | 1 |

Under the original count products the two-count depth-four U1 ranks are 2,487 and 4,399 out of 200,000. Conditional on the training draws the corresponding 95% binomial intervals for calibration probabilities are .01195–.01293 and .02135–.02264. **Adding positions resolves the NC50 power problem but also flags most shuffles with the same visible returns.** Among 19,999 such shuffles the number with maximum rank no higher than the eyes was 645 using the two counts and 13,981 using Q for the raw word law. Thus three shuffles cross the .01 threshold on every reading under the two-count law, while many more do at least as well as the actual eye maximum of .021995. Exact shuffle rejection used 896 slots in 15 moving sets, 76,800 whole proposals and 20,094 acceptable ones before truncation. All counts and split checks passed. See [shuffle checks](../../results/work/W811/selection.json) and the [count](../../results/work/W811/scores_word.json), [frequency](../../results/work/W811/scores_freq.json) and [no-space](../../results/work/W811/scores_inside.json) scores.

### Follow-up 5 results — real left windows

Each start requires the terminal space in the second half, with no synthetic end padding. Eligibility is checked against every changed word in the first-half inventory. The start counts include repeats.

| Left base | Exact fills | Endpoints are letters | Eligible starts | Distinct left strings | Also no space inside edits |
|---|---:|---:|---:|---:|---:|
| EN E1 | 13,671 | 5,809 | 1,527 | 1,504 | 516 |
| EN E4 | 13,265 | 2,961 | 255 | 250 | 138 |
| FI E1 | 4,921 | 2,782 | 549 | 523 | 409 |
| FI E4 | 4,647 | 1,461 | 54 | 45 | 8 |

No complete eligible right interval also occurred continuously in these second halves. This is a finite book constraint. The [English](../../results/work/W811/natural_EN.json) two-count eye numerators by depth are (2,2,2,2,2,2), (1,1,46,1,1,46) and (2,2,101,2,2,101). [Finnish](../../results/work/W811/natural_FI.json) gives (1,1,20,1,1,20), (1,1,169,1,1,169) and (2,3,205,3,3,205). Own flags are 3–9/500. Only EN2 U1 on the two decks reaches 400 NC50 flags (432). This source also leaves the question open. H at depth four falls to .000099 and .000273, much nearer the span results than the raw word results.

### Follow-ups 6 and 7 results — keeping histories and avoiding outside pairs

Let G mean the observed equalities and differences of **glyphs** over 47 positions, ignoring their names. Let A mean all 19 edited **letters** differ. F counts outside adjacent matches forced by identical letters and histories at both clocks. Every such pair is a rank match, so F≤R. The table estimates P(H and R≤1). It does not yet require the edits to show up as differences. All five sources used 600,000 texts per language, with a fresh bit per equality component weighted by the original probability of H. The smallest effective contribution in the table was 22.9. The files named joint in the results directory give all 24 batch totals, standard errors and effective counts.

| Source | EN2 | EN3 | EN4 | FI2 | FI3 | FI4 |
|---|---:|---:|---:|---:|---:|---:|
| Count product | 1.514e−6 | 1.838e−5 | 8.794e−5 | 2.763e−6 | 3.145e−5 | 9.369e−5 |
| Frequency product | 1.375e−7 | 5.662e−7 | 9.213e−7 | 1.737e−6 | 3.095e−6 | 3.390e−6 |
| No space in edits | 1.766e−7 | 6.226e−7 | 1.208e−6 | 1.169e−6 | 2.663e−6 | 3.616e−6 |
| Span | 2.584e−7 | 5.189e−7 | 6.346e−7 | 1.392e−6 | 1.510e−6 | 1.311e−6 |
| Continuous left | 5.383e−7 | 1.798e−6 | 2.481e−6 | 2.508e−6 | 5.834e−6 | 6.496e−6 |

At depth four the [English word](../../results/work/W811/joint_word_EN.json) and [Finnish word](../../results/work/W811/joint_word_FI.json) probabilities of H were .004002 and .002924, versus .00009598 and .00013583 for spans. Given H, R≤1 occurred in 2.197 ± .027% and 3.204 ± .039% of the word law, versus .661% and .965% of the span law. The errors here and below are one sampling standard error. Yet P(G given H) on words was only .000587 and .000418. What helps keep H can erase changes that are visible in the puzzle.

Every edit has width at most four and is immediately followed by a copy. At depth four, H therefore equates the bits of every edited letter pair. All histories agree throughout both windows. The injections then give unequal ranks on every edit exactly when A holds. No raw count draw here had A. Its exact mass in Follow-up 2 is positive. For the frequency law the estimate for H, A, G and R≤1 together was (9.12 ± 1.32)e−9 EN and (3.13 ± .49)e−8 FI. Prohibiting interior spaces gave (3.23 ± .34)e−8 and (7.74 ± .65)e−8. The continuous Finnish estimate had only 10.6 effective contributions, addressed separately below.

**Exact bit count per sampled text.** Conditioning on A removes all differences between the raw and no-interior-space count samplers. Their original masses for A still differ. After contracting the edited pairs, each outside pair of identical two-letter strings contributes one condition on the preceding four bit comparisons. If these histories agree, the next histories agree too. Counting bit assignments allowing at most one such match gave the following estimates of P(H, A and F≤1). These bound the corresponding R event from above before sampling error. The last two columns drop starts touching the two word regions or their copied portions, leaving 2,726 adjacent starts.

| Source | EN | FI | EN dropping regions | FI dropping regions |
|---|---:|---:|---:|---:|
| Count product | (3.634 ± .066)e−31 | (6.956 ± .105)e−18 | 8.152e−31 | 1.275e−17 |
| Frequency product | (2.511 ± .046)e−7 | (9.563 ± .168)e−7 | 7.901e−7 | 1.804e−6 |
| No space in edits | (9.606 ± .174)e−7 | (2.501 ± .038)e−6 | 2.155e−6 | 4.584e−6 |

The [count](../../results/work/W811/forced_word_EN.json) and [frequency](../../results/work/W811/forced_freq_FI.json) checks used 576 finite tests and an independent parity calculation on 100 texts per conditional source and language. At most 15 active variables remained. No count hit the cap. The very small first row applies to the H route only.

### Follow-up 8 results — why repetitions matter

The changed letters at c28 and c41 have respectively 536 and 430 possible ordered pairs in English and 346 and 154 in Finnish. Under count weighting the two edits use the same unordered pair with probability .206506 EN and .017659 FI. If repeated they need one bit equality. Otherwise they need two, even when they share one letter. Thus both keep their bits with probability (1 + repeat probability)/4, or .301626 and .254415. The direct simulations across the three weightings were within 1.42 standard errors of this calculation.

At depth four treating every differing position as an independent fair comparison gives H probability .00003736 and .00004246. With a permanent bit per letter the large samples instead give .004008 and .002911, factors of 107 and 69. The frequency weighting gives factors of 15.5 and 39.2. The single-edit probabilities cannot just be multiplied. See [English](../../results/work/W811/repeat_EN.json) and [Finnish](../../results/work/W811/repeat_FI.json).

### Follow-up 9 results — allowing accidental rank agreements

For each of 128 masks in each language, 512 fresh word draws used exact conditional path weights. The program counted all bit assignments for each draw, removing one common flip per connected component. Up to 18 EN and 17 FI free bits remained. Scalar enumeration on five masks per language checked the counts. The table estimates ceilings on the chance of the exact **rank** pattern, allowing any histories. It includes U distinct chance-match clocks at cost 82⁻ᵁ, ignoring G and R. Each row represents a distinct pattern. Both decks share the same pattern for each moving reader.

| Reader | EN2 | EN3 | EN4 | FI2 | FI3 | FI4 |
|---|---:|---:|---:|---:|---:|---:|
| D.SD | .0002093 | 9.669e−7 | 8.691e−13 | .0002561 | 2.039e−6 | 3.790e−12 |
| U0 | 5.454e−6 | 1.324e−8 | 1.123e−15 | 6.188e−6 | 1.847e−8 | 3.059e−15 |
| U1 | 0 | 6.126e−8 | 1.149e−7 | 0 | 4.393e−9 | 6.867e−8 |
| D9.SD | 3.694e−5 | 7.683e−9 | 7.395e−11 | .0001996 | 2.065e−9 | 9.602e−11 |

The U1 zeros are structural under this schedule. For D.SD the contribution to the ceiling from unequal histories on returns is only 7.684e−6 EN and 9.205e−6 FI at depth two but dominates at depth four. Dividing by P(H and G), a lower bound for P(G), gives no useful D.SD bound at depth two. The estimated ratios at depths three and four are .0889 and 3.70e−7 EN, .2611 and 3.10e−6 FI. For D9.SD an unequal rank must nevertheless give the same visible glyph at c25 and c38. With preceding slots a,b there are max(0, |a−b|−1) such ordered unequal rank pairs out of 82 × 81. Exhaustive counting over 6,889 slot pairs verifies the ceiling 1/82 per clock. [English](../../results/work/W811/ceiling_EN.json) and [Finnish](../../results/work/W811/ceiling_FI.json) include this extra cost in SD ratios only.

### Follow-ups 10–12 and 14 results — choosing words with knowledge of the bits

These practice comparisons all use continuous left passages and D.SD at depth four. To get H and A together, every changed letter must change to a different letter with the same bit. Of the eligible E1 and E4 starting offsets, 499/1,527 and 135/255 EN, 384/549 and 8/54 FI even allow all the letter changes before checking bits.

In both languages 26 letters occur in the constraints. Removing one common flip leaves 33,554,432 equiprobable assignments. Exhaustive counting gave two very different answers depending on who chooses the bases.

| Language | Assignments allowing some pair of starts | Probability if starts can be chosen | Probability if starts drawn first |
|---|---:|---:|---:|
| EN | 33,538,696 | .999531 | .00474892 |
| FI | 17,130,880 | .510540 | .00204985 |

The last column counts both compatible starts as a fraction of all start pairs for each assignment, then averages over assignments. The [English](../../results/work/W811/choice_EN.json) and [Finnish](../../results/work/W811/choice_FI.json) checks included 140 small cases and 128 full-size direct checks per language. No fallback was needed.

One million fresh assignments per language gave 999,508 and 511,481 successful choices when the starts could be chosen. The table below **conditions on support**. The first policy chooses a compatible offset on each side. Reweighting each assignment by the product of the two numbers of compatible offsets gives the fixed-start policy. Protected means only compatible words could be chosen. Fresh means independent new fair bits on the very same completed texts, averaging over H by component weights. Here L means R≤1. Juxtaposition means all the events occur together. The final two columns condition on H and G as well as support.

| Language | Starts | Bits | H | HL | HG | HGL | L given HG | L and K≤56 given HG |
|---|---|---|---:|---:|---:|---:|---:|---:|
| EN | Free | Protected | 1 | .12522 | .05050 | .006183 | .12243 | .05844 |
| EN | Fixed | Protected | 1 | .10855 | .05037 | .005332 | .10586 | .04877 |
| EN | Free | Fresh | .00010257 | 6.483e−6 | 5.205e−6 | 3.274e−7 | .06290 | .02687 |
| EN | Fixed | Fresh | .00010321 | 5.922e−6 | 5.235e−6 | 2.998e−7 | .05726 | .02423 |
| FI | Free | Protected | 1 | .20968 | .05060 | .010554 | .20856 | .11166 |
| FI | Fixed | Protected | 1 | .17395 | .05069 | .008872 | .17503 | .08791 |
| FI | Free | Fresh | .00032498 | 3.299e−5 | 1.650e−5 | 1.640e−6 | .09939 | .04924 |
| FI | Fixed | Fresh | .00032492 | 2.828e−5 | 1.649e−5 | 1.407e−6 | .08529 | .04103 |

**Charging for failed choices.** For blind substitutions the exact chance of A is .097106 EN and .054449 FI. Reweighting bases by their chance of A and drawing only all-different substitutes gave 615 and 477 effective contributions for the joint event H, A, G and R≤1. The table restores the full cost of A or of finding a compatible substitution on random starts.

| Language | Ordinary substitutions | Substitutions chosen to keep the bits |
|---|---:|---:|
| EN | (4.269 ± .166)e−9 | (2.532 ± .042)e−5 |
| FI | (4.438 ± .182)e−9 | (1.819 ± .030)e−5 |

Knowing the bits makes this particular route thousands of times more likely under these practice rules. Even with that freedom, most fixed passages offer no legal choice. These numbers include neither a search for different windows nor a requirement to reproduce particular glyph names.

A direct check drew four million pairs per language from the smaller sets supporting A. There were 110,069 EN and 78,553 FI successes, with 567 and 753 also giving G and R≤1. Restoring the start-pair cost gave .004761 and .002035 for support. All four comparisons against the fixed-start calculation were within 2.02 combined standard errors. See the [protected draws](../../results/work/W811/aware_EN.json), [blind replay](../../results/work/W811/rare_natural_FI.json) and [direct check](../../results/work/W811/direct_FI.json) and their language counterparts.

### Follow-ups 13 and 15 results — requiring visible returns as well as ranks

For D.SD with raw counts the marked-clock calculation integrates over accidental agreements and requires F≤1. One marked clock can serve both pairs. A mark merely permits a coincidence. The estimate still counts some impossible configurations. Each language used 100 small checks, direct checks on 100 draws per depth, and 400,000 fresh texts. No count hit the cap. Omitting F reproduced the rank ceilings of Follow-up 9 within 2.00 combined standard errors. The direct simulations of the no-coincidence part with F≤1 had fewer than 20 effective contributions each. Those comparisons remain unresolved.

| Law | Ceiling estimate for ranks with R≤1 | Effective contributions | Divided by P(H and G) |
|---|---:|---:|---:|
| EN2 | (6.840 ± .667)e−8 | 84 | .000912 |
| EN3 | (1.242 ± .058)e−8 | 517 | .001142 |
| FI2 | (3.273 ± .197)e−7 | 342 | .010412 |
| FI3 | (5.523 ± .303)e−8 | 329 | .007071 |

The last column ignores the cost of showing the correct visible returns in the numerator. To tighten it, first fix all within-clock equality patterns, so the outside count is fixed. Each clock can still rename its ranks independently and uniformly. At a selected edit ending, two unequal ranks must give different cards and the next equal ranks must give the same card. The maximum over previous slots is exactly **360,882 / 544,644 = 163/246**, achieved at (0,0) and (82,82). Direct deletion and counting positions on each side of the next rank gave identical counts everywhere. Small decks of sizes 3 through 12 agreed by exhaustive enumeration too.

Because this maximum holds whatever the earlier slots were, it multiplies across the five disjoint D.SD endings, giving a factor .127721. D9.SD uses four endings together with its two separate 1/82 factors. The [resulting estimates](../../results/work/W811/ending.json) bound the exact rank pattern with R no higher than observed, given G. They use F only for D.SD at depths two and three. The other numerators drop the outside constraint entirely. These ratios have sampling error. They supply neither confidence limits nor calibrated tests.

| Reader | EN2 | EN3 | EN4 | FI2 | FI3 | FI4 |
|---|---:|---:|---:|---:|---:|---:|
| D.SD | .0001165 | .0001458 | 4.729e−8 | .001330 | .0009031 | 3.959e−7 |
| D9.SD | 1.412e−5 | 2.024e−8 | 9.031e−10 | .0001820 | 7.578e−9 | 2.252e−9 |

For comparison, 1,161 of the 19,999 visible-return shuffles had exactly the D.SD rank pattern and 1,031 also had R≤1. For D9.SD the counts were 235 and 159 with R=0 for the latter. These shuffles condition on additional visible information and do not sample the word law. The exact patterns were already known.

### Follow-up 16 results — the space before the windows

Forcing the c16 space increased mean R by .358, .202 and .111 EN and .392, .198 and .119 FI at depths two through four. It changed R in 2,465, 1,707 and 1,172 of 20,499 EN pairs and 2,229, 1,425 and 1,072 FI pairs. The effect stayed within the predicted clocks. M never changed. With no c16 intervention, 32/36 span comparisons reached the eye threshold and the best NC50 count was 395/500. Neither interpretation of the span baseline passes all controls. See [EN](../../results/work/W811/boundary_EN.json) and [FI](../../results/work/W811/boundary_FI.json).

### Follow-ups 12 and 17 results — checking the English no-space estimates

The reverse word sampler gave P(H) = .00009809, between the original .00009777 and .00009860. With and without conditioning on A first it gave P(H and A) = .000054118 and .000054123 after weighting, versus .000053702 in the initial joint sample. The largest difference was for H, A and R≤1, at 3.96 combined batch standard errors. When G was also required, the all-different replay agreed within .03 standard errors.

The [paired replay](../../results/work/W811/paired_study.json) reproduced all 24 original batches exactly. On the same texts and bit assignments the panel-order and whole-clock methods estimated (5.736 ± .135)e−7 and (6.059 ± .185)e−7 for H, A and R≤1. The paired difference was 2.51 standard errors. A [fresh forward sample](../../results/work/W811/paired_replicate.json) gave (6.121 ± .156)e−7 and (6.235 ± .135)e−7, a difference of .89 paired standard errors. All four weighted mean R checks were within 1.94 standard errors of the independent conditional calculation. No discrepancy reached the specified threshold of five combined standard errors. The original variation remains in the receipts and no estimate was substituted into the fixed decision.

### Follow-up 18 results — full edit replacements

A four-letter edit can contain a space after the first or second letter. For each such split, the space separates the prefix and suffix choices. Their supports multiply. A whole sequence of word pairs can occur with either split, so the count subtracts their intersection. The substrings themselves reveal the space location and have disjoint support across splits. The table counts complete sequences of one or two ordered word pairs and distinct pairs of strings within just the edit. The remaining columns refer to these strings. Effective count is the reciprocal of the probability of drawing the same ordered pair twice.

| Edit | Word sequences | String pairs | Seen | Effective | Top ten % from weights | Top ten % sampled |
|---|---:|---:|---:|---:|---:|---:|
| EN E1 c25 | 71,749,574 | 9,784,558 | 12,704 | 1,139.24 | 4.09 | 4.27 |
| EN E1 c33 | 86,914,352 | 9,938,502 | 12,998 | 1,224.00 | 3.89 | 4.04 |
| EN E4 c21 | 44,735,336 | 9,101,876 | 11,708 | 1,045.21 | 4.27 | 4.29 |
| EN E4 c28 | 8,154 | 536 | 178 | 9.68 | 87.12 | 87.12 |
| EN E4 c32 | 171,894,708 | 399,796 | 2,600 | 93.80 | 21.58 | 21.47 |
| EN E4 c36 | 163,352 | 24,498 | 1,106 | 48.31 | 36.93 | 36.98 |
| EN E4 c41 | 2,244 | 430 | 167 | 9.68 | 87.12 | 86.87 |
| FI E1 c25 | 62,655,484 | 3,807,402 | 19,949 | 2,606.35 | 2.84 | 2.94 |
| FI E1 c33 | 82,761,690 | 3,988,562 | 19,553 | 1,559.87 | 5.32 | 5.44 |
| FI E4 c21 | 42,620,794 | 3,492,070 | 9,322 | 354.24 | 12.14 | 12.19 |
| FI E4 c28 | 23,100 | 346 | 201 | 6.60 | 77.24 | 77.07 |
| FI E4 c32 | 150,944,930 | 219,840 | 2,426 | 92.71 | 26.91 | 26.82 |
| FI E4 c36 | 295,708 | 23,888 | 2,261 | 66.83 | 30.07 | 29.90 |
| FI E4 c41 | 6,394 | 154 | 110 | 24.59 | 54.44 | 54.57 |

At Finnish c28, 23,100 legal ordered word pairs reduce to only 346 different letter pairs and a concentration equivalent to 6.60 equally likely choices. At English c32 the split matters in the other direction. The final word pair has an effective count of about 9.7, but the complete replacement has an effective count of 93.80. Independent enumeration agreed on 56 supported small spelling cases. Replaying all primary word draws reproduced all saved endpoint summaries. Sampled collision rates were within 1.46% relative of the weighted values and the top-ten shares within .25 percentage points across the 14 rows. See [EN](../../results/work/W811/replacements_EN.json) and [FI](../../results/work/W811/replacements_FI.json).

## Limits

The fixed screen needed **all 36** word comparisons to pass. Four missed the eye cutoff and all 36 fell short on NC50. Passing the own-source control alone does not establish that the test can distinguish these rules. The two decks and three depths reuse information. The figures 32/36 and 0/36 count dependent comparisons. The larger checks and the position score are separate diagnostics. The six adjusted shuffle comparisons gave no independent lead. The smallest adjusted lower rank was .1938.

Whole words here come from two specific normalized books. The requested count products strongly reward packing in short words. Even the continuous-left check does not require the replacements to make sense in context. The reader, tree, space convention, clock resets, seven spans and outside mask are all assumptions. The two-bit U1 contradiction needs that exact schedule. The other probability bounds apply only to the stated practice events. Neither small event probabilities nor zero observed events rule out the general reader family.

All nine messages and the return windows were already exposed. No unknown key was fitted, no recovery gate was run and no text was selected for reading. Whether the eyes use word substitutions or these readers remains UNKNOWN. More draws from these same laws cannot repair the fixed control failure or tell us how plausible the replacements are as language. That would require a separately defined source of contextual substitutions.

## Next

One possible follow-up would use an independent pair of books per language and require replacement words attested with the same neighboring words. Count support before any simulation and leave empty cases untested. Budget 60–90 minutes for the inventories and a matched practice comparison.

WORK_SUMMARY id=W811 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=59
