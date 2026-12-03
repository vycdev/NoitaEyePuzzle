# W162 — Test whether glyph-pair alternation travels across copies (Codex worker, GPT-6.2 Sol, 2026-12-03 19:49:25–20:22:43 UTC)

## Result

The Eye corpus supplied zero eligible glyph-pair transports after all openings and registered copy cells were masked. Both nulls preserved eligibility, so an Eye rank statistic and p-values were undefined.
Pooling regions and allowing cross-row repeat evidence again yielded zero eligible transports. Even dropping the repeat requirement left three projections, all from E3/E4.
The rank test flagged 24/24 plants when the full six-role profile matched, and 0/24 ordinary controls. Three independently forced cycles qualified only with eight synthetic dyads under the matching test.
Verdict is UNCLEAR. The existing atlas and held-out occurrences leave the proposed order transfer unmeasured.

## Test as fixed before running

Protocol written 2026-12-03T19:51:40Z, before opening either derived message file or running controls. W162 tests I2136-2. The earlier strict-pool test screened all 3,403 glyph pairs in eight reused bodies and found 10 that always alternate, implying at least 78 shared pools under that strict model. W162 measures local excess alternation transported by atlas maps at disjoint cells. The targeted ledger and map searches found no completed instance of that held-out test. [Idea check](../check/CHECK_2136.md) · [Atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md) · [Strict-pool result](../../data/research-map.json#L5742)

- Use the exact 18-row public atlas export, `results/eye_passage_context_atlas_20261029/ATLAS.json`, and the two named derived files. Body position zero is framed index one, after the marker. In E1,W1,E2,W2,E3,W3,E4,W4,E5 order use the atlas's fixed opening cuts 24,24,24,5,9,5,20,20,20. Mask the union of **all** atlas core intervals on each body and its opening. Compare two fixed regions, body offsets below 60 and offsets at least 60. A projected transition may skip masked cells within one region.
- An arrow needs at least two aligned occurrences in the same registered row. Form distinct arrow pairs only within one row, preserving its bijection. Deduplicate identical two-arrow transports within each oriented body pair and region. Other rows of the same body pair may coexist as separate local maps. Each leg needs both glyphs and at least four total projected cells. For counts `a,b`, the exact random-order expectation is `2ab/(a+b)`, since each consecutive projected slot pair differs with probability `2ab/((a+b)(a+b-1))`. The score is observed changes minus this expectation.
- In each body-pair/region stratum, rank the scores separately on the two legs across jointly eligible transports. Use centered unit-interval ranks (midrank divided by `n-1` after zero-based ranking, minus one half). A singleton stratum contributes zero. Average rank products within strata, average available strata within each body pair, then average the available body pairs equally. Calculate exact rational scores, including equality at the tail cut.
- Null M uses 399 independent shuffled recipient maps. For each body-pair/region, permute the distinct images of its repeat-supported arrows within target occurrence-count bins 1, 2 and 3+. Fix zero-count images. Apply one permutation to all rows in that stratum so overlapping/nested maps retain their dependencies. Regions have separate bin constraints. Null S uses 399 independent draws of uniform within-segment permutations of free cells. A segment is a maximal contiguous free run within a region. Shuffle each segment, then reject the entire body draw if it creates any adjacent double, including across fixed-mask or region boundaries. Use a 10,000-attempt cap per body draw, with cap yielding UNKNOWN for that null. Hold all masked labels and the exact histogram of each free segment fixed. Compare the same omnibus statistic to each null with the inclusive tail `(1 + count(null >= observed))/400`.
- Use 24 paired synthetic positive and ordinary no-double controls, four in each of six atlas geometries P01, P03, P06, P07, P08 and P09. Hold the full atlas masks and opening cuts on their two legs, and use only the focal core to supply the synthetic map. Plant six repeated latent roles in that core, with roles 0 and 1 designated as the alternating pair. The other four supply rank comparisons. Draw independent per-leg charts, one-to-one on the 83 labels, and add unrelated no-double filler from the other roles. In each leg select 12 positions in the earliest free segment with at least 12 cells in the shared region (prefer early when both legs qualify). Hold both positions and role counts fixed between arms. In positives implant the role projection `012031425354` with independent forward/reverse choices on the two legs. The chosen roles give ABAB or BABA. The controls independently shuffle the same multiset on each leg, rejecting adjacent doubles on the physical carrier. The four additional arrows and matching strength across the full projection are favorable synthetic conditions. A fixture with only two supported arrows yields a single pair and cannot support within-stratum rank inference.
- The menu has one primary statistic, 18 fixed rows and two fixed regions. Both tails must be at most .05 and the statistic must be positive. For synthetic flags require at least eight distinct eligible transports in the single supplied body pair and the same tail/statistic rule. Qualification means at least 18/24 positive flags and at most 2/24 ordinary-control flags. For the Eye comparison also require eight **distinct** eligible transports across two vertex-disjoint body pairs, each contributing at least one, independent of which region admitted them. Score the Eye comparison even if the calibration fails so it can produce a support receipt. Call SIGNAL only if calibration, Eye support, and both Eye tails pass. Adequate support with a qualified screen and no dual-tail pass gives NOTHING for this test. Insufficient support or failed calibration gives UNCLEAR.
- Seeds 1620100–1620123 for the paired carriers, 1621000 plus twice the corresponding cohort index for positive nulls, the next seed for its ordinary control, and 1622000 for the Eye nulls. Split each null stream into map and sequence generators by drawing two separate 64-bit seeds. Replay all Eye transports by explicit position and audit every null margin independently. Use the script's standard-library RNG on the available Python 3.9.6.

Owned paths are this note, `scripts/work/W162/`, `results/work/W162/` and `generated/work_W162/`. Research reads are limited to the task/rule/brief/data notes, targeted ledger and map entries, the public atlas and its definitions and row schema, corpus conventions, and the two named derived files. This is a structural screen with no plaintext or key recovery.

### Follow-up A, support under two prespecified relaxations

Fixed 2026-12-03T19:56:14Z after generating the strong synthetic controls and before reading either derived Eye input. Check three additional variants of the primary eligibility menu. A1 pools the regions, A2 accepts arrows repeated across rows of the same oriented body pair, and A3 combines the two. A cross-row arrow requires two aligned supports sharing neither source nor target position. Both arrows must still co-occur in an atlas row. An overlapping atlas row cannot contribute a second copy of the same evidence. Openings and every registered cell remain masked. Count unique transports and the best union across two vertex-disjoint dyads, keeping the minimum of eight. Decompose failures into absent glyphs and fewer than four cells after both glyphs are present. Independently enumerate row arrows and projected positions. Where support exists, use one omnibus rank-product statistic and the same 399 draws per null, with seeds 1622100, 1622200 and 1622300. Preserve the primary histogram segments, including the cut at 60, even when the scoring pools the regions. A positive result in this three-entry follow-up menu requires the disjoint support minimum and both inclusive tails at most .05/3. A1–A3 do not change the W162 primary grade.

The follow-up also reports two exact support bounds. Dropping the four-cell floor while keeping all four glyph presences tests the count penalty. Admitting every explicitly mapped pair within a row and pooling both regions, while preserving the original exclusion mask and four-cell floor, tests the contribution of repeat anchoring. These are counts only. There is no statistical claim or p-value for either relaxed bound.

### Follow-up B, independently planted alternation

Fixed 2026-12-03T20:01:46Z after the primary result and before generating the new cases. The primary positive matched the entire six-role rank profile across the two legs. Test a weaker, more literal mechanism using 96 fresh matched four-arm blocks, 16 per primary atlas geometry. Retain the six core arrows, independent charts, filler, 12 sites, and two occurrences per role in each leg. Independently sample the two leg projections in each arm, uniformly from multiset permutations with no physical adjacent doubles and with the first 0, 1, 2 or 3 of the disjoint role pairs (0,1), (2,3) and (4,5) forced to alternate. No other relative order is shared on purpose. Rejection caps at 10,000 attempts per leg. Use carrier seeds 1623000 + block index, arm seeds 1624000 + 4 × block index + arm, and null seeds 1625000 + 4 × block index + arm. Use the same primary positivity, support and two 399-draw tails on each instance. An arm qualifies at 72/96 flags if arm zero has at most 8/96. All three arm rates are reported. This four-arm synthetic menu does not regrade the primary or Eye observations.

Replay the chosen projections and every null margin. Also enumerate all 720 six-role recipient permutations per instance. This exact map tail includes the identity and adapts to ties. Report the exact-map-and-sampled-segment flags alongside the fixed Monte Carlo flags as a randomization-resolution check. Report caps explicitly.

### Follow-up C, how much held-out support the margins supply

Fixed 2026-12-03T20:01:46Z after the primary result and before any randomized support controls. Keep the actual atlas maps, union mask, opening values, and held-out equality patterns and lengths. Across 999 new draws per arm, independently rename held-out glyphs within each body using (C0) an unrestricted permutation of its 83-glyph alphabet and (C1) a permutation within exact glyph frequency in the body's fixed cells, including the opening. Reject each complete body draw with an adjacent double, at most 10,000 trials. C1 also preserves the multiset of full-body glyph frequencies. Within-body order and equality are preserved in both arms. Use seeds 1626000 and 1626001.

For each arm report the count distribution, exact observed-zero frequency and disjoint-eight support rate, separately for the primary and A3. Record an inclusive lower-tail rank for zero with denominator 1,000 as a descriptive diagnostic. The two support menus and two control arms are fully reported. This changes which frequencies are associated with atlas arrows and diagnoses the source of the support failure. It does not test transfer of order or qualify a cipher signal. Replay every map, mask, physical adjacency and eligibility count independently. A completed simulation below 5% disjoint-eight support in both arms is evidence that this geometry is a poor venue for a rank-transfer test under the declared support controls.

### Follow-up D, minimum extra sightings in an optimistic support model

Fixed 2026-12-03T20:05:25Z before running the support-cost calculation. Keep A3's atlas arrows, original mask, unsplit held-out counts, four-cell floor and disjoint-eight rule. Allow a hypothetical added sighting of any glyph on either leg outside all masked cells. The cost is the number of such sightings. Added sightings are independent integer counts. Ignore whether a new carrier can realize all these sightings, their order, and any no-double constraint. The result is a lower bound on usable new context under these fixed maps.

For each oriented body pair, find the least cost to reach each threshold from one through seven supported transports. Enumerate unions of minimal per-edge addition bundles in nondecreasing cost, with a cap of 50,000 settled states per body pair and cost ceiling 20. Costs beyond a cap remain UNKNOWN. Combine the two per-body-pair costs only for vertex-disjoint dyads, counting at least one transport per dyad and eight in total. Independently validate the minimal per-edge bundles by bounded direct enumeration, reproject the final count witness through the atlas maps, and check global minimality by separate budget-limited feasibility on every qualifying split below the best witness. Cap independent feasibility at 300,000 states total. If the second route caps, report an independently verified witness and the remaining lower-bound gap. This is a count calculation, with no cipher fit or statistical tail.

### Follow-up E, a statistic targeted at a few cycling pairs

Fixed 2026-12-03T20:08:59Z after the new B flag counts and before the next synthetic draws. B asks for broad rank concordance. For a known number `k` of disjoint planted pairs, count the size-`k` matchings in the graph of pairs that alternate on both legs. This is proportional to the conditional likelihood ratio for the B-style plant that chooses a uniformly random size-`k` matching and forces its cycles on both legs. Given the 12 sites, equal counts and no doubles, role symmetry makes the two conditioning probabilities the same for every matching of a given size. The observed pair remains anonymous. Fixed planted pairs have the same score distribution as uniformly chosen pairs under a shared permutation of the six role names.

Use 192 fresh four-arm blocks, 32 per atlas geometry, with the B carrier and chart law. Carrier seed 1627000 + block, plant seed 1628000 + 4 × block + arm, and site-null seed 1629000 + block. Exact map nulls enumerate all 720 recipient renamings. An additional 399 site-conditioned null pairs per block independently order the two role multisets at their original sites, rejecting physical doubles. These site draws are shared across the four matched arms. Report supplied-`k` tests at .05 on both inclusive tails. For unknown `k`, try `k=1,2,3` and require both tails at most .05/3 for the same positive statistic. Qualify an arm at 144/192 or more with at most 16/192 ordinary-control flags. For the supplied-`k` comparison, apply the same null limit separately at each fixed `k`. Independently read the paired occurrence positions, count graph matchings by vertex recursion, replay the site draws and recalculate both tails. Report this as a synthetic alternative only.

### Follow-up F, independent body-pair replication

Fixed 2026-12-03T20:13:42Z after the B replay and before the E result or any F draws. Individual pairs can have little evidence even with a statistic tuned to the plant law. Test 128 fresh panels, each with eight independent synthetic dyads using the six atlas geometries in a fixed cycle. Every dyad has two fresh carriers and separate charts. Test prefixes of two, three and eight dyads. Three is the maximum vertex-disjoint dyad count possible in the 18-row atlas, before any projection filter. Use the same no-cycle and one-, two- and three-cycle arms, and three matched controls that independently rename the right-leg held-out role order of each cycling arm before scoring. The six required glyphs stay segregated from filler, so this preserves their histogram, the individual cycling strength and the no-double carrier. Set `i = 8 × panel index + dyad index`. Carrier seed 1630000 + `i`, arm seed 1632000 + 4 × `i` + arm, crossed-control seed 1637000 + 3 × `i` + arm − 1, and site-null seed 1641000 + `i`.

For each fixed `k`, multiply E's matching counts over the included dyads. Under the declared independent common-`k` model the product is proportional to the joint conditional likelihood ratio. Calculate the exact independent map tail by multiplying the per-dyad discrete distributions, and the second inclusive tail from 399 joint site-null replicates. Count a flag if a single positive score passes both tails at .05/9, covering all three `k` tests and all three dyad counts. An arm qualifies at 96/128 or more if all four control arms have at most 10/128 flags at that dyad count. Compare independent convolution and graph-counting routes, and replay the physical constraints for every dyad and site draw. This is a feasibility study under supplied repeated maps and counts, with no change to the Eye gate or statistic.

## What was run

The first Eye invocation stopped at its preflight because an assertion placed common body opener 66 at framed index zero. The CSV confirmed that the nine framing glyphs differ and 66 is at framed index one. I corrected the index in the assertion before any Eye projections, ranks or nulls ran. The predeclared `values[1:]` slicing and all test settings were already correct and stayed fixed.

Commands below use `python3 -B` from the repository root and script paths under `scripts/work/W162/`. Create `generated/work_W162/` and `results/work/W162/` first in a fresh checkout. The available Python was 3.9.6. The code used its standard library and at most two CPU-heavy processes. The original protocol, code and synthetic result were hash-checked against the [pre-Eye receipt](../../results/work/W162/pre_eye.json). The generated logs were verified and removed from the Git-visible worktree after replay. The [reproduction receipt](../../results/work/W162/reproduction.json) records their sizes, compressed and uncompressed hashes, and commands.

| Stage | Command arguments | Scale and measured wall runtime |
| --- | --- | --- |
| Primary synthetic | `transport.py synthetic`, `replay.py synthetic` | 48 two-body pairs, 19,152 draws per null and 48 independent replays. 40.0 s generation and 100.6 s replay. |
| Primary Eye | `transport.py eyes`, `replay.py eyes` | Nine bodies, 18 atlas rows, 399 draws per null, 1,036 physical trigrams independently recoded. About 1.4 s generation and 1.1 s replay. |
| A | `support.py` | Five scope censuses including the primary and all-arrows bound. The two independent position routes agree. About 0.4 s with full candidate ledger. |
| B | `power.py 0` and `power.py 1` | 384 pairs, 153,216 draws per null and 276,480 exact recipient permutations. Generation 171.6 and 160.9 s, replay 344.0 and 347.2 s, in two overlapping shards. |
| C | `coverage.py` | 1,998 renamed sheets across two arms, all independently replayed. 14.1 s. |
| D | `sightings.py` | Eight dyads and 111 local addition menus. Independent search checked 624 split/budget assignments. 170.6 s. |
| E | `matching.py` | 768 pairs, 76,608 shared site draws and 552,960 exact map permutations. Generation and independent replay took 42.2 s. |
| F | `joint.py` | 128 panels, 1,024 independent dyads, 408,576 shared site draws, exact map tails by two convolution routes. Generation and replay took 279.4 s. |

## Results

### Eye support and matched controls

The 18 atlas cores occupy 363 distinct body cells. The 151 opening cells are disjoint from these cores and the mask leaves 513 cells, of which 299 are in a body that appears in the atlas. The primary produces 109 distinct co-attested arrow pairs. Across two regions this gives 218 candidate projections, each missing at least one of the four required glyphs. Both nulls completed and preserved those empty eligibility strata. The independent physical trigram replay, pairwise equality checks, masks and 798 null draws agree. It also checked the expectation against 8,166 explicitly enumerated binary orders. There was no selected plaintext output. [Eye receipt](../../results/work/W162/eyes.json) · [Physical and null replay](../../results/work/W162/eyes_replay.json)

| Arrow menu and regions | Candidate transports across regions | Both glyphs present on both legs | At least 3 cells per leg | At least 4 cells per leg | Most eligible transports across two disjoint dyads at floor 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primary, split regions | 218 | 0 | 0 | 0 | 0 |
| A1, original repeat support, pooled | 109 | 2 | 0 | 0 | 0 |
| A2, cross-row repeat support, split | 222 | 0 | 0 | 0 | 0 |
| A3, cross-row repeat support, pooled | 111 | 2 | 0 | 0 | 0 |
| All mapped arrows, pooled, count bound | 3,790 | 53 | 20 | 3 | 0 |

The annotated position ledger spells out all 218 primary candidates and 111 A3 candidates, including their masked-out glyph deficits. The two A3 candidates with all four glyphs belong to E3/E5 and E4/E5 and both have a leg of only two cells. A1–A3 therefore had no null tail to score. All three four-cell transports in the all-arrow bound belong to E3/E4. [Support and position replay](../../results/work/W162/support.json)

| C support null | Primary zero count | A3 zero count | Pass disjoint-eight support, either menu |
| --- | ---: | ---: | ---: |
| C0, unrestricted name permutation | 998/999 | 987/999 | 0/999 |
| C1, fixed-cell frequency classes | 999/999 | 999/999 | 0/999 |

The inclusive zero ranks were 999/1,000 and 988/1,000 in C0, and 1,000/1,000 in C1. The observed absence of support is common under both controls. These controls replayed 1,998 entire sheets and their no-double boundaries. [Held-out support controls](../../results/work/W162/coverage.json)

In the optimistic added-count model, reaching the required eight transports needs exactly **13 targeted extra sightings**. The witness allocates five to E3/E5 for two eligible transports and eight to E4/W4 for six. Independent search checked every feasible split below that cost using 96,919 states and verified all 111 per-transport menus by enumeration. The local search for seven W1/E2 transports capped at 50,000 states and remains unresolved. The separate global certificate proves the stated minimum. It gives a count bound for A3's fixed charts. Order and realizability of added sightings are outside that calculation. [Sightings certificate](../../results/work/W162/sightings.json)

### Instrument sensitivity

Under the strong primary plant, all 24 cases had 15 eligible transports and score 3/40. The map tail was 1–4/400 and the segment tail was 1/400 in each. Ordinary no-double controls flagged 0/24. This qualifies the exact setup with a shared full rank profile. [Primary plants and controls](../../results/work/W162/synthetic.json) · [Synthetic replay](../../results/work/W162/synthetic_replay.json)

| Independently forced pairs on both legs | B rank test | B exact map tail plus sampled order tail | E matching test, true size supplied | E matching test, size chosen from three |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1/96 | 1/96 | 0/192 at each size | 0/192 |
| 1 | 3/96 | 3/96 | 0/192 | 0/192 |
| 2 | 7/96 | 6/96 | 6/192 | 1/192 |
| 3 | 7/96 | 7/96 | 6/192 | 3/192 |

The B and E selective plants each fell below their qualification counts. B's exact map alternative changed one grade in the two-pair arm. E's site-conditioned matching statistic targets selective cycling directly, but a single dyad with six supplied arrows rarely distinguishes it from both nulls. All cases completed. [B shard 0](../../results/work/W162/power_0.json) · [B shard 1](../../results/work/W162/power_1.json) · [Matching calibration and replay](../../results/work/W162/matching.json)

With six labels, the numbers of distinct matchings of sizes one, two and three are 15, 45 and 15. When the observed score is exactly one shared matching, there is at least one source matching and one target matching of that size. A uniform recipient permutation maps the target matching to that source matching with probability 1/15, 1/45 or 1/15, respectively. Each event ties or beats the observed score. Thus an isolated shared matching cannot pass E's adjusted map tail of .05/3 at this geometry.

| F independent dyads | 1 forced cycle | 2 forced cycles | 3 forced cycles | Ordinary | Independently renamed controls, 1 / 2 / 3 cycles |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | 0/128 | 0/128 | 8/128 | 0/128 | 0 / 0 / 1 of 128 |
| 3 | 0/128 | 5/128 | 30/128 | 0/128 | 0 / 0 / 1 of 128 |
| 8 | 3/128 | 44/128 | 127/128 | 0/128 | 0 / 2 / 0 of 128 |

Only the three-cycle plant at eight dyads qualified. Every arm kept the same counts, physical no-double constraints and supplied chart structure. The crossed controls retain cycles within both legs and alter their correspondence. The full Eye atlas offers at most three vertex-disjoint dyads even before masking and projection. The only rows with six repeat-supported arrows are P03, P09 and P18, which can supply at most two disjoint dyads. The qualifying synthetic rung therefore requires more replicated chart evidence than this atlas contains. [Replication results and replay](../../results/work/W162/joint.json)

## Limits

The atlas coordinates and arrow support are already selected from the Eye corpus. Only ordering at cells outside every atlas core and opening is held out. The controls condition on geometry, and the synthetic panels use cleaner and denser repeated-arrow coverage than is available in the Eye data. The B and E results limit the power of those instruments in the tested selective plants. Other cycle laws, chart boundaries and plaintext remain unresolved. No fitted key, decryption or owner recovery gate was run.

Work ended before the hour after completing the six follow-ups and their independent checks. The fixed atlas provides no count-eligible transports under any repeat-supported variant, and the replication benchmark measures the additional evidence needed for a selective test. Further order permutations of the admitted Eye cells would leave all eligibility counts fixed.

## Next

If independently registered material becomes available, first verify repeat-arrow co-occurrence and projectable counts in disjoint dyads, then calibrate a selective-cycling test on its actual support margins. About 30 minutes for the support census and 45 minutes for calibration.

WORK_SUMMARY id=W162 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=33
