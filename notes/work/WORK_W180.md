# W180 — Close the long-period gap for additive interval charts (Codex worker, GPT-6.2 Sol, 2026-12-03T21:46:41Z–2026-12-03T22:47:32Z UTC)

## Result

Every period from 65 to 82 fails the 30-rank interval test in both framings.
The best widths are 39 with independent body scales, 42 with one common scale, and 69 for an aligned shared chart.
Allowing one arbitrary clock jump in each body still leaves every period incompatible across all nine bodies.
The first 30-rank support occurs at period 123, or 122 after removing the initial 66, with body-specific phase charts.
An aligned shared chart needs 66 ranks even with separate additive shifts at every absolute position.
Three bodies also exclude every period from 65 to 82 when a common chart may have two occupied runs and independent starts. These are geometric bounds on support.

## Test as fixed before running

Registered 2026-12-03T21:48:17Z before reading either derived input or generating any controls.

Use the canonical forward trigram order E1,W1,E2,W2,E3,W3,E4,W4,E5 from `data/derived/trigrams.csv`. Drop stored index 0 from every panel, keep canonical body cell 0 (glyph 66), and make one F83 chart by sorting all distinct glyphs in the nine canonical bodies. Use `data/derived/messages.json` physical rows to independently reconstruct the entire trigram stream, including the partial final row pairs, and require equality with the CSV and JSON values. The sensitivity drops only the initial 66 from each body and reindexes locally, retaining interior 66s and the full-arm chart.

For every period 65–82 inclusive and every nonzero multiplier 1–82, group the scaled residues by local position mod period. A phase with distinct residues requires an inclusive arc width of 84 minus the largest cyclic gap. Empty phases need zero ranks. Compute in this order.

1. Independent scales and charts. Take the smallest possible worst phase width for each body, then the worst of those nine minima. Each body may independently choose its scale and additive phase offsets. A body phase origin only renames the buckets.
2. Common scale, independent charts. At each multiplier take the worst phase width across all bodies, then minimize over multipliers. Each body still has its own additive phase offsets.
3. Common scale and common-origin shared chart. Pool the nine bodies at local phase zero before computing the per-phase arc widths. At each multiplier take the worst pooled phase, then minimize over multipliers. This tests one additive phase chart shared by all bodies whose local clocks start at the same origin. Independent body phases and vertical offsets are outside this pooled test.

Each framing has 18 periods, 82 multipliers, nine bodies, 13,284 local body/period/multiplier settings and 1,476 pooled period/multiplier settings. A scope rejects a period exactly when its minimum required width exceeds 30. Exhaustion with no survivors certifies the 30-rank exclusion in that scope. A survivor establishes geometric support compatibility only. Report it without constructing plaintext, selecting a key or claiming a lead. The controlling decision is exact, with no statistical threshold or p-value. Any incomplete arithmetic or failed recheck leaves the affected claim unresolved.

Independently replay the first rejecting phase for every rejected local or pooled setting by testing all 83 starts of the 30-rank arc against scaled glyphs reconstructed from physical rows. Recheck earlier phases and all phases of survivors using arc-start masks. Also replay every reported per-period minimum by testing feasibility at that width and one less under all the appropriate scales. Require exact agreement. Archive both full width grids and the first rejection indices by scale as compact receipts, without key material.

Before comparing the Eye widths, run exhaustive all-start interval oracles for the empty set and every one-, two- and three-label set in F3, F5, F7, F11, F13 and F17, under every nonzero multiplier. Include wrapped boundaries at width 30 and the F83 triple {0,28,56}, whose pairs pass width 30 and whose full support fails. Generate two shared-scale/shared-chart and two independent-scale/independent-chart no-double plants per period 65, 73 and 82, with the nine canonical body lengths and leading 66. Validate the planted rank equation at every cell and require the expected scope to accept at the true period and supplied true scales, in both framings. All plaintext ranks in these controls are in 0–29. Test 39 shuffled Eye packets preserving each body's exact histogram and leading 66, with no adjacent doubles. Reuse the repository's histogram/no-double rejection sampler on the tails and reject a proposed packet if any shuffled tail starts with 66. Allow 100 packet proposals per matched control and the reuse helper's 10,000 attempts per body. Run the entire period, multiplier, scope and framing menu in each control. Report the minima descriptively.

Seed master `20261203180`. Draw one 64-bit seed per plant in period order 65,73,82, shared then independent, two cases per arm, and then one 64-bit seed per null in index order 0–38. Use each null seed to draw its packet proposal seeds in order. Finish the synthetic and matched controls before computing the Eye widths. Use a single heavy process at a time.

I2152-2 and its checker identify an untested 65–82 gap. Luna's short screen covers 1–64 under the earlier eight-body projection, and its separate 83 screen uses only one- and two-entry phase buckets. The research map's period-83 node records that distinct result. W113 tests the inventory of a different period-four collision-bump recurrence. W004 supplies the rank chart convention and distinguishes the raw leading glyph from canonical body-leading 66. This item tests neither the W004 keyword recipe nor the period-four recurrence. [I2152-2](../IDEAS.md) · [Checker](../check/CHECK_2152.md) · [Luna checkpoint](../LUNA_BREADTH_CHECKPOINT.md#independent-periodic-key-exclusion) · [W004](WORK_W004.md) · [W113](WORK_W113.md)


### Follow-up — one discontinuity in the additive clock

Registered at 2026-12-03T21:52:47Z before running this arm. Activate if the original independent-scale menu rejects every period in at least one framing. Check the nearest clock exception in both framings. Use the same periods, sorted chart, width 30 and 82 scales. For every body allow either no jump or an internal cut c from 1 through length−1. Use phase t mod P before the cut and (t+j) mod P from the cut onwards. Test signed one-tick jumps j=1 and j=P−1, then all nonzero j=1 through P−1. Each body may choose its own cut, jump, phase translation and scale. Count legal (cut, jump, scale) settings and also count distinct surviving scales per body. Report the periods feasible for all nine bodies under independent scales and under a scale shared across the bodies. A period with any body at zero is excluded even with free independent scales. If a body-scale succeeds, keep only counts or masks of feasible-scale cardinalities. Chart translations and token assignments are outside the output.

Check the full Eye menu twice. The incremental implementation moves the next position from its shifted phase to its ordinary phase and keeps the intersection of 82-scale feasibility masks in a tree. The independent implementation forms each phase support from inequalities on the cut, computes possible arc starts by modular interval masks, and accumulates the set of rejected scales over cuts. Require matching support counts and scale masks for every body, period and jump arm. On tiny moduli 3, 5 and 7 also compare with direct position-by-position grouping and all arc starts. Enumerate every word of lengths 2–6, 2–4 and 2–3 respectively, periods 2 through min(3,length), width 1 through min(3,prime), and all cuts, shifts and scales. Include no-jump and jump-only outcomes.

Before comparing Eye outcomes, generate nine plants, one per combination of period 65,73,82 and jump +1,−1,or floor(P/2), using full body lengths, independent local scales, no doubles and leading 66. Choose the cut independently in each body's middle half. Confirm the true clock satisfies the 30-width rule, including the equivalent cut after removing the initial 66. Run the full menu on six matched controls, three histogram/no-double controls preserving the initial 66 and three that also preserve the first 24 canonical cells. Generate new seed draws from Random(20262373180), plant period order then jump order as above, and then null order by prefix lengths 1 and 24. For each null use the frozen shuffle sampler on the tails, accepting only if the protected prefix and new tail join without doubles. Use the same 100-packet cap as the main control. Compare controls descriptively. A disagreement, sampler cap or unfinished search leaves the affected result UNKNOWN. Use one process and at most 900 CPU seconds for this follow-up.


### Follow-up — long-period endpoint and rejection certificates

Registered at 2026-12-03T21:56:20Z after the 65–82 result and before these tests. The observed minima were 39, 42 and 69 across the three scopes in both frames. Determine where body-local support stops excluding the 30-rank interval as the period grows, and how much of the original exclusion depends on triples or single observations. Keep both framings and the fixed chart.

- Extend the three exact width menus from 83 through the longest body length in each frame, retaining 83 as a bridge to the published first-eight result. Report all width-30 feasible periods, including holes, and the first for each scope in the combined 65-through-endpoint menu. When P reaches the longest length there are no repeated phase positions within any body and every longer P gives exactly this same partition, adding only empty phases. The pooled columns at that endpoint are subsets of the pooled periodic groups for every shorter P. Thus an endpoint pooled width above 30 proves exclusion even for arbitrary common-origin additive offsets, one independent additive value per absolute position and one common scale. This is stronger than merely repeating the W180 menu at further periods. Keep the 83 overlap explicit. Use the same literal-start independent replay on every endpoint extension setting. Validate on six additional supplied-key plants, one shared and one local-scale at 83, 102 and 136, and on the same-length endpoint trivial local controls. Compare the pooled endpoint and the first feasible periods descriptively on nine matched controls from the next paragraph.
- In the original 65–82 menu, separately use only within-phase pairs. For each phase enumerate all pairs, including distance 2P when present. Convert differences into signed F83 classes min(d,83−d); derive which scales make a pair require more than 30 ranks. Compare its entire local width-30 menu and its minima with the full arc calculation. Quantify any triple-only rejections. For each frame and period, find the smallest number of distinct difference classes from one body sufficient to reject all 41 scale-sign classes using at most six differences. Check every eligible subset up to the smallest success. Keep the winning body and physical pairs in natural/lexicographic order and verify each by both physical coordinate reconstruction and literal 83-start rejections. If none are found through six, say so without inferring a small certificate. This does not change the main decision.
- For each original setting at width 30, allow deletion of observations while preserving the original clock positions. For each phase minimize the number of removed occurrences, counting duplicates individually, by retaining a maximum-cardinality circular width-30 subset. Sum the minima over all phases and bodies before optimizing the scale where shared. Report the exact minimum total deletions for the three scopes per period and the weakest bodywise deletion cost if all other bodies are discarded. Verify the per-setting losses with literal-start enumeration and an independent physical reading. These are robustness distances under a generous removal rule, with no moved positions and no claim that any symbols are errors.
- Because the first matched shuffles preserved only the leading glyph and the best pooled Eye width was below their range, repeat the fixed 65–82 menu on 39 exact histogram/no-double controls preserving the first 24 canonical glyphs of each body. Use the clock follow-up's prefix shuffle procedure, with a fresh Random(20262673180) seed stream, nine seeds for the endpoint/extension controls first, then 39 seeds for the original menu, then six plant seeds in period order shared before independent. Run controls before the new Eye comparisons. Preserve the whole menu across both frames. Comparisons are descriptive and the original 30-rank decision is fixed. Give the run 1,200 CPU seconds within W180's budget. Any incomplete set-cover search leaves its minimum unknown and any failed verification or sampler cap withholds the affected conclusion.


### Follow-up — shared chart with independent initial phases

Registered at 2026-12-03T21:59:21Z after the main menu and before running this arm. The original pooled minimum of 69 fixes the nine origins equal, while the independent-chart lower bound is 42 under a common scale. Determine the price of sharing the additive chart when each body may start at its own phase. Keep the 65–82 periods, both frames, the sorted F83 chart, and a single common nonzero scale. For a body origin o put token t in phase (t+o) mod P. Fix an arbitrary anchor body's origin to zero, since translating all origins just renames phases. The reflected multipliers are exactly equivalent for interval width, so exhaust 41 representatives per period-width decision. A width survives only if all nine pooled phase groups can simultaneously fit arcs after some origin tuple. Evaluate support only. No fitted offsets, origins, keys or glyph-to-plaintext assignments are reported or retained.

Use the original per-period minima as monotone bounds. Bisect integer widths between the necessary common-scale bound and the feasible common-origin width. The primary search intersects masks of arc starts and chooses the remaining body with the fewest compatible rotations. Verify the final lower bound at one less than the best width with a different anchor and fixed length-based order, accumulating physical residue bitsets and using the largest gap for each visited pooled phase. For any positive result check every pooled phase by testing literal arc starts. A period's certified answer is an exact minimum when both its lower and upper bounds are proved, otherwise an interval with the unfinished part marked UNKNOWN. A width-30 exclusion is already inherited from the verified common-scale lower bound. This follow-up measures the independent-origin relaxation at wider widths. It is not a new success criterion.

First compare both searches to complete origin enumeration for 144 seeded tiny cases, 48 each at moduli 3, 5 and 7, with two to four bodies, periods 2–4 and all alphabet widths. Include both feasible and infeasible results. Generate six nine-body width-30 plants, two per period 65,73,82, with one common multiplier and phase chart and independent origins (the leading 66 is fixed by choosing suitable phase offsets and initial ranks). Verify their witnessed charts and require both searches to pass at the known period and scale in both frames. Finally test two fresh matched packets at 65,69,73,77,82, one preserving the initial 66 and one preserving the first 24 body cells. Use consecutive 64-bit draws from Random(20262973180) for the toys, then plant period order, then controls in prefix-length order. Controls are descriptive. All input reconstruction uses the original dual reading. Budget 9 CPU seconds per Eye frame/period across its two routes, 9 per control frame/period, and 600 CPU seconds overall. Report any cap as UNKNOWN for the affected width. W062/W093 and W112 use phase support cardinalities and periods at most 16. This arm uses width of circular rank intervals at 65–82 and leaves the local advancing clock fixed.


### Follow-up — one gap in the consecutive alphabet

Registered at 2026-12-03T22:02:49Z after the one-interval result and before testing two runs. Keep 65–82, both frames and F83. Relax the contiguous plaintext alphabet to a shared chart with at most two occupied circular runs and exactly K available ranks. Test K=22 and K=30. Smaller charts may grow by adding a neighbor of an occupied rank without adding a run, so a rejection at K also excludes smaller charts. For translation-normalized charts use the shorter run first and, if the runs have equal sizes, the shorter following gap first. Include the one-run chart. Exhaust all normalized shapes and all 82 scales. The independent-scale scope permits a different scale and phase translations in each body but requires one shared shape. The common-scale scope also fixes one scale. Report numbers of compatible shapes and common shape/scale settings without selecting a shape. At P≥68 every local group has at most two labels. The chart 0–20 plus 41 carries every signed pair distance from 1 through 41, so these pair-only periods must have a width-22 witness under independently translated phase groups. Check the remaining three periods with literal triples as well.

For the common-origin pooled scope, use a more permissive necessary condition. Allow the lengths and separation of the two arcs to vary independently in each phase, still requiring a combined width ≤30. Compute the exact minimum possible combined width at each period. Subtract the two largest cyclic gaps from 85 when two or more labels occur. Independently split the ordered cyclic support at every pair of boundaries and take the smallest sum of inclusive spans. Also test the longest-body endpoint of each frame. If it rejects, the common-origin shared model with a fixed two-run alphabet rejects at every period, since every periodic phase is a union of equal-position columns. A survivor in any scope proves only support compatibility.

Cross-check the entire fixed chart/scale menus by grouping the physical reading independently, assigning translation classes to the phase sets, and intersecting rotated chart masks. Match each chart's independent-scale Boolean and common-scale bitmask. For F3/F5/F7, compare the catalogue with literal circular-run counting on all chart subsets and compare the pooled two-arc width with every possible pair of literal intervals for all label subsets. Generate six full-size common-origin shared two-run plants, two each at periods 65,73,82, with plaintext ranks in 0–19 plus 41–50 and a planted 41-step pair in a phase. Use master seed Random(20263273180), drawing six plant seeds first then six matched control seeds (three prefix-1 and three prefix-24). Run the full menu on those histogram/no-double controls before the Eye comparison. No statistical threshold or new decoding decision. Budget 900 CPU seconds. Capped or disagreeing arithmetic remains UNKNOWN.


### Follow-up — exact equality and transition controls for the pooled width

Registered at 2026-12-03T22:07:05Z after observing the main pooled width of 69 and before generating these controls. The original histogram shuffle destroys the literal prefix and repeated inter-body alignments. Separate numeric chart order from symbol order using 79 random global bijections of F83 that fix glyph 66. Apply the same permutation to every occurrence in every body. This keeps all literal equalities, isomorphs and no-double relations, and changes their rank assignments. Separately draw 39 directed Euler trails per packet design, preserving each body's first 24 canonical glyphs, last glyph, exact histogram and directed adjacent-pair counts. Use the existing last-exit-tree construction from W060 with a bounded walk. This changes symbol order while preserving the original numeric transition inventory.

Run the original 65–82 menu, 82 scales, all three scopes and both framings on every packet. Compare full-menu minimum widths with the original fixed result, reporting inclusive and strict counts and mobility descriptively. The width-30 decision remains fixed. For the bijections verify every inverse and pairwise opening length. For the trails independently check glyph and edge counts and verify support on four tiny enumerable cases with 1,024 seeded draws per case. Count distinct control packets and changed positions. Use Random(20263573180) for the packet seed stream, permutations first and trails second, and fixed tiny seeds from the same base plus 1,000. Independently replay the first and last control grid of each arm. Allow up to 2^20 Wilson steps per body and 1,200 CPU seconds across this arm. Caps or invariant disagreements invalidate the affected comparison. These controls localize a descriptive width difference without any ciphertext fit or new lead criterion.


### Follow-up — physical digit orders in the rank chart

Registered at 2026-12-03T22:10:10Z after the numeric-chart exclusion and before running this arm. The original claim fixes the W004 rank chart. Test the narrow rank-order dependence from the same physical trigrams using all six common digit-place permutations and all 120 global orientation-digit bijections, with the same bijection at every place. For each of the 720 charts, sort the transformed triples and assign consecutive ranks 0–82 to the original 83 glyphs. Do not change membership, triangle traversal or indices. Both framings still identify the leading 66 by its original glyph. Report duplicated rank charts if any. The identity chart must reproduce the original width-30 decisions.

Use periods 65–82, target width 30 and one scale per body. Reflection gives 41 equivalent scale pairs per chart. Report compatible body, chart-period and common-scale counts. If there is any all-body independent support arrangement, test the common-scale and aligned shared-chart scopes on the surviving chart-periods. A complete absence excludes only these fixed physical-rank remappings. A survivor establishes support compatibility without a selected chart or key.

For every Eye chart-period and framing, compute support by intersecting the within-phase pair masks and checking any surviving three-label phase with the exact arc routine. Independently rebuild the chart by enumerating transformed tuples and invert the physical digit mapping. From the separately parsed physical rows, independently test local feasibility by intersecting possible width-30 arc starts for every phase and all scale representatives. Require identical masks. Calibrate with nine full-size additive plants whose shared chart is a supplied physical remapping, three per period 65,73,82. Include four histogram/no-double controls preserving the first 24 cells and four global label bijections fixing 66. Run the entire physical chart menu on each control and independently replay one in each arm. Use Random(20263873180) and consecutive 64-bit draws in period order for plants, then histogram controls, then global label controls. Read the charts, counts and exclusions as geometry. Use at most 900 CPU seconds and mark caps or disagreements UNKNOWN.


### Follow-up — replay the completed free-origin thresholds

Registered at 2026-12-03T22:13:14Z after all 36 exact free-origin minima capped. Each primary search had finished one rejecting midpoint before the cap. Independently replay that completed threshold for each frame and period, and each archived matched-control threshold, using packed arc-start masks and a fixed length-based body order with a different anchor. Fit all phase masks into separate integer lanes with a guard bit and test whether any supporting-start lane is empty in one operation. Build the phase supports directly from the physical rows and enumerate all 41 reflected scale classes. The replay may strengthen the certified lower bound only when it exhausts the same threshold with agreement. Keep all original caps and receipts.

For periods 77 and 82, which minimized the aligned bound of 69, separately seek upper-bound support at widths 68, 66, 64 and 62, in that order. Require a direct all-start replay of every supporting arrangement and report widths only. Exhausted absence at a new threshold stays provisional without the independent original route. Unfinished thresholds remain UNKNOWN. Test the packed lane check against explicit intersection for 2,048 tiny mask pairs and replay the six known free-origin plants at their supplied periods and scales. Use Random(20264173180) for the tiny checks. Reconstruct the two original null draws from the saved seed and join constraints. Give each previous threshold up to 10 CPU seconds and each new upper-bound trial up to 7, with 700 CPU seconds overall. At 2026-12-03T22:16:52Z before the packed run, also registered 48 three-body toy packets with periods sampled uniformly from 2–4, body lengths sampled uniformly from P–2P, and a uniform F83 scale. Compare widths 15, 30, 45, 60 and 75 against literal complete origin enumeration. Use Random(20264173181) for those draws.


### Follow-up — combine independent phases and a two-run alphabet

Registered at 2026-12-03T22:29:03Z after the two-run and free-origin results. Test the unresolved joint relaxation at period 65 (largest phase groups) and periods 77 and 82 (best aligned contiguous width). For each period use the three longest canonical bodies E3, W3 and W4, one common F83 scale, and independent initial phases. Fix the E3 origin to zero. Exhaust the 41 reflected scales and every pair of origins for W3 and W4. Each pooled phase may use two arbitrary arcs, independently of other phases, with combined width at most 30. A rejecting subset is enough to exclude a shared fixed two-run alphabet for all nine bodies under these conditions. If a triple passes, extend its same scale and origins through all E4 origins. A surviving quadruple leaves all-nine support UNKNOWN. Keep both W180 framings.

Build the primary phase unions from local grouped supports and test with the two-gap formula. Independently validate the first rejecting phase for every rejected Eye setting, and every phase for a surviving setting, with the physical read and the literal ordered-support partition into two intervals. Do the same for the first of two fresh prefix-24 histogram/no-double controls over the full four-body adaptive menu. Validate six full-size plants, two per period, with independently planted origins, a common scale and plaintext ranks 0–19 plus 41–50. Verify their true phases at width 30 in both frames. Use Random(20264473180) for the plants and then controls, in the order just specified. Record the finite configured menu, subsets and the number of supporting settings. No selected origins or offsets. Budget 720 CPU seconds and report any cap UNKNOWN.


### Follow-up — complete the jointly relaxed period menu

Registered at 2026-12-03T22:33:44Z after periods 65, 77 and 82 each yielded zero three-body supports in both frames. Complete the other 15 periods from 65–82 with the same E3/W3/W4 projection, independent origins, common scale, arbitrarily placed two arcs per phase and width cap 30. Keep the same conditional E4 extension, physical first-rejection and survivor replays, and both framings. Reuse the two matched draws by their archived seeds and verify their sampler metadata. Run both complete control menus before the new Eye comparisons. Reuse the six already verified supplied-parameter packets and literal two-arc oracles. An exhausted absence extends the joint-relaxation exclusion only to the checked period. A partial or capped setting remains UNKNOWN. Allow 1,000 CPU seconds.

## What was run

Python 3.9.6 and standard-library code. The scripts use one fixed sorted chart from the two independently parsed input files. Each receipt records the input SHA-256 values, frozen protocol hash, seeds and start/end UTC times. Run each command with `python3 -B` from the repository root in an environment with fresh receipt paths.

| Script | Receipt | Scope | Wall seconds | CPU seconds |
| --- | --- | --- | ---: | ---: |
| [screen.py](../../scripts/work/W180/screen.py) | [intervals.json](../../results/work/W180/intervals.json) | 12 additive plants, 39 histogram/no-double controls and the 18-period fixed sweep | 286.565 | — |
| [clock.py](../../scripts/work/W180/clock.py) | [clock.json](../../results/work/W180/clock.json) | 9 plants and 6 matched controls, with at most one clock jump | 422.564 | 398.560 |
| [endpoint.py](../../scripts/work/W180/endpoint.py) | [endpoint.json](../../results/work/W180/endpoint.json) | 6 plants, 48 opening-matched controls, exact endpoint widths, pair certificates and deletion distances | 972.219 | 912.667 |
| [origins.py](../../scripts/work/W180/origins.py) | [origins.json](../../results/work/W180/origins.json) | 6 plants, 2 matched controls and the first free-origin bounds | 546.968 | 510.621 |
| [split_chart.py](../../scripts/work/W180/split_chart.py) | [split_chart.json](../../results/work/W180/split_chart.json) | 6 plants, 6 matched controls and the 22- and 30-rank two-run menus | 662.486 | 574.292 |
| [structure_controls.py](../../scripts/work/W180/structure_controls.py) | [structure_controls.json](../../results/work/W180/structure_controls.json) | 79 global bijections and 39 directed Euler controls | 1124.875 | 1023.831 |
| [origins_packed.py](../../scripts/work/W180/origins_packed.py) | [origins_packed.json](../../results/work/W180/origins_packed.json) | packed replay of all completed thresholds and focused upper-bound trials | 95.156 | 94.647 |
| [digit_charts.py](../../scripts/work/W180/digit_charts.py) | [digit_charts.json](../../results/work/W180/digit_charts.json) | 9 plants, 8 matched controls and 720 physical charts | 39.209 | 39.073 |
| [split_origins.py](../../scripts/work/W180/split_origins.py) | [split_origins.json](../../results/work/W180/split_origins.json) | 6 plants, 2 matched controls and the 3-period joint-relaxation sweep | 165.406 | 164.115 |
| [split_origins_extend.py](../../scripts/work/W180/split_origins_extend.py) | [split_origins_extend.json](../../results/work/W180/split_origins_extend.json) | the remaining 15 joint-relaxation periods and both seed-replayed controls | 790.633 | 783.221 |

The independent physical and literal-arc checks are in [replay.py](../../scripts/work/W180/replay.py). No more than two CPU-heavy processes ran concurrently. The checks generated no Eye plaintext to read. The ten receipts total 1,039,601 bytes.

## Results

### Fixed period menu

The model is `a_m r(c[m,t]) = p[m,t] + k[m,t mod P]` in F83, with a consecutive cyclic plaintext alphabet. For a fixed scale and phase, the allowable key shift must translate every rank in that phase into the alphabet. A cyclic gap of d steps contains d−1 unoccupied residues. Cutting through the largest gap gives the exact inclusive interval width. Pooling is valid only when the phase key and origin are shared. Reflecting the scale preserves width, but the main menu explicitly checked both signs.

The independent physical read reproduced all 1,036 stored trigrams. Canonical lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113. Sorting the nine-body support gave exactly 0–82. The canonical and initial-66-removed arms retained 1,027 and 1,018 cells respectively.

| Period | Independent scales, canonical | Independent scales, initial 66 removed | Common scale, either frame | Pooled, either frame |
| ---: | ---: | ---: | ---: | ---: |
| 65 | 41 | 40 | 42 | 72 |
| 66 | 40 | 40 | 42 | 72 |
| 67 | 41 | 41 | 42 | 71 |
| 68 | 41 | 41 | 42 | 71 |
| 69 | 40 | 40 | 42 | 72 |
| 70 | 40 | 40 | 42 | 71 |
| 71 | 40 | 40 | 42 | 71 |
| 72 | 40 | 40 | 42 | 71 |
| 73 | 40 | 40 | 42 | 70 |
| 74 | 40 | 40 | 42 | 70 |
| 75 | 41 | 41 | 42 | 71 |
| 76 | 40 | 40 | 42 | 70 |
| 77 | 40 | 40 | 42 | 69 |
| 78 | 40 | 40 | 42 | 70 |
| 79 | 40 | 40 | 42 | 70 |
| 80 | 40 | 40 | 42 | 70 |
| 81 | 41 | 40 | 42 | 71 |
| 82 | 39 | 39 | 42 | 69 |

The 30-rank model survived zero periods in all three scopes and both frames. In each frame 13,280 of 13,284 local settings rejected. The four local survivors were all E1 at period 82. All 1,476 pooled settings rejected in each frame. The independent replay verified all 29,520 exact setting widths and tested all 83 starts at each of the 29,512 first rejecting phases.

All 20,704 small-prime interval checks and the seven F83 boundary checks agreed. All 12 supplied-parameter packets and both framings passed their planted scope. Each of the six independent-scale plants required more than 30 ranks at the true period if constrained to a common scale. Each of the six shared plants had exact width 30 in all three scopes at its true period.

| Whole-menu minimum across periods | Canonical Eye | Canonical 39 controls, min / median / max | Initial 66 removed Eye | Initial 66 removed 39 controls, min / median / max |
| --- | ---: | ---: | ---: | ---: |
| Independent scales | 39 | 39 / 39 / 40 | 39 | 38 / 39 / 40 |
| Common scale | 42 | 41 / 42 / 42 | 42 | 41 / 42 / 42 |
| Pooled shared chart | 69 | 70 / 71 / 72 | 69 | 70 / 71 / 72 |

No histogram/no-double control cleared width 30. The pooled minima are descriptive comparisons under a shuffle that protects the leading glyph. The decision uses the exact width-30 bound.

### One discontinuity in the additive clock

| Frame | Allowed jumps per body | Local settings tested | Passing local settings | Largest number of bodies passing at one period | Periods where all nine pass |
| --- | --- | ---: | ---: | ---: | ---: |
| Canonical | None | 13,284 | 4 | 1 | 0 |
| Canonical | At most one, ±1 tick | 3,018,420 | 282 | 3 | 0 |
| Canonical | At most one, arbitrary jump | 108,949,464 | 8,230 | 5 | 0 |
| Initial 66 removed | None | 13,284 | 4 | 1 | 0 |
| Initial 66 removed | At most one, ±1 tick | 2,991,852 | 290 | 3 | 0 |
| Initial 66 removed | At most one, arbitrary jump | 107,986,374 | 10,302 | 5 | 0 |

The two clock engines agreed on all 2,645,559 Eye cut/jump masks, each with 82 scale bits. All 247,776 literal tiny settings agreed and all nine known-clock packets passed in both frames. All six matched controls also had zero periods passing all nine bodies. In the arbitrary-jump menu the control counts of passing local settings ranged from 7,230 to 8,974 for the canonical bodies and 9,168 to 12,008 after the initial 66 was removed. The per-body discontinuity can improve local compatibility and still leaves the nine-body width-30 scope excluded. The common-scale case is a subset of this exclusion. The search keeps the observed glyph sequence intact.

### Long-period endpoint and rejection certificates

| Frame | First period compatible with 30 ranks, independent or common scale | Compatible periods thereafter | Pooled width with a separate phase per absolute position |
| --- | ---: | --- | ---: |
| Canonical | 123 | Every period ≥123 | 66 |
| Initial 66 removed | 122 | Every period ≥122 | 66 |

The endpoint scan covered 83–136 and 83–135 respectively. Both routes agreed on all 87,740 local and pooled widths. The canonical period-83 row reproduced the first eight published body widths and added E5 at 36. Beyond each endpoint the phase groups stabilize, since both framings use local zero and no body repeats a phase. For any earlier period, the pooled condition must still contain each equal-position column. The width-66 endpoint therefore excludes a 30-rank consecutive codebook under any common-origin additive schedule with one common scale. The earlier broad shared-additive screen also reported a no-feedback floor of 66. The separate first feasible periods above concern body-specific phase charts. At each first feasible period only E3 has repeated phases, with 13 observed pairs. The exact local minima there are 21 ranks in the canonical frame and 29 in the trimmed frame. Combining the canonical result with the historical first-eight 1–64 exclusion gives a continuous exclusion through period 122 for that framing. [Luna period 83](../LUNA_BREADTH_CHECKPOINT.md#separate-arithmetic-follow-up-period-83) · [Earlier broad additive screen](../../REPORT.md#eliminated-hypotheses-and-useful-negative-results)

The first feasible periods in the nine opening-matched endpoint controls ranged from 114 to 125 for independent scales and 121 to 127 for a common scale in the canonical frame. After trimming the leading 66 they ranged from 114 to 124 and 120 to 124 respectively. The six endpoint plants passed in their planted scopes.

Within-phase pairs alone reproduced every width-30 local decision for 65–82. The common-scale pair floor was 42 in every period and frame. Across the bodies the pair differences contain all 41 nonzero sign classes. Multiplication permutes those classes, so some within-phase pair has cyclic distance 41 at every scale. Triple support increased a local width in 180 canonical settings and 166 trimmed settings. At every period in both frames, six physical pairs from one body suffice to reject all 41 reflected scale classes, and no subset of at most five differences from one body does. The search examined 30,661,440 candidate subsets. Each signed difference rejects 12 scale classes, so three pairs can reject at most 36. The certificate receipt gives the actual physical body positions for each result. In canonical W1 at period 82 the certificate uses zero-based pairs (5,87), (4,86), (17,99), (7,89), (11,93) and (18,100), with signed difference classes 2, 3, 6, 22, 29 and 39. The independent all-start replay checked 17,712 pair/scale combinations.

| Frame | Fewest deletions under independent scales | Fewest under a common scale | Fewest in the aligned shared chart |
| --- | ---: | ---: | ---: |
| Canonical | 34 | 63 | 343 |
| Initial 66 removed | 31 | 61 | 342 |

These are minima over 65–82 with positions and clocks fixed. For every framing and period, at least one body alone needs 7–15 deletions even at its best scale. The two routes matched at every phase and scale. The original histogram shuffle gave zero pooled minima at or below 69. The 39 shuffles that preserve the first 24 canonical glyphs gave 13 minima at 69 in each frame, with the remaining 26 at 70. This comparison accounts for the tested menu descriptively and leaves the exact 30-rank decision intact.

### Shared chart with independent initial phases

The first search capped on all 36 Eye frame/period minima and all 20 matched-control minima. Both routes agreed with all 720 tiny width decisions, including 358 feasible settings. All six full-size known-origin plants passed both routes in both frames. The original verified interval across the whole Eye menu was 42–69 in either frame. The first search's completed negative thresholds were retained for the separate packed replay.

The packed replay independently exhausted all 36 completed Eye thresholds and all 20 matched-control thresholds. It verified 2,048 lane-mask cases, 240 complete toy search settings and the six plants in both frames. The whole-menu best width with free origins is now certified to lie in **56–66** in either frame. The lower endpoints by period are 56–58. Period 77 admits width 68 and period 82 admits width 66, with every phase replayed from the physical input. The ten tighter upper-bound trials capped. The exact free-origin minima remain UNKNOWN.

### Physical digit orders

All 720 physical remappings produced distinct rank charts. The two independent chart constructions and both feasibility routes agreed. The full Eye sweep comprised 12,960 chart-periods in each framing, each with nine bodies and 41 scale representatives. The identity chart reproduced every original local decision. Nine planted shared charts passed. None of the eight matched packets or the Eye packet had one period and one chart that fit all nine bodies. The common-scale and aligned shared scopes are subsets of this rejection.

| Frame | Chart-periods fitting zero bodies | Fitting one | Fitting two | Fitting three | Fitting four or more |
| --- | ---: | ---: | ---: | ---: | ---: |
| Canonical | 12,264 | 652 | 42 | 2 | 0 |
| Initial 66 removed | 12,126 | 756 | 74 | 4 | 0 |

This tests position permutations of the three base-five digits and one shared permutation of the five digit labels. Wider arbitrary glyph bijections remain outside the exhaustive physical menu.

### One gap in the alphabet

| Ranks in the two-run chart | Distinct shapes | Periods compatible with independent scales | Periods compatible with one common scale |
| ---: | ---: | ---: | ---: |
| 22 | 631 | 17/18 | 17/18 |
| 30 | 755 | 18/18 | 18/18 |

The period results are the same in both frames. Period 65 is the sole rejection at 22 ranks. All pair-only periods have the predicted 22-rank witness. At width 30, the canonical independent-scale arm admits 305–431 shapes per period and the common-scale arm admits 880–23,862 shape/scale settings. After trimming the leading 66 these ranges are 346–433 and 1,682–23,862. The producer and replay agreed at the full chart level over both widths, all periods and both framings.

Even allowing the two arc lengths and the gap to vary from phase to phase, the pooled minimum over periods 65–82 is 58 in both frames. The unmerged absolute-position columns already require 51 ranks in both. Consequently every period rejects the 30-rank cap in the aligned common-chart model with at most two runs. For six matched controls the corresponding endpoint minima were 52–55. All six two-run plants and 168 exhaustive tiny support sets passed the expected checks. The local successes show that contiguity is a material assumption when phase translations are body-specific.

### Stronger null controls for the aligned width

| Control preserving | Distinct packets | Pooled minimum range | Strictly below Eye width 69 | At or below 69 |
| --- | ---: | ---: | ---: | ---: |
| All symbol equalities, one global rank permutation | 79 | 68–70 | 4/79 | 60/79 |
| First 24 glyphs and exact directed transitions | 39 | 69–70 | 0/39 | 10/39 |

Both framings give the same pooled counts. Global relabelling changed 945–1,004 of the canonical cells per packet. Directed trails changed 720–774. The four tiny Euler controls recovered the complete sets of 2, 3, 6 and 1 legal visible words, and no Wilson walk required more than 439 steps on the full controls. Four complete control grids passed the independent replay. The observed pooled width of 69 recurs readily when the controls preserve opening or equality structure.

### Two runs with independent starting phases

The three-period pilot and the 15-period extension exhausted 4,006,725 scale/origin settings per frame, or 8,013,450 across both. With E3 anchored at zero, no setting allows E3, W3 and W4 to fit within two arcs of at most 30 combined ranks in every pooled phase. The arcs could vary freely from phase to phase. Every first rejecting phase was independently replayed by placing the original physical observations at their proposed phases and enumerating the cyclic support splits. The three-body exclusion carries to every superset, so there were zero E4 expansions.

Both prefix-24 matched controls completed the same menu in both frames and also had zero three-body supports. The first matched packet passed the same exhaustive rejection replay. All six known two-run, free-origin plants passed the supplied-parameter test in both frames. This closes the joint 30-rank relaxation for 65–82 with one common scale. Individual body-specific phase charts can still fit a split alphabet as shown above.

## Limits

The primary result fixes the canonical triangular glyphs, sorted F83 ranks, affine multiplication, local advancing clocks, and an alphabet embedded in at most 30 consecutive cyclic ranks. The support reasoning covers independent phase translations within a body and independent rotations of the initial body phases. Reversing any body only permutes its phase groups in the independent-chart scope. The one-jump follow-up allows one discontinuity per body with the observed cells kept in order.

The common-origin and independent-origin bounds have different phase-sharing assumptions. Width ≤30 is impossible in both because it already fails for independent phase charts. Geometric survivors at long periods or under more flexible alphabets leave language and the actual cipher unknown. Nonadditive rules, alternate triangle traversals, arbitrary glyph relabellings used as cipher charts, two or more clock discontinuities and nonconsecutive alphabets beyond the tested relaxation remain open.

All Eye evaluations were support tests. There was no language selection, no readable output and no owner recovery-gate run. The stronger null comparisons were registered after the original result and are descriptive.

## Next

The fixed 30-rank question is resolved under the tested assumptions. The remaining numerical question is the wider free-origin minimum. Period 82 is the first place to try an exact bound within 56–66 by pruning with pairwise rotation compatibility before intersecting all nine bodies, with an independent branch-order replay. Estimated cost is 45–60 minutes.

WORK_SUMMARY id=W180 verdict=NOTHING readable=no gate=none eye_data=yes minutes=61
