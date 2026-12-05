# W344 — Look for one supported copy-affiliation switch within a panel (Codex worker, GPT-6.2 Sol, 2026-12-05 01:57:11–02:15:59 UTC)

## Result

The 18 registered atlas passages yielded ten panel-local overlap components. None of the 34 native cuts left a whole component on both flanks.
No panel had more than three distinct registered donors, and none had two West donors. The switch rule was unattainable on this catalogue, with all 399 reference scores tied at zero.
The fixed synthetic selector found 21 of 24 planted switches and called 9 of 24 stationary controls. It failed the specificity requirement.
An exact reference qualified on fresh supplied registrations, including short windows on the real panel geometry. A single continuous source also reproduced all registered evidence in 24 fresh synthetic switches.
The result leaves a switch in the Eye Messages unresolved.

## Test as fixed before running

Registered 2026-12-05T01:58:42Z, before opening either derived Eye file or generating plants. The allowed target inputs are the two derived Eye files and the 18 passage rows in the published atlas. The independent replay also uses the exact archived `ATLAS.json`. Use all nine panels in natural order. Drop framed trigram 0 and use zero-based half-open canonical body coordinates. Exclude aligned cells when either endpoint is in body [0,24). Define native cuts by the first canonical trigram of every noninitial physical row pair, in body coordinates. Every native interior cut is in the menu even when it has zero eligible components. [Data conventions](../../data/README.md) · [Passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md)

Require a valid injective relabelling on the clipped aligned leg. An arrow has repeat support when it has at least two aligned occurrences left after clipping. Keep supported rows only. For each nominated panel, join overlapping registered intervals on that panel, with touching half-open intervals kept separate. The component retains every donor relation and its distinct aligned repeat cells, unioned across rows. The interval hull of the registered legs determines its position relative to each cut. A hull crossing the cut gets no vote. A component confined to one flank votes +1 if all its donors are East and −1 if all are West. A component with donors on both geographic sides gets zero votes and supplies no supporting donors. Thus a repeated arrow never supplies an extra component vote and a mixed component cannot be split among donors.

For each flank use the mean of its nonzero votes. The signed change is the after mean minus the before mean. Require opposite nonzero flank signs and at least two voting components and two distinct donors for each flank's majority affiliation. Independently of donor labels, withhold the strongest component for each nominee, as measured by its number of distinct pairs of aligned repeat cells, counting each donor separately. Break ties by earlier hull, then registered row IDs. In training, evaluate every cut without its votes or donors. Select the greatest absolute eligible change per nominee, breaking ties by the earlier physical boundary. Forecast the withheld sign from the appropriate training flank and require the withheld component to lie wholly in that flank and cast that sign. At the selected cut repeat the statistic on the full panel and after deleting each one of its components. Require the same orientation and the component/donor floors in each rerun, including the strongest deletion. The score for the panel is the minimum absolute change over these reruns. Score failed nominees as zero. Compare all nine nominees by this robust score, breaking positive ties in natural order. Preserve the full cut traces and the failure reason. The strongest component's geographic sign never selects the cut within its panel.

For the conditional reference use 399 uniform random rankings of the nine panel names from Python's `random.Random(344399)`. For each nominee drop its name and assign East to the first four donors for an East nominee and the first five for a West nominee, with the rest West. Sharing the rank order across nominees retains the same permutation draw for the full menu and preserves each nominee's original donor-group counts. Recompute the complete selector. The inclusive upper tail is (1 + controls scoring at least as high as the Eye score) / 400. A zero score gives a degenerate tail of 1 and an exposure failure when the component/donor floors cannot be attained. A lead needs an eligible Eye cut, tail ≤.05, and successful synthetic qualification.

Use 24 paired artificial packets from seeds `34424000+i`, i=0..23. Cycle the nominated panel in natural order and alternate orientation. Use 12 artificial 28-trigram row pairs per panel, including the frame, and one shared 24-cell body opening per pair of packets. Place the switch at native pair index 5, 6 or 7, cycling by case, with four disjoint registered windows before it and four after it. Use lengths 25–27 with 3–7 explicit repeated labels, separated from the opening. Use independent source streams A/B. The positive nominee follows A before and B after, with its eight window donors assigned by geographic stratum and at least three distinct donors per flank. Use independent 83-label panel relabellings. The paired stationary nominee follows A throughout. Rearrange the same donor-leg inventory uniformly over the eight target slots, preserving lengths and repeat profiles per target slot, donor leg starts and each donor's participation count. Use registered matches in both arms, and equal physical boundaries and opening. Keep no-double bodies. This tests switch localization given supplied registration and supports, with the no-switch control allowing chance geographic runs. Grade ≥18/24 correct nominees within one physical boundary and ≤2/24 any switches in no-switch controls. Call a positive when its structural selector returns a candidate. The .05 tail threshold applies to the Eye result. No decryption is attempted.

Read both Eye representations independently, rebuilding physical triangles from JSON rows and comparing to a CSV analysis. Parse the printed table for the main run and the archived receipt for replay. Verify all repeated arrows with explicit equality pairs and all components by transitive closure over occupied cells. Recompute every cut, deletion and reference maximum with a separate tally and selector. When geometry blocks the test, report exact per-panel component and donor counts and which floors fail even under favorable labels.

The targeted ledger/map search (`copy-affiliation`, `counter-affiliation`, `exemplar switch`, `repeat-supported arrow`, `I2133-4`, `I2267-5/-10/-11`) found no exact prior test. W090 uses literal same-clock quartets and rooted tree moves, W160 links repeated columns across catalogues and audits E4/W4 equality dependencies, and W269 masks registered legs to classify whole-panel transition outliers. The atlas itself documents overlap. W344 changes the observable to within-panel donor affiliation across native cuts, keeping registered repeat anchors and withholding overlap-collapsed evidence. [Gather 2267](../gather/GATHER_2267.md) · [W090](WORK_W090.md) · [W160](WORK_W160.md) · [W269](WORK_W269.md)

### Follow-up 1 — Exact probability of geographic runs in stationary plants

Fixed 2026-12-05T02:02:40Z, after the 21/24 positive and 9/24 stationary counts, before enumerating any donor ordering. For each of the 24 original carriers enumerate the exact uniform donor-slot law that generated its stationary control. Treat different registrations from the same donor as distinguishable. Use the complete selector. Record the histogram of robust scores, finite false-call probabilities under the original decision, and the exact probability of at least nine calls out of 24 under independent case orderings. Independently enumerate named permutations on a distinct-donor geometry and a repeated-donor geometry to verify multiplicities and match all carriers using the replay selector. A tail below .05 would make the nine-call count unusual even for this control law. A tail at least .05 makes it compatible with the planted exposure design.

On fresh paired cases i=24..47 under the same generator, make one prespecified synthetic-only change. Require a structural call and an exact inclusive tail at most .05 under that carrier's stationary donor-order law. Retain the same 18/24 and 2/24 qualification criteria. This assesses whether calibration against geographic runs repairs the synthetic specificity failure. It does not change the original decision or provide an additional Eye selector.

### Follow-up 2 — Exact exposure ceiling for new registrations

Fixed 2026-12-05T02:02:40Z before the Eye cut menu was scored. A future registry using only fully post-opening legs of width at least 25 can have at most floor(flank length / 25) independent nonoverlapping components in each flank of a native cut. Compute this ceiling for every panel and cut independently of the current atlas. Compute the largest width allowing two and three components per flank, and the number of cuts attaining each floor at width 25. Three per flank is necessary when every single deletion must still leave two. Repeat the bound for an append-only registry by adding optimal width-25 packings in gaps left by the existing components. Use all registered component hulls as occupied, including mixed or straddling ones. Treat any existing components wholly in a flank as available in this optimistic geometry calculation. Construct interval witnesses and verify them by a separate placement search. If the bound fails anywhere, it rules out qualification by widening the menu at the stated width and geometry even if every added registration were valid and optimally labelled.

Added 2026-12-05T02:03:29Z after the native cut census and before the expanded diagnostic. Exhaust every non-native integer cut using the same atlas. Report any cut having at least one fully separated component on each flank, and whether even the weakened criterion of one opposite nonzero vote on each flank can be attained. These counts distinguish obstruction by physical boundaries from obstruction by donor affiliations.

### Follow-up 3 — Copy switch versus geographically structured donor exposure

Fixed 2026-12-05T02:02:40Z before testing the stationary alias. On the fresh carriers from Follow-up 1, treat the whole focal body as a single stationary source tape. For every registered donor, constrain one bijection across all of its copied windows, extend unused labels in sorted order, and regenerate each registered donor leg from the one source. Preserve openings and all observed donor background cells. Check actual cell equality as well as equality of every selector input and verdict. Count observationally identical one-source witnesses and how many still pass the calibrated synthetic call. One exact alias suffices to show that registration, side ordering and the selector do not identify a source change against this broader stationary-source law. This control deliberately keeps geographic exposure clustered and addresses source attribution, separate from the uniform donor-order tail.

### Follow-up 4 — Short-window exposure and tied permutation resolution

Fixed 2026-12-05T02:08:17Z after the width-25 ceiling, before generating short-window packets. For a focal panel with exactly six single-donor components, three distinct donors before and three different donors after, count the conditional side assignments yielding the maximal score 2 when the native geometry and holdout otherwise qualify. Do the same for seven components with distinct donors, four on one flank and three on the other. Compare the exact lower bound on the inclusive complete-menu tail to .05. Derive the bound combinatorially and independently enumerate all fixed-count local label assignments. Also compute the largest possible qualifying width with 4/3 packing at each real panel's native cuts using lengths and cut coordinates alone.

Generate 24 fresh paired controls with seeds `34484000+i`, reusing only the Eye panel lengths and native cut coordinates. Each packet has one East and one West focal panel, rotating in natural order with the designated switch panel alternating. The other seven panels each provide one registered leg to each focal panel. Use seven width-8 windows per focal panel, with 4 East donors on one flank and 3 West donors on the other. Enumerate legal placements in both temporal orders with the flanks packed against the cut and choose uniformly. Use two independent reference tapes mapped through one focal chart for the designated switch, and one continuous tape for the stationary focal panel. Randomly order its seven donors. The paired null uses a continuous reference tape for both nominees and uniformly reorders the target's seven donors, sharing physical exposures, repeat widths and the same 24-cell opening. Use two or three supported labels per window and register a redundant length-6 subwindow with the same repeat anchors for each. Check that the added registrations leave candidate scores and independent component counts unchanged. Other panels have two registered components at most. Require ≥18/24 correct calls within one boundary and ≤2/24 false calls. A call requires an eligible positive score and an exact inclusive complete-menu tail ≤.05.

Leave one unregistered cell between successive width-8 windows and adjacent to the cut to allow no-double joins. Both focal nominations use one registered donor slot at 25 or 35 on every nonfocal panel. The separate geometric maximum assumes no mandatory spacer and is an optimistic bound.

Compute the exact tail over all nine-name rank orders with the same per-nominee donor count conditioning as the primary control. For efficiency lump rank orders by their unordered first four names and ordered fifth and sixth names. Each block contains 4! × 3! full rankings and suffices to assign donor sides for either type of nominee. Check the exact score histogram against all 9! named rank orders on the first positive and first no-switch packet and cross-check every local mask score with the independent selector. This is a supplied-registration test. It measures feasibility when many short windows have already been independently registered. It does not search for new Eye windows.

### Follow-up 5 — Minimum additional exposure at width eight

Fixed 2026-12-05T02:12:02Z after the short-window plants and before this calculation. First count the distinct currently registered East and West donors of each panel, ignoring cuts and overlap. Two donors of each side imply at least four distinct donors overall, including under arbitrary reassignment of sides. Then retain every existing component and pack additional width-8 windows in its free focal gaps, granting each new component one arbitrarily chosen donor on its intended geographic side. No usable donor coordinates or relabelling are assumed. For every native cut and both orientations, find the least number of disjoint additions such that, including after any single deletion, both flanks keep their opposing majority, each with at least two components and two different donors. Break equal-size ties by the fewest previously unregistered donor identities. Exhaust donor multisets and independently check the optimum by enumerating each donor's multiplicity class 0, 1 or 2+. This lower bound ignores the trained cut selector and permutation significance. An impossible cut fails even with free donor assignments. A feasible cut gives only a geometric and donor-count witness for this restricted extension.

## What was run

Run the following with Python 3.9.6 from the repository root. The exact seeds and menus appear above. The only overlap between CPU-heavy jobs was the paired geometry and donor-order checks. No external files were written.

| Invocation following `python3 -B scripts/work/W344/` | Complete scope | Command time |
| --- | --- | ---: |
| `screen.py calibration` | 24 switch and 24 stationary packets, 99 panel/cut entries per packet | 1.84 s |
| `screen.py eye` | 18 atlas rows, 34 cuts, 399 conditional references with 34 cuts each | 0.36 s |
| `replay.py` | 3,108 physical eyes, 1,036 framed trigrams, 18 complete maps, 36 legs, 13,600 Eye and reference cuts, 4,752 calibration cuts | 2.16 s |
| `geometry.py` | 34 native cuts, every post-opening non-native integer cut, 6,118 append packing checks across widths | 0.86 s |
| `ordering.py` | 48 pairs, 10,710 assignment classes checked by both selectors, 2 × 8! named orders for class weights, 24 stationary-source witnesses | 24.99 s |
| `short_windows.py` | 24 fresh pairs, 2,520 rank blocks per packet, 2 × 9! named orders for replay, 672 full registrations and 672 redundant subwindows | 19.69 s |
| `additional_exposure.py` | 34 native cuts, both temporal orientations and both flanks, independently checked by donor multiplicity classes with 15 complete witnesses replayed | 0.13 s |

The first CSV adapter asserted that the frame was 66 and stopped before scoring. The unscored framing rows verified that 66 is the next glyph, at framed index 1. The donor-order script also stopped before emitting its receipt when Python 3.9 rejected the `zip` strict keyword. An explicit length check implements the same condition. The width-eight independent oracle initially missed the baseline donor-union floor when all added copies came from one donor. The multiset check caught it and the corrected oracle agreed at all cuts. The seven compact receipts total 315,445 bytes. [Eye cells and input digests](../../results/work/W344/replay.json)

## Results

### Fixed Eye menu and calibration

All 18 windows retained repeat support after the prefix cut. Their 72 distinct within-window arrows had 147 aligned repeated occurrences before deduplicating across rows. The window sweep and independent occupied-cell closure agreed on ten components, of which four had both East and West donors. The strongest component was selected from deduplicated aligned repeat coordinates before inspecting donor sides. Every panel's training menu had zero eligible cuts. [Primary receipt](../../results/work/W344/eye.json) · [Physical and selector replay](../../results/work/W344/replay.json)

| Panel | Native cuts | Component hulls and retained donors | Distinct East / West donors |
| --- | ---: | --- | ---: |
| E1 | 3 | [52,77) E2 | 1 / 0 |
| W1 | 3 | [28,56) E2 · [59,86) E2 | 1 / 0 |
| E2 | 4 | [33,61) W1 · [64,96) E1, W1 | 1 / 1 |
| W2 | 3 | Empty | 0 / 0 |
| E3 | 5 | [62,90) E4, E5, W4 | 2 / 1 |
| W3 | 4 | Empty | 0 / 0 |
| E4 | 4 | [56,107) E3, E5, W4 | 2 / 1 |
| W4 | 4 | [33,66) E5 · [67,110) E3, E4, E5 | 3 / 0 |
| E5 | 4 | [32,100) E3, E4, W4 | 2 / 1 |

No native cut had even one component wholly in each flank. Even with unrestricted cut placement and any choice of donor-side labels, two distinct East and two distinct West donors require four distinct donors overall. The largest observed donor set was three. The complete reference therefore had 399 zero scores, for an inclusive 400/400. No candidate survives far enough for an Eye forecast or a deletion-qualified rerun. No plaintext outputs were produced. [Exposure and reference trace](../../results/work/W344/eye.json)

The original artificial calibration found the correct panel and exact native boundary in 21/24 positives. The other three missed the withheld-component forecast. Nine of 24 stationary controls passed the structural rule, against the limit of two. Their robust scores were 5/6 in three cases, 3/2 in five, and 2 in one. The paired controls preserved the opening, window lengths and repeat profiles per slot, and each donor's participation and physical leg starts. [Calibration receipts](../../results/work/W344/calibration.json)

### Follow-up 1 — Exact donor ordering

Across the original 24 geometries the exact stationary-order law expected 5.188 structural calls. Its probability of at least nine was .05327, giving no rejection at the declared .05 threshold. The two independent selectors agreed on all 10,710 assignment classes from the original and fresh carriers. Each class receives 576 of 40,320 orders when the donor identities are all distinct, or 96 when one donor contributes two distinct legs. The fresh exact-tail version recovered 23/24 targets within one native boundary and made 2/24 stationary calls at the .05 cutoff. This qualification uses the supplied donor-leg inventory and a stationary null that randomizes its order. [Exact donor-order receipt](../../results/work/W344/ordering.json)

### Follow-up 2 — Same-width bounds

Only E3 at cut 77 can geometrically fit two width-25 components on each flank in a completely fresh registry. None of the 34 cuts can fit three per flank, the necessary count to retain two after deletion. The longest body has 112 post-opening cells. Six disjoint components of width 25 require 150 cells. Appending width-25 windows in gaps between the current hulls cannot reach even two per flank at any cut. The optimal packing counts matched a separate skip-or-place recurrence on every flank. [Geometry receipt](../../results/work/W344/geometry.json)

The off-native gaps with at least one component wholly on each flank were W1 cuts 56–59, E2 cuts 61–64 and W4 cuts 66–67. W1 and W4 had East votes on both flanks. E2 had West before and a mixed component after. None of the ten cuts met even the one-vote opposite-sign diagnostic. [Off-native census](../../results/work/W344/geometry.json)

### Follow-up 3 — One-source witnesses

For all 24 fresh positive packets, a continuous focal tape and one bijective chart per donor reproduced all 4,992 registered donor cells exactly. The replay preserved the full observed packet, its opening, component graph and selection. The same 23 packets that passed the calibrated test as switched-source plants also passed with these stationary-source witnesses. A geographic clustering result under shuffled donor orders cannot distinguish these two source histories with the observed window evidence alone. [Stationary-source witnesses](../../results/work/W344/ordering.json)

### Follow-up 4 — Short registrations and reference resolution

For six single-donor components and three distinct donors per flank, the most favorable isolated exact tail is 4/70 = .05714 for an East nominee and 2/56 = .03571 for a West nominee. At four distinct donors on one flank and three different donors on the other, the bounds become 2/70 = .02857 and 1/56 = .01786. The counts sum over the orientations permitted by each side count. Independent fixed-count enumeration gives the same numerators. The complete menu can only increase the exact tail from the selected nominee's contribution. If the true upper tail is 4/70, 399 draws give 19 or fewer exceedances about 24.3% of the time, enough for a Monte Carlo inclusive value at or below .05. [Exact rank counts](../../results/work/W344/short_windows.json)

With four and three packed components, the largest possible shared window width across native cuts is 9 for E1, W1 and W2, 12 for E5, 13 for E2, W3, E4 and W4, and 14 for E3. At width eight, the two-nominee experiment recovered all 24 planted panels and exact cuts, with one stationary call. Positive inclusive tails were 37/840 in three packets and 13/280 in 21. The extra 672 overlapping subwindows preserved every component count, repeated coordinate set and strongest-component strength. The independent selector agreed on every local assignment, and the 9! named permutations reproduced the compressed reference for both audited packets. [Short-window receipt](../../results/work/W344/short_windows.json)

### Follow-up 5 — Minimum additional exposure

After retaining the atlas components, disjoint width-eight additions could meet the fixed-cut deletion floors at only four panels. The minimum pairs of new windows and previously unregistered donor identities were E1 (5, 5), W2 (6, 6), E3 (6, 3) and W3 (6, 6). In each case a minimizing cut was body 51. The other five panels cannot meet both floors this way even when any appropriately sided donor can be assigned to any new slot. The calculation grants usable donor matches and reports no selection or significance for these witnesses. Retaining only currently registered donor identities cannot fix the donor floor at any width. [Append-only exposure certificates](../../results/work/W344/additional_exposure.json)

## Limits

The original W344 result is UNCLEAR. The fixed selector was too permissive even in its supplied-registration calibration, and the Eye catalogue cannot expose a switch under the specified rule. The geometry certificates apply to the stated width, opening, cut and component policies. The synthetic performance assumes the short windows have already been independently registered and the conditional reference describes their donor visibility. The stationary alias shows why a significant geographic ordering alone cannot authenticate a change of source.

The work ended before the nominal hour after the fixed menu, its independent replay, exact reference and short-window qualification, stationary counterexample, and bounds on new exposure were complete. Further Eye testing inside this topic needs newly registered donor relationships. The present task used the fixed published atlas. No unknown-key fit or planted recovery gate was run.

## Next

1. Predeclare a genuinely new short-window registry and qualify it against a location-matched chance-match null. Check whether it can supply the missing independent donor relationships before scoring switches. Estimated 60–80 minutes.
2. With enough donors exposed on both flanks, qualify a source-specific held-out prediction against one-source controls with the same geographic clustering. Estimated 60–90 minutes.

WORK_SUMMARY id=W344 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=18
