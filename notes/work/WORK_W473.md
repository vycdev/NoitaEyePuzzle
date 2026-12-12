# W473 — Decide whether the two opening signs have reserved uses (Codex worker, GPT-6, 2026-12-12 00:09:48–00:25:48 UTC)

## Result

After the shared 66,5 opening, 66 occurs 14 more times and 5 occurs 17 more times. Neither sign is reserved for that opening.
None of the 82 possible partners for either sign alternates from the first draw. Even arbitrary fixed draw orders shared across panels fail.
The right flanks show no unusual scarcity across the seven primary scores (p = .236). Weaker partner effects disappear when the shared heads are preserved.
The pair itself never recurs. A special use for that combination remains possible, and the counts cannot establish a drawing habit.

## Test as fixed before running

Fixed 2026-12-12 00:10:14 UTC. Use Batch 23 E, A and N. Read both derived carriers via scripts/corpus.py and W452's verification (also its exact raw ngraham CSV cross-check), then the union of both sides of the 18 atlas intervals. Drop only the separate c0, retain body 66,5. Use numeric values, zero-based body clocks and natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. W452 already reports interior 66 including a copied return at 11 and tests successor behavior and fork transfer. SYNTHESIS_opening C1 and I2305-1, GATHER_2292 I2292-1/2/4/6 motivate this comparison. I2292-4's inference from counts is struck. Targeted ledger/map checks found related filtered-pair transfer and W470 specifies seven free-phase pairs on later cells. Here the untested joint prediction fixes both signs and starts at their openings. All nine panels have been exposed.

1. Tabulate hits and opportunities in [0,2), [2,24), later covered and later uncovered. Record first contradictions in panel then clock order, including beyond the longest prefix shared with any other panel (maximal literal head). A single occurrence at clock ≥2 refutes strict reservation of that sign. Show c0 and first outside cell, last inside cell and all nested pairwise longest common prefix endpoints. No body cell precedes clock 0.
2. For each of 66 and 5 try all 82 other glyphs. In every panel retain exactly the two glyphs and demand opener first then strict alternation, either ending allowed. Record first failure for each candidate. Require partner on ≥3 panels and four distinct signs for joint survival. Count both individual supported survivor sets and their disjoint product (81×80 possible assignments), without rephasing or dropping occurrences. Replay with every projected prefix difference constrained to {0,1}. Zero is an exact impossibility for the corresponding convention even if null counts are zero too.
3. Recompute maximal heads and full partner search in 999 N packets fixing only 66,5, uniform shuffles per panel rejecting all doubles including joins. Use Python Random seeded by big-endian SHA-256 of W473|arm|case (zero-based cases), natural order. One family of seven one-sided scores. Use the three counts above and, at the nine first outside cells, counts of panel singletons and pooled singletons plus negative sums of panel and pooled frequencies (lower frequency means scarcer). c0 is fixed and only descriptive. Standardize symmetrically over all 1,000 packets using population SD, constant columns contribute zero. Compare maximum z with all maxima including ties and observed, also report adjusted component ranks. Require positive excess and family p≤.05 for enrichment, joint survival for a partner lead. No other primary family. N fixes recurrence totals, hence cannot test overall depletion. Report observed counts without inferring the drawing habit.
4. Use 256 paired same-length packets with two distinct randomly assigned partners, four separated occurrences per token per panel including the opening, other cells random from remaining labels without doubles. Expand by exact balanced alternation or independent 90:10 opener bias after the fixed opening. Also shuffle the remaining balanced draws per token to distinguish order from counts. Require all true alternating pairs recovered, ≤5% joint detections in either negative arm and independent replay agreement. Failure leaves affected claims unclear. Check literal header absence and inserted returns, boundary endpoints and prefix equivalence on tiny cases. No plaintext or key recovery.

### Follow-up 1 — fix the literal opening tree

Fixed 2026-12-12 00:11:58 UTC after the primary result. N has 8,159/8,991 maximal heads of length two. To test flank scarcity at the observed boundaries, fix each panel through its last shared cell, require unchanged pairwise prefix lengths (including distinct successors of terminal siblings and avoidance of continuing branches), and condition on the complete panel histograms and no doubles. Use the same four flank scores. Compute exact marginal and maximum standardized upper tails with ties under uniform legal suffix permutations by counting first-label completions via inclusion-exclusion, then combining sibling groups. Constant scores contribute zero. Verify on all small multisets of three signs through length eight by enumeration, and by direct rejection sampling of 9,999 packets (arm tree), replaying head selection and partner search. Require agreement of exact and sampled maximum tails within .025 and no changed heads. Use a known scarce-flank control by conditioning the joint law on all nine successors being local singletons, if possible, and report sensitivity to selecting only three (the E1/W1/E2 trio). This diagnostic can corroborate a primary flank lead at .05, never rescue one.

### Follow-up 2 — shortest contradictions and larger rotations

Fixed 2026-12-12 00:13:02 UTC. Separate inevitable count failures from order failures. For each opener filter totals by the necessary per-panel condition 0 ≤ opener count − partner count ≤ 1 and compare with the all-prefix result. Find smallest subsets of panels killing all candidates, ignoring the support floor. More generally, between consecutive uses of a fixed sign in one panel, a deterministic cycle visiting each of its distinct glyphs once per turn must emit each other member exactly once. Intersect the sets of labels appearing exactly once in each such open interval, also testing the weaker condition of appearing at least once. Find a smallest empty-intersection certificate (tie by panel/clock interval order), independently replay via raw slices and prefix counts, and test with planted cycles of lengths 2 through 10 and a missed mandatory draw. A zero intersection excludes every such cycle of length ≥2 even allowing free starting phases and arbitrary incomplete ends. It does not exclude arbitrary repetitions in a schedule or changing pools. If the intersection survives, report the necessary constraint only. No statistical lead from this extension.

### Follow-up 3 — may the second draw come from a pool?

Fixed 2026-12-12 00:14:11 UTC after the gap certificates. Test the direct relaxation in which each opener alternates with any member of a fixed nonempty set of other glyphs. Every occurrence of a member is compulsory, with one collectively between consecutive uses and at most one after the last in each panel. No upper bound on pool size apart from inventory. Exclude both opening signs from either pool for the joint model. Demand disjoint pools and at least three panels represented per pool. Count even the unsupported solutions separately. Use two complete enumerators, one by constrained gap filling including optional tail-only additions, the other by per-panel total bounds then literal projection. Test agreement on E and 999 N (same draws), all nonempty subsets of tiny inventories as an oracle, plus 64 positive packets cycling the partner among 2–4 alternatives per opener. A missing planted pool or disagreement voids the extension. Zero excludes that relaxation. Tabulate N counts as context only, no extra significance test.

### Follow-up 4 — test depletion with variable opening identities

Fixed 2026-12-12 00:15:21 UTC. The primary null fixes all count contradictions. As a sensitivity analysis, hold every glyph from clock 2 on fixed and replace the common leading pair by every ordered pair of distinct inventory signs consistent with no doubles at the outside and inside seams (including the fixed external c0). This preserves the complete copy geometry from 2 onward and the opening fork lengths, but assumes a uniformly assigned common pair given those seams. It changes total sign frequencies and any atlas pattern involving the replaced cells. Also run the same census ignoring c0, since it is external. For each sign measure total count and panel breadth on [2,end), [24,end) and uncovered [24,end). Include early [2,24) counts separately. Test both low and high extremes because the hypotheses mention depletion and frequent reuse. For the pair itself count later adjacent copies with start ≥2 and give the first if present. Test both tails of that count too. Use maximum absolute standardized deviation over these 15 columns, constant columns zero, inclusive exact fraction. Independently rebuild by location lists and ordered bigram counts. Verify sensitivity with a synthetic pair absent from all tails and one added literal recurrence. Require both references ≤.05 for a descriptive anomaly, with no change to the primary verdict. This is a label-exchangeability comparison, not a model of letter frequencies.

### Follow-up 5 — could a few departures hide rotation?

Fixed 2026-12-12 00:16:24 UTC. Keep the two opening draws, all projected sites, disjointness and ≥3 partner panels. Quantify two deterministic departures. A stalled rotation repeats the preceding projected glyph instead of changing, then resumes from that glyph. Its cost is the number of equal projected transitions. A wrong output leaves the hidden turn count intact. Its cost is Hamming distance to the fixed alternating string. For each law minimize the sum of both costs over every eligible ordered partner assignment. Report minimum, ties and per-sign costs, and the unavoidable floor from per-panel counts ignoring internal order. Check costs independently from run counts and even/odd occupancy. Repeat selection on 999 N and 999 shuffles preserving the exact tree (first 999 of Follow-up 1). Use lower inclusive plus-one tails, Holm across two costs within each reference and require both references to pass at .05 to call a sensitivity lead. No upgrade of primary verdict.

Calibrate in 64 fresh packets at the actual per-panel opener multiplicities. Use randomly chosen partners, a token for each opener and its partner with 2n−1 occurrences for n observed opener draws in that panel (minimum partner count). Choose nonadjacent token sites after the opening uniformly by compressed indices, randomly assign the token multiset and fill with no-double other signs. Compare alternating, swapping one randomly chosen adjacent pair of post-opening draws of each token across the packet (one swap per token), and randomly permuting each token's post-opening draws per panel, all with identical counts. Use 99 fresh N per packet shared by all three arms since counts agree, with the same Holm rule. Require correct zero cost in every alternating case. Report sensitivity, true pair among minimizers and false flags without extrapolating to Eye power. No fits to plaintext.

### Follow-up 6 — isolate the opening-order effect

Fixed 2026-12-12 00:17:49 UTC after the departure tests. The N advantage did not persist with the literal heads fixed. For example, 66,29 alternate over four shared sites at 0,6,11,20 in E1/W1/E2. To separate order from membership, condition on all pairwise prefix lengths and the multiset of each shared branch segment. Keep 66,5. Partition each shared path from 2 to its maximal depth at all of that panel's prefix splits. Permute each segment once, shared within its entire cohort, independently shuffle single-panel suffixes, and reject on any changed split or double. Use factored rejection for within-segment and within-tail doubles. Also try retaining atlas-core cells in tails, and a head-only version freezing the complete tails. Repeat both departure minima with full selection over 1,999 packets per arm (branch, branchA, branchH). Replay split lengths, inventories and no doubles on every packet. Report lower tails with Holm over six diagnostics. Use these to localize any dependence on order, with no change to the requirement that both original references pass. Check that the exact partner count remains zero by the count obstruction.

### Follow-up 7 — arbitrary shared reset order

Fixed 2026-12-12 00:17:49 UTC. Allow a deterministic stream of draws of any period or none, restarted identically for each panel. Repeated signs are legal. For any proposed second glyph b distinct from the opening a, projection onto a,b alone must consist of prefixes of a single common word beginning a,b. Test every other glyph (including the other opening separately), recording support ≥3 and disjointness. Replay via a character-by-character trie and pairwise prefix comparisons. Plant 128 arbitrary schedules and inconsistent second draws. Failure for every disjoint choice rules out even larger fixed schedules starting with a different second sign, since erasing all other members preserves prefix comparability. Do not infer this for randomized schedules.

### Follow-up 8 — biased deterministic starts and one-time handoff

Fixed 2026-12-12 00:19:24 UTC. Only two labels per opener survive just the first change in Follow-up 7, and all four fail later. Remove the assumption that the first two draws differ. Prefix comparability alone is then necessary for every member, with a first in all panels, even with arbitrarily many repeats of a before b. Test all 82 projections again via the trie and direct prefixes, retaining first-a and checking controls with 2–5 initial repeats. A zero set excludes arbitrary deterministic reset schedules with any other observed sign under the compulsory-use assumption. If survivors exist, report them and their panel support, and distinguish supported from unrestricted.

Separately stop the original law after the first handoff. Require a second distinct glyph before every second use of its opener, allow repeats of that glyph and leave later uses unconstrained. Enumerate disjoint supported assignments, compare their count with 999 N, tree and branchA packets each (reuse draws, reselection in each). Use the same assignment count also requiring exactly one partner in each first gap, with at most one if the opener never returns. Compare both by upper tails, Holm within each reference, require all three references ≤.05 for descriptive enrichment. Confirm by direct first indices and first-gap counts, and on 64 of the alternating plants. This test is exploratory after seeing first-draw survivors.

### Follow-up 9 — compact proof and independent audit

Fixed 2026-12-12 00:20:55 UTC. For the arbitrary schedule obstruction, minimize the number of panels witnessing conflicting projected orders simultaneously for every candidate (tie by natural order). Prove each conflict using the relative order of a numbered occurrence of a and a numbered occurrence of b seen in both panels. Compare this formulation with the trie, allowing either sign first in the order check. Count the number of single-panel deletions still giving the obstruction. Independently decode CSV base-5 digits, reproduce N with a separate shuffle/reject loop and recompute maximal heads by sorted neighboring words. Re-evaluate the seven-column maximum tail with exact rational comparison of signed squared z values. Check that the observed weak handoff is logically forced by the literal prefixes alone.

Audit correction at 2026-12-12 00:21:43 UTC. The proposed sufficient certificate using two numbered occurrences both physically present in both rows missed 66 with 55/58 and 5 with 27. For example E1 emits its second 66 without a 55, whereas W2 emits 55 before that second 66. A missing occurrence is ordered after every observed occurrence in any continuation. Include those inequalities, never compare two missing occurrences in one row. Retain the original subset criterion and prefix rule, and report the incomplete check separately.

### Follow-up 10 — boundary signs used on several panels

Fixed 2026-12-12 00:22:19 UTC. I2292-2 also predicts a small repeated set of mutes at the head boundary. Pooled singleton scarcity misses a glyph used repeatedly but only at boundaries. Check the right boundary of each maximal head and c0, keeping frames external. One common right glyph is impossible by construction for siblings that split at the same depth. Instead count (1) equal pairs of right flanks across distinct terminal sibling groups, (2) right slots bearing any of the nine c0 labels, (3) right slots with no other occurrences outside those nine right slots across all bodies, (4) negative summed counts outside those slots, counting each right slot's label in the rest of the bodies. Also tabulate c0-only confinement without a p-value. Use 1,999 fresh tree-preserving nulls, arm mute, plus a matched reference holding atlas-core cells fixed, arm muteA. Use the same symmetric maximum standardized excess rule within each and require both ≤.05 to describe unusual concentration. Validate identity and confinement on a tiny repeated-boundary example. For a sensitivity check, generate 128 additional tree packets (mutePlant), replace their right slots by a common set of three new glyphs used nowhere else, uniformly permuted without replacement per sibling group. Freeze counts on each planted packet and resample 99 tree shuffles per plant (arm muteRef followed by decimal plant index). Report flag rate using the same four-score maximum. This assesses power for strong boundary restriction only. No new primary claim.

## What was run

From the repository root, using Python 3.9.6 and the standard library, run the following in order. The scripts use W452's screen and replay readers, with no W452 output writes. All result files below are relative to [results/work/W473](../../results/work/W473/). Every seeded draw starts a separate Python Random with the unsigned big-endian digest described above, then consumes panels in natural order. The Batch 23 seed rule is more specific than the queue's general seed default.

```sh
for name in header tree certificates pools depletion departures branches schedule handoff audit mutes
do
    python3 -B "scripts/work/W473/$name.py" || exit 1
done
```

| Script stem | Main work and arm names | Receipt | Seconds |
|---|---|---|---:|
| header | E and 999 N, 256 paired triples (plants), 2,046 binary projections | primary.json, scores.json | 10.91 |
| tree | Exact first-label counts and 9,999 tree packets | tree.json | 142.19 |
| certificates | Totals, gaps, 108 paired phase controls | certificates.json | 0.30 |
| pools | All sizes, 999 N, 128 tiny and 64 pool controls | pools.json | 27.11 |
| depletion | Two assignment frames, absent and added controls | depletion.json | 2.06 |
| departures | 999 N and 999 tree, 64 sparse cases × 99 shuffles (sparseN with case index appended) | departures.json | 97.24 |
| branches | 1,999 each branch, branchA, branchH | branch.json | 61.29 |
| schedule | Two sets of 82 projections, 128 schedule controls | schedule.json | 0.18 |
| handoff | 999 each N, tree and branchA, 64 paired checks | handoff.json | 25.14 |
| audit | Independent carrier and 999 shuffles, all panel subsets | audit.json | 6.41 |
| mutes | 1,999 each mute and muteA, 128 mutePlant cases × 99 shuffles | mutes.json | 84.85 |

All 164 corrected numbered-occurrence witnesses and the two panel tables were verified against the carriers. Twelve JSON receipts total 128,515 bytes. Runtimes are elapsed seconds per successful script, some overlapping. The first tree run overflowed converting a huge intermediate variance to floating point. Dividing by the squared total in one step fixed the scale before tail calculation. An additional rational comparison checks the order of every standardized value. The audit initially compared covered-then-uncovered positions unsorted against physical order. Sorting the union by clock fixed that check. No score, sampling rule or cutoff changed.

## Results

### Both signs recur, even outside the maximal heads and the atlas

Each panel starts with 66 at 0 and 5 at 1. In the table, every later entry is a **clock**, with a dash for no hits. C and U mean covered and uncovered from 24 onward. The opportunity counts are shown as early / C / U. The opening contributes two more cells per row.

| Panel | Opportunities | 66 early | 66 C | 66 U | 5 early | 5 C | 5 U |
|---|---|---|---|---|---|---|---|
| E1 | 22 / 25 / 49 | 11 | – | – | – | 64 | 51 |
| W1 | 22 / 55 / 23 | 11 | – | – | – | – | – |
| E2 | 22 / 60 / 33 | 11 | 71 | 29 | – | 91 | 96 |
| W2 | 22 / 0 / 77 | – | – | 64 | – | – | 45 |
| E3 | 22 / 28 / 84 | – | 78 | – | – | – | 106 |
| W3 | 22 / 0 / 99 | – | – | 109 | – | – | 78,89 |
| E4 | 22 / 51 / 43 | – | – | 112 | 18 | – | 48 |
| W4 | 22 / 76 / 19 | – | 46,75,79 | 32 | 18 | 71,97 | – |
| E5 | 22 / 68 / 21 | – | – | 104 | 18 | 35,71,99 | – |
| **Hits** | **198 / 363 / 448** | **3** | **5** | **6** | **3** | **7** | **7** |

E1 alone contradicts both reservations at clocks 11 and 51. The earliest by clock for 5 is 18 on E4/W4/E5. Discounting each panel's entire literal head, the first counterexamples in panel order are E2 at 29 for 66 and E1 at 51 for 5, both uncovered. The 14 and 17 later uses span nine and eight panels respectively. Later uses of 5 therefore also contradict confinement to E3/W2/W3. The adjacent two-glyph string itself never returns.

### Maximal literal heads and flanks

Each listed split is the length of a prefix shared with at least one other panel. The maximum is the clock of the first outside glyph. The frame c0 is the only left neighbor, external to the body. The last two columns count the right glyph over its whole panel and over all bodies. The receipt gives the same detail at every nested split and both body frequencies for c0.

| Panel | c0 | Splits | Last inside → first outside | Local | Pooled |
|---|---:|---|---|---:|---:|
| E1 | 50 | 2,24 | 1 → 80 | 2 | 14 |
| W1 | 80 | 2,24 | 1 → 29 | 3 | 14 |
| E2 | 36 | 2,24 | 1 → 69 | 1 | 9 |
| W2 | 76 | 2,5 | 54 → 69 | 1 | 9 |
| E3 | 63 | 2,5,9 | 40 → 78 | 3 | 13 |
| W3 | 34 | 2,5 | 54 → 23 | 1 | 10 |
| E4 | 27 | 2,5,9,20 | 47 → 77 | 3 | 9 |
| W4 | 77 | 2,5,9,20 | 47 → 60 | 3 | 23 |
| E5 | 33 | 2,5,9,20 | 47 → 33 | 2 | 7 |

### Exact alternation

Of 82 possible partners per sign, only glyph 27 appears on fewer than three panels. The two selected partners must differ and avoid both opening signs, leaving 80 × 79 = 6,320 eligible ordered assignments from 6,480 before the support cut. **No partner passes even singly, before filtering support.** In primary.json the two entries for each candidate give panel support and the first contradiction as panel, clock, required glyph, observed glyph. For example, 66 paired with 5 projects to a sequence that begins 66,5,66,5,5 and fails at E1 clock 64. The reverse requires 5 first and fails at E1 clock 0. For 72 of 82 partners of 66 the first failure is at E1 clock 11. For 49 partners of 5 it is at E1 clock 51.

Each projected prefix must have opener count equal to partner count or larger by one. This independently reproduced every verdict and first failure, including controls. All 256 balanced rotation plants recovered both true partners. One plant allowed another disjoint assignment too. Neither the 90:10 draws nor the shuffled balanced draws produced any joint assignment in 256 packets each. The balanced negative preserves all counts. No alternating plant was credited for a unique solution merely because its true pair survived.

### Primary N comparison

| Score | Eye | Mean including Eye | z | Inclusive upper | Maximum-adjusted |
|---|---:|---:|---:|---:|---:|
| Supported partners of 66 | 0 | 0 | 0 | 1 | 1 |
| Supported partners of 5 | 0 | 0 | 0 | 1 | 1 |
| Disjoint assignments | 0 | 0 | 0 | 1 | 1 |
| Local singletons | 3 | 2.200 | 0.603 | .389 | .542 |
| Pooled singletons | 0 | 0 | 0 | 1 | 1 |
| Negative local sum | −19 | −20.838 | 0.563 | .369 | .594 |
| Negative pooled sum | −108 | −124.178 | 1.272 | .097 | .236 |

The maximum has inclusive rank **236/1,000**. N preserves the per-panel impossibility below, so zero partners in every shuffle is expected. Independent base-5 CSV reconstruction, nearest neighbors in sorted word order, a second rejection sampler and exact signed-square ranks reproduced all 1,000 score rows and the tail.

### Follow-up findings

**1. Exact flank distribution.** For a label of multiplicity m choose b blocks with inclusion-exclusion weight (−1)^(m−b) times binomial(m−1,b−1), gluing adjacent occurrences in label order. Reserve one block of the proposed first label at the start, then interleave the other blocks by binomial convolution. Remove illegal seams and continuing-branch labels. Multiply completion counts for distinct sibling assignments and convolve the four groups E1/W1/E2, W2/W3, E3 and E4/W4/E5. All 656 small cases agreed with enumeration. The exact law has 20,061 score triples with the global singleton count fixed at zero. Its largest z is 1.052 for pooled scarcity, with tail **.301306**, independently .2954 by rejection (2,953 hits, 9,999 draws from 11,541 proposals). The integer-weight rank audit took 49.39 additional seconds. The .05 cutoff flags 4.99% of this exact law, 48.09% when only the first trio is forced to have local singleton flanks and 100% with all nine forced. There were zero partner survivors in the draws.

**2. Counting and gap witnesses.** W4 contains five copies of 66. Only 5,21,54 have the required four or five copies. None meets E4's requirement of one or two. E5 contains five copies of 5. Only 34,54 have four or five copies and neither meets E1's requirement of two or three. With order retained, W4 alone rules out every strict partner of 66 and E5 alone does so for 5.

Even a fixed sign required **at least once** between consecutive uses fails. In each row below, the two open intervals have disjoint glyph sets. Endpoints are consecutive uses of the named sign.

| Sign | First gap and distinct interior glyphs | Second gap and distinct interior glyphs |
|---|---|---|
| 66 | E1 (0,11) · 5,13,24,29,42,48,61,62,70,75 | W4 (32,46) · 0,14,17,18,25,27,39,43,65,74,78,81 |
| 5 | E2 (91,96) · 3,8,26,78 | W3 (78,89) · 9,11,13,21,25,37,38,40,55,64 |

Hence no fixed cycle containing each member once can include either sign and another glyph, even with separate phases. Removing one required draw from each of 108 planted cycles eliminated that member from the intersection as expected.

**3. Interchangeable second draws.** For 66 there are two nonempty pools satisfying all per-panel totals, for 5 just one. None survives order, even without the support floor. Every N packet has the same result. The gap algorithm assigns one bit per interval following an opener, rejects repeated use within a bit and covers all nonfinal bits exactly. The panel-count enumerator instead tests literal projections of all feasible subsets. Both agree with 128 tiny complete enumerations and recover all 64 planted pool pairs.

**4. Depletion.** Against 5,922 ordered assignments respecting both seams, the mean later counts are 12.50 and 12.00 versus 14 and 17 observed. The strongest absolute deviation is the uncovered breadth of 66, six panels versus 3.85. The family rank is 3,846/5,922, or 4,545/6,642 ignoring c0. Later adjacent copies of the pair average only .15. The planted absence and single added pair were counted correctly and both packets flagged under both references. The Eye counts give no depletion evidence under this reference.

**5–6. Allowing occasional errors.** The best joint choice for stalls is (29,8), with 5 + 8 = 13 stalls. For wrong outputs it ties (29,36) at 12. The count-only lower bound for each law is three, achieved ignoring order by (57,54). These are minima over glyph projections, with every occurrence retained. No actual model was used to generate text.

| Reference | Stalls | Wrong outputs | Holm adjusted, same order |
|---|---:|---:|---|
| N | .009 | .036 | .018, .036 |
| Fixed literal heads | .293 | .312 | .586, .586 |
| Permute shared segments and tails | .219 | .1915 | 1, 1 |
| Same, preserving atlas | .416 | .210 | 1, 1 |
| Permute shared segments only | .675 | .329 | 1, 1 |

The first two rows each adjust two scores, the last three adjust six together. Keeping branch memberships and glyph inventories removes the apparent advantage even when order varies. On 64 sparse controls the N test flagged all exact rotations, all one-swap-per-token variants and one balanced random packet. Both costs placed the true partners among minimizers in all exact and swapped cases. Neither experiment licenses interpreting an N-only difference as a habit.

**7–9. Common reset schedules and first use.** With different first and second signs, 80 candidates per opener fail the initial order. The remaining projections split later. For 66 the two candidates are 5 and 75, for 5 they are 49 and 75. All 128 common schedules passed and both injected errors per schedule failed.

Even permitting initial repeats leaves **zero** prefix-compatible other glyphs for each opener. A shared deterministic sequence over a larger pool would still give comparable prefixes when reduced to the opener and any one member. The smallest simultaneous witnesses use four panels each. For 66 they are E1/E2/W4/E5 (seven tied subsets), for 5 E1/W2/E3/W4 (five tied subsets). The order proof survives deleting any single panel for 66 and any except W2 for 5. In audit.json each proof row gives the two panels, one-based occurrence numbers of opener and candidate, then both zero-based clock pairs. A null clock comes after all observed cells in any continuation. The two rows reverse the order of the numbered events. The trie, literal comparisons and corrected order witnesses agree.

If only the first return needs a partner at least once, (75,49) survives alone. The E1/W1/E2 head already contains 75 at 5 before 66 at 11 and 49 at 22 before any further 5. Every other head has 49 at 2 and 75 at 3 before either returns. This forces the result for all fixed-head draws. The raw upper tails for N, tree and branchA are .005, 1 and .678, adjusted .010, 1 and 1. Exactly one partner in each first gap leaves zero assignments (all tails 1). The 64 planted handoffs and repeated-start checks passed.

**10. Reused flanks.** Only E2/W2 share a right label (69). Three right slots use a label from the c0 set (80,77,33). No right sign is confined to the boundary, and their off-boundary frequencies sum to 97 with multiplicities. All nine c0 labels occur somewhere in the bodies. The four-score maximum gives .0845 with the tree preserved and .1095 with the atlas also fixed. All 128 deliberately boundary-only controls flagged, and the tiny repeated-label check passed.

## Limits

These deterministic exclusions require compulsory sign use, known panel boundaries and the specified resets or rotation law. They leave open a special meaning for the pair as a unit, glyphs shared by multiple roles, random draws, interrupted schedules and varying tables. The counts do not identify a plaintext letter or a clerk's habit. The nulls make different exchangeability assumptions. The exploratory comparisons are dependent and do not provide independent validation. No plaintext was generated or selected, no fitted Eye recovery or gate ran, and no search was capped.

## Next

Close this item. Both unrestricted partner scans, all deterministic common reset orders and the interchangeable second-draw relaxation have finite contradictions. The remaining apparent differences depend on breaking the known heads. Further variations of these counts would reuse the same returns. A stochastic source or outside evidence about glyph roles would require a new prediction.

WORK_SUMMARY id=W473 verdict=NOTHING readable=no gate=none eye_data=yes minutes=16
