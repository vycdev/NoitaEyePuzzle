# W247 — Measure relabelled head-to-tail borders within each body (Codex worker, GPT-6.2 Sol, 2026-12-04 04:35:14–04:56:38 UTC)

## Result

The 96 eligible Eye comparisons contained zero exact head-to-tail equality borders, even with the repeat rule removed.
All 399 primary shuffles scored zero on the repeat-rich statistic, giving an inclusive tail of 1.0000. The independent physical replay confirmed the result.
All 111 atlas-censored comparisons also lacked an exact border in the descriptive inventory. The small-cut and disputed-cell follow-ups found no qualifying frame.
This closes the tested endpoint geometries. The cipher, plaintext and layouts beyond these endpoints remain unknown.

## Test as fixed before running

Protocol written at 2026-12-04T04:37:33Z, before opening the Eye CSV or JSON. Score the published traversal of E1, W1, E2, W2, E3, W3, E4, W4 and E5 with CSV index 0 stripped, then independently reconstruct it from JSON physical rows. The remaining lengths are 98, 102, 117, 101, 136, 123, 118, 119 and 113. Body coordinates are zero-based, half-open. Register the union of both endpoints of P01–P18 exactly as printed in the October 29 atlas. For each body and each integer width w from 12 to 34, compare [0,w) and [n−w,n). The 207 declarations have disjoint windows. Exclude a width if any tail cell belongs to the atlas union, and list all excluded widths. The first 24 body cells and every atlas cell are fixed in the shuffle. A prefix wider than 24 can include movable cells, so take both windows anew in each draw.

A border requires equal first-occurrence rank sequences. Define repeated-label links as the sum of multiplicity minus one over the labels, and require at least three links involving at least two distinct repeated labels. List exact borders both before and after the repeat rule within the eligible menu. The statistic is the lexicographically ordered pair (bodies with any qualifying border, sum of the longest qualifying widths across those bodies). The full width and body menu is applied jointly to every packet.

Generate 399 independent null packets with replacement using Python Random seed 24702. Within each maximal run outside the union of the first 24 and atlas cells, uniformly permute the last min(34, run length) cells. Hold all earlier cells of each run fixed. If a mutable slice straddles the body’s terminal-34 boundary, permute each side independently. This is equivalent to conditioning that run’s permutation on preserving the terminal histogram within it, and leaves the scoring terminal-run distribution unchanged. Accept only if the changed slice and both existing joins have no adjacent equal glyphs. Include the original ordering in the proposal support. Use up to 10,000 proposals per draw per run, including for plants where a rejection cap is specified below. If a null draw caps, report the attempted run and treat the conditional tail as UNKNOWN. Store accepted mutable slices and proposal counts for replay. The inclusive upper tail is (1 + number of shuffle scores at least the Eye score) / 400. Audit the run and whole terminal-34 multisets.

Qualify on 24 positive endings and 24 paired moved-link endings before the Eye score. Use Random seed 24701. The nominated widths by panel are E1 and E2 12/16/21, W1 12/14/16, W2/E3/W3 12/19/26/34, E5 12/13/13. In natural panel order, cycle head repeated multiplicities (3,2), (2,2,2), (3,2,2), (4,2,2), (2,2,2,2,2) and fill other head slots with singletons. Use a uniformly drawn injective label assignment and rejection-shuffle the head multiset to keep it no-double. Generate the remainder from the uniform 83-symbol no-double chain beginning at the last head label. Inject the head at the nominated ending under a fresh uniformly sampled injective chart, rejecting an unchanged string or a double at the join. The paired control shuffles this identical terminal multiset, keeping all other cells fixed and rejecting doubled joins or any unchanged repeated-label pair at the nominated width. Any qualifying border at any eligible width in the paired body counts as a false detection. Exact nominated-width detections, replayed against the injected chart, must reach 18/24 and false detections must be at most 2/24. Eligibility and atlas positions are held fixed in each pair. A case that caps is a failed qualification. No cipher or plaintext is constructed.

Independently replay every observed and shuffled eligible comparison by checking every unordered cell pair, reconstruct both endpoints from the paired physical rows, and audit the masks, rich-link eligibility, exact planted chart and matched spectra. The diagnostic independent-uniform reference uses all disjoint width-12–34 tests. For each equality partition with k classes the probability of one window realizing it is (83)_k / 83^w. Sum products over partitions using Stirling counts and the repeat-link filter. These are first moments and plot-only expectations, since the windows share prefixes and the Eyes have no doubles. They play no role in the decision.

A primary SIGNAL requires qualified controls, successful independent replay, at least two supporting bodies and the inclusive shuffled tail ≤ .05. An isolated qualifying body, a cap, or failed qualification is UNCLEAR. Completed qualified results with zero supporting bodies, or with at least two and tail > .05, are NOTHING for the eligible frame prediction. Masked widths receive no primary inference.

Prior overlap from targeted searches of the idea ledger, research map and work notes. W048 compared literal glyph equality between panels at endings versus middles. ENDFIELD and ENDFIELD2 compared ending windows between panels under partial bijections. W054 examines continuous or blockwise short periods in body suffixes. The October 29 atlas registers interior between-panel windows. I2240-29 proposes an independent-window first moment, and CHECK_2240 flags the need to keep its windows disjoint. The fixed opposing endpoints of each individual body, repeat-rich filter and atlas-conditioned terminal protocol did not appear in these records. [W048](WORK_W048.md) · [ENDFIELD2](../ENDFIELD2_20261126.md) · [Short-period queue entry](IDEA_QUEUE.md#w054--separate-continuous-and-blockwise-short-relabelled-periods) · [CHECK_2240](../check/CHECK_2240.md) · [Eye facts 1–3 and 107–108](../EYE_FACTS.md) · [Atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md)

### Follow-up 1 as fixed before running — Exact support with the observed heads held fixed

Fixed at 2026-12-04T04:42:10Z after the primary screen returned zero in the Eye packet and its 399 shuffles. Determine whether the empty empirical reference reflects scarce support or just a small sample. Use the same 96 eligible widths, but condition on the complete observed head at each width, including E3 cells 28–33 that can move under the primary null. Permute the observed final min(34, terminal unmasked-run length) cells subject to no doubles and the fixed predecessor. Count distinct legal block strings exactly. For each repeat-rich head, count the strings ending in its full equality partition by assigning its labelled classes injectively to sufficiently frequent block labels and counting the legal residual prefix. Use the largest per-width probability and the sum of those probabilities as lower and upper bounds on a body’s any-width probability. Bound the packet’s chance of one and of two or more positives using independence across bodies, without treating nested widths as independent. Report each exact zero as infeasible under this fixed-head terminal histogram, and report any finite admitted support separately. A null ceiling for 399 draws below .05 would establish that a positive null bank is unlikely under the stronger conditioning. Compare exact counts with brute enumeration on ternary and quaternary no-double blocks, including both joins, no eligible occurrence, singleton peaks, label names absent at the boundary, and positive whole-block and shorter-suffix witnesses. A failed exhaustive audit withholds the exact claims. This is a second conditional reference and a power diagnostic, with the original decision rule unchanged.

### Follow-up 2 as fixed before running — Atlas-censored border inventory

Fixed at 2026-12-04T04:42:10Z. On the 111 censored widths only, audit the full observed equality partitions descriptively and calculate whether the fixed atlas tail cells alone obstruct a bijection from the unchanged head. Allow every other tail cell to be reassigned to any of the 83 labels for this compatibility certificate. Use the two-way label constraints and independently enumerate pairs of fixed tail cells at each width, recording the first conflict and the physical coordinates of its two tail tiles. A two-way conflict rules out a completion by changing the non-atlas cells alone. No conflict means the atlas alone does not provide that obstruction; it does not assert support under no-double joins or a held terminal histogram. Classify each width by repeat richness, full match and fixed-cell obstruction. These comparisons do not supply a primary p-value or a SIGNAL.

### Follow-up 3 as fixed before running — Small endpoint cuts and one disputed cell

Fixed at 2026-12-04T04:44:41Z after the exact and censored inventories produced no observed matches. Test a displaced or slightly damaged frame. The head begins at t and the tail ends at n−s, with both t and s independently in 0–3. Keep widths 12–34, disjoint slices, and require the entire tail to stay in the terminal mutable block. First test full equality partitions. If they differ, remove at most one pair of corresponding positions, retaining at least 12 cells, three repeated-label links and two distinct repeat labels. This models one cell substitution on either side while keeping every other coordinate fixed. Count surviving widths after repair, and at each common (t,s) take the primary-style pair of body count and sum of longest retained lengths. The packet statistic is the lexicographic maximum over all 16 anchor pairs. Record the exact-only maximum separately as descriptive. Keep the primary result and thresholds intact.

Use two conditional references. Rescore the original 399 no-double histogram packets, and draw another 399 with Random seed 24704 using uniform endpoint-fixed Euler trails on each mutable run slice, split at the terminal-34 boundary as in the main sampler. This additionally preserves every body’s complete directed bigram counts. Keep identity draws and record mobility. Charge all 16 anchor pairs and every width to each reference. Confirm a lead only if both inclusive tails are ≤ .05 and two bodies have qualifying comparisons under one shared anchor pair. A complete run with zero qualifying bodies closes this menu. An isolated qualifying body or a capped or failed control is UNCLEAR. If two bodies qualify but either tail exceeds .05, record the finite witnesses and no corroborated lead.

Use 24 two-body synthetic positive packets and 24 moved-link controls at fixed geometry, seed 24703. Cycle anchor pairs in lexicographic order and pairs of the six bodies whose terminal runs have at least 16 cells, in natural panel order. In each leg select a width uniformly between 13 and the largest eligible width, use head multiplicities cycling (3,3), (4,2), (3,2,2), (4,3), (3,3,2), and inject an exact head relabelling before replacing one occurrence in the first eligible head class of size ≥3 with a fresh terminal label. Keep the whole body no-double. Create the matched partner by permuting the same damaged ending multiset, requiring no adjacent repeat and no retained repeated-label pair in that ending. Keep all other cells fixed. Require both nominated legs to qualify at their true width and anchor in at least 18/24 positives, and a two-body same-anchor false flag in at most 2/24 partners. Cap rejection loops at 10,000. Repeat the full synthetic menu in each arm. Directly enumerate conflict pairs and all legal one-cell removals independently for the Eye and both control cohorts, and replay the first 12 draws of each null and every positive-scoring null. Also exhaust small patterns to check that testing the two endpoints of a first contradiction finds every possible one-cell repair.

### Follow-up 4 as fixed before running — Exact distribution under the original null

Fixed at 2026-12-04T04:47:04Z after the fixed-head count. Recover the exact packet score distribution, including the dependence between nested widths. Verify which head widths can move in the original shuffle. A spot check found that the fixed part of the only moving head has a label multiplicity larger than any terminal-block multiplicity. For every affected width, require a checked sorted-multiplicity obstruction using only fixed head cells and the invariant terminal multiset. If any affected width lacks the obstruction, leave the original-null distribution UNKNOWN and keep the fixed-head result. Otherwise use the exact marginal counts already computed. For each pair of positive-support widths, compare the shorter head’s partition with the equally long suffix of the longer head. If they agree, the longer event is a subset of the shorter event. Otherwise the events are disjoint. For each event, subtract its immediate larger children, which must be disjoint, to get its exact longest-width count. Convolve the per-body longest-width distributions over the frozen packet statistic, preserving exact rationals. Check full longest-width counts against brute enumeration on tiny legal blocks, and check the subset/disjoint decision in both directions. Report the exact chance of a nonzero null packet, exactly how many widths are feasible, and the implied chance of a zero-only 399-draw bank. This resolves whether the original null was empty because of simulation size without changing its observed criterion.

### Follow-up 5 as fixed before running — Minimum equality-preserving edits at the same cuts

Fixed at 2026-12-04T04:49:09Z after the one-cell follow-up completed with zero Eye matches in all 1,372 eligible comparisons. Keep those same 16 cut pairs and physical spans. For each comparison, calculate the minimum number of corresponding cell pairs to discard to make the rest exactly related by one relabelling, keeping at least 12 cells, three repeat links and two distinct repeated classes. Use weighted bipartite matching on observed aligned label pairs. Enforce richness by requiring either two independent matched edges of weights ≥3 and ≥2, or three independent edges of weights ≥2. Retain all cells on the selected edges, and maximize retained width exactly over these certificates. For each common cut pair choose the two supporting bodies minimizing the largest required discard count, then their summed discard counts, then maximizing total retained cells. Apply the same ordering across the full cut menu. No two-body witness has the weakest score. Recompute this statistic on both 399-draw banks fixed in Follow-up 3. The practical threshold is at most two discards on each of two bodies and both menu-inclusive tails ≤ .025, accounting conservatively for the two cut-and-edit follow-ups. Larger edit budgets are descriptive distances; they cannot generate a lead. If the threshold is missed, retain only the exact limits and nearest witnesses.

Check the matching calculation by exhaustively trying every retained subset on tiny no-double controls, and check full-width two-edit detection and moved-link specificity on 24 freshly paired two-body plants at widths 14–34, seed 24706. Cycle cut pairs and unordered pairs among E1, E2, W2, E3 and W3. The supplied clean heads have repeated multiplicities (4,3,2) and singleton padding. Change one occurrence in each of the two largest classes to distinct fresh labels. Both legs must replay with exactly two disputed cells at their nominated geometry in at least 18/24 plants. Moving every repeated pair in the identically diverse partner must yield at most 2/24 packets that meet the two-cell threshold. Keep the 10,000 proposal cap. Independently validate matching witnesses by direct pairwise equalities and compare the minima to independent deletion enumeration on the Eyes up to distance two. This tests the strongest small-edit alternative without adding anchors or widths.

### Follow-up 6 as fixed before running — No-double plot reference

Fixed at 2026-12-04T04:51:38Z. Keep the requested disjoint iid-uniform reference and write one plot-data CSV that adds an iid no-double window pair comparison. For w cells and k classes, the number of equality partitions with no adjacent positions in the same class is S(w−1,k−1), obtained by expanding q(q−1)^(w−1) in falling factorials. When w−k≥3, subtract the placements of the sole repeated class of size w−k+1, counting that class as an independent set in a path. Multiply each remaining class count by the square of the probability of its partition under uniform no-double words. Verify both columns by tiny complete word-group enumeration. Report per-width probabilities and their sums over the nine-body menu and the 96 exposed settings. Treat these as plot baselines only, with no change to any Eye inference.

### Follow-up 7 as fixed before running — Check what the repeat filter removed

Fixed at 2026-12-04T04:52:49Z after the plot reference showed a sizable expectation for unrestricted borders and the envelope calculation found no repair. Explain the difference between the plot expectation and the actual corpus geometry. Count all equality partitions in the original conditional reference without the repeated-label rule, use the same laminar-event census for their exact score distribution, and rescore all 399 original histogram draws. This answers whether zero unrestricted borders is ordinary under the actual head and tail constraints. For the 1,372 cut settings, also count the maximum number of disjoint repeated edges at each alignment and whether any combination reaches the three-link/two-label rule before the 12-cell retention criterion. Check this by grouping directly on pairs of physical glyph labels and by separately intersecting the two equality-pair sets. These are descriptive accounts of the test’s prerequisites, with the original threshold locked.

### Follow-up 8 as fixed before running — Construct attainable positives under the exact Eye constraints

Fixed at 2026-12-04T04:55:27Z. The exact count admits a qualifying shape in three bodies. In each, take the smallest width with positive support, keep the full observed head, atlas cells, first 24, all fixed joins and the terminal multiset, and construct one admissible suffix under the exact null. Search injective assignments of head-pattern classes to terminal labels by decreasing multiplicity, with a 10,000-node cap. Fill the unassigned prefix using the legal-join counter. Insert all found witnesses into one surrogate and independently verify the complete mask, histogram, absence of adjacent repeats and both equality directions. Require all three nominated widths to replay for a constructive demonstration that the observed geometry can admit multiple supports. A cap limits the constructive replay only. This is a supplied-pattern positive control.

## What was run

Python 3.9.6, repository root, no installations. The primary generator reused W048’s CSV framing and no-double controls. Physical replay reused the repository’s row-to-triangle extractor, checked every CSV trigram against both its physical digits and its JSON record, and scored equality directly on all cell pairs. The directed-bigram arm reused the archived `EulerSampler`. No corpus writer ran.

```sh
python3 -B scripts/work/W247/screen.py plants
python3 -B scripts/work/W247/replay.py plants
python3 -B scripts/work/W247/screen.py eyes
python3 -B scripts/work/W247/replay.py eyes
python3 -B scripts/work/W247/exact_support.py oracle
python3 -B scripts/work/W247/exact_support.py eyes
python3 -B scripts/work/W247/censored.py
python3 -B scripts/work/W247/relaxed.py plants
python3 -B scripts/work/W247/relaxed.py eyes
python3 -B scripts/work/W247/exact_packet.py oracle
python3 -B scripts/work/W247/exact_packet.py eyes
python3 -B scripts/work/W247/minimum_edits.py plants
python3 -B scripts/work/W247/minimum_edits.py eyes
python3 -B scripts/work/W247/plot_reference.py
python3 -B scripts/work/W247/diagnostics.py
python3 -B scripts/work/W247/support_witness.py
```

The primary Eye screen took 3.250 seconds and the final replay took 4.523 seconds. The relaxed screen took 30.614 seconds and its full synthetic audit took 9.700 seconds. Exact edit-envelope rescoring took 13.278 seconds. The exact counting, censored inventory, calibration and reference receipts record their individual runtimes. The first seeded replay diverged after a rejected proposal because it restarted from a fresh ordering. The replay now permutes indices cumulatively, reproducing all 7,581 accepted slices and 9,351 proposals from the original screen, with a maximum of nine proposals per slice. The recorded Eye scores are from the original run. [Primary screen and samples](../../results/work/W247/eyes.json) · [Physical replay and input hashes](../../results/work/W247/replay_eyes.json)

The 17 receipts total 711,547 bytes. The local links and Python source syntax were checked.

## Results

### Primary border profile

The common menu contains 207 body-width settings. The atlas censors 111, leaving 96. The profile below lists every eligible and censored width and counts heads and tails that each satisfy the richness rule in isolation. Every exact profile entry is zero in both exposure categories. The censored values come from the separate descriptive inventory.

| Body | Eligible widths | Censored widths | Rich eligible heads | Rich eligible tails | Eligible exact borders | Censored exact borders |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| E1 | 12–21 | 22–34 | 1 | 0 | 0 | 0 |
| W1 | 12–16 | 17–34 | 0 | 0 | 0 | 0 |
| E2 | 12–21 | 22–34 | 1 | 2 | 0 | 0 |
| W2 | 12–34 | None | 11 | 6 | 0 | 0 |
| E3 | 12–34 | None | 19 | 10 | 0 | 0 |
| W3 | 12–34 | None | 11 | 7 | 0 | 0 |
| E4 | None | 12–34 | 0 | 0 | 0 | 0 |
| W4 | None | 12–34 | 0 | 0 | 0 | 0 |
| E5 | 12–13 | 14–34 | 0 | 0 | 0 | 0 |
| **Total** | **96** | **111** | **43** | **25** | **0** | **0** |

The Eye score was `(0,0)`. All shuffles tied it, so the inclusive tail was 400/400. The exact planted border was detected in 24/24 nominated endings. Zero of 24 moved-link endings qualified at any eligible width. The independent replay checked 342,528 endpoint-pair equalities across the controls and 17,775,200 across the observed and shuffled Eye packets, including both endpoints of every eligible physical window. No selected outputs were plaintext candidates. [Qualification](../../results/work/W247/plants.json) · [Qualification replay](../../results/work/W247/replay_plants.json)

### Follow-up results

| Follow-up | Result |
| --- | --- |
| Fixed-head exact support | 13/96 widths could realize a qualifying partition under the observed terminal multisets. They were E2 width 21, W2 widths 24–33 and W3 widths 24–25. The 399-draw chance of at least one nonzero packet was bounded by .00078260–.00081320. Exhaustive checks covered 909 denominators, 4,261 two-join counts and 12,807 suffix counts. |
| Censored widths | Among 111 widths, the fixed atlas cells alone obstructed 58, including 52 of 76 with a rich head. The independent pairwise check replayed 42,566 comparisons and retained physical conflict witnesses. |
| Small cuts and one disputed cell | Zero qualifying Eye layouts in 1,372 settings over 16 shared anchor pairs. All 399 histogram and 399 bigram-preserving packets also scored `(0,0)`. The paired synthetic controls gave 24/24 and 0/24. The tiny conflict oracle checked 88,273 pattern pairs. Six eligible terminal blocks moved under the bigram reference, with two to 12 distinct observed block orders per moving panel. |
| Original-null exact distribution | E3 widths 29–34 were the only widths whose heads could move. Their fixed head subset contains four copies of one glyph and their terminal block has only singletons and doubletons, so all six events are impossible throughout the original null. Exact probabilities were 0.00000203893 for any positive body and `6.67769 × 10⁻¹³` for two or more. The chance of a zero-only 399-draw bank was .99918680. The independent tiny oracle compared 4,096 legal strings in 120 cases and checked both the nested and disjoint event relations. |
| Exact edit envelope | Zero of 1,372 Eye settings supported a 12-cell repeat-rich alignment even with unrestricted erasures. Both 399-draw banks also lacked a two-body witness. The two-edit controls gave 24/24 and 0/24, and 300 small cases agreed with literal retained-subset enumeration. |
| Constructive matched positive | Replacing only the eligible terminal blocks of E2, W2 and W3 produced a legal surrogate with borders at widths 21, 24 and 24. Its score was `(3,69)`, with each replacement round-tripped through the physical triangles. The fixed opening, atlas cells, terminal multisets and no-double rule permit a positive packet. |
| What prevented a match | No small-cut setting contained two independent repeated-label matches. Of the 1,372 settings, 84 had one repeated edge and 1,288 had zero. The exact unrestricted-border null expected 4.38062 borders with a .20014 chance of zero. The empirical bank had 97/399 zero-border packets. The missing unrestricted Eye borders are therefore compatible with the conditional null. |

[Exact support](../../results/work/W247/exact_eyes.json) · [Atlas-censored inventory](../../results/work/W247/censored.json) · [Small-cut controls](../../results/work/W247/relaxed_plants.json) · [Small-cut scores](../../results/work/W247/relaxed_eyes.json) · [Exact joint null](../../results/work/W247/exact_packet_eyes.json) · [Edit-envelope controls](../../results/work/W247/minimum_plants.json) · [Edit-envelope scores](../../results/work/W247/minimum_eyes.json) · [Repeat diagnostic](../../results/work/W247/diagnostics.json) · [Constructive matched positive](../../results/work/W247/support_witness.json)

### Plot-only disjoint-window reference

These first moments sum over widths. Forty-two tiny complete word-group checks reproduced the iid and no-double probabilities. The qualification and Eye decision use the conditional controls above.

| Independent window model | All exact, 207 settings | All exact, 96 settings | Repeat-rich, 207 settings | Repeat-rich, 96 settings |
| --- | ---: | ---: | ---: | ---: |
| Uniform 83 labels | 5.62249 | 3.99109 | `6.97698 × 10⁻⁶` | `3.82631 × 10⁻⁶` |
| Uniform no-double 83 labels | 7.69146 | 5.42744 | `7.39713 × 10⁻⁶` | `3.88497 × 10⁻⁶` |

[Per-width plot data](../../results/work/W247/plot_reference.csv) · [Reference checks](../../results/work/W247/plot_reference.json)

## Limits

The primary negative covers exact width-12–34 borders in canonical order whose terminal window avoids the atlas. E4 and W4 have no primary exposure. The censored census describes their observed shape without assigning a shuffled p-value to the registered regions. The synthetic calibrations exercise planted fixed charts at the observed mask geometry. They supply no recovery-gate credit. The small-cut envelope covers starts and end cuts of at most three cells at fixed internal alignment. Larger cuts, insertions, reversals, different frame ordering and cipher mechanisms that change the equality partition remain outside the test.

W247 ended before the hour after the physical replay, exact conditional census, complete censored inventory and edit envelope exhausted the specified frame geometry and the smallest boundary variants. Further endpoint changes would require a new framing prediction.

## Next

If independent layout evidence specifies a different frame boundary or reading direction, freeze that single geometry and repeat the same atlas-aware histogram and bigram comparisons. Estimated cost 35 minutes.

WORK_SUMMARY id=W247 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
