# W353 — Look for independent short-copy evidence on both sides of a cut (Codex worker, GPT-6.2 Sol, 2026-12-05 02:51:28–03:17:38 UTC)

## Result

The frozen width-8 and width-12 scans found zero registrations outside the opening and atlas footprint. All 34 native cuts therefore had zero eligible components and donor evidence.
Neither of the two 399-packet references qualified a cut. Both inclusive upper tails were 1.
The paired calibration localized 18 of 24 chart switches and called four of 24 stationary packets. Its false-call limit was two.
Even granting arbitrary holdout positions and all fitting widths 8–77, there was no unmasked alignment with four repeat ties. The result leaves source or chart switches without these repeat witnesses unresolved.
The width-eight-only calibration met its floors on fresh matched controls. In a separate exact replay, 21 stationary-source aliases of its switch packets retained calls.

## Test as fixed before running

Fixed 2026-12-05T02:52:57Z before reading either derived Eye tape or generating plants. W344's short-window arm supplied the registrations and used donor-side ordering. Its one-source replay retained a single chart for each donor and reproduced all supplied legs. W324 tried native starts and its shoulder test never registered an Eye alignment. I2133-4 proposed a change in affiliation at a row break. The earlier lag-four/isomorph work scanned maximal windows and used an Euler null for lag counts. W353 discovers short registrations at all eligible starts, withholds their last two cells, and checks whether a continuing donor's observed map changes. Use W344's panel-local overlap convention and physical replay, and the lag-four script's exact Euler sampler. [W344](WORK_W344.md) · [W324](WORK_W324.md) · [I2133-4](../check/CHECK_2133.md#ideas) · [Passage atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md)

Use all nine bodies in natural order from the two derived Eye files. Remove original trigram index 0 only. Work in zero-based half-open body coordinates (body cell 0 is 66). Protect body [0,24) and the union of both endpoints of all 18 published atlas rows. A window is eligible only when every cell is unprotected. Include every native interior boundary, as read from changes in physical row-pair index.

For each of 36 unordered inter-panel pairs and widths 8 and 12, compare every eligible start on each panel. In natural orientation, learn a partial bijection on the first width-minus-two positions, requiring at least two independent repeat equalities (prefix length minus its distinct label count). Seal the prefix map. Require both remaining source labels already present in the map and both target glyphs exactly forecast. Either direction then has the same registration. Keep the two widths and all positional offsets without pruning duplicates. Join the full intervals of overlapping legs on each focal panel, transitively and irrespective of donor. Adjacent half-open intervals are separate. A component retains its leg identities and donor set. A component votes on a flank only if its full hull lies there.

A qualifying cut requires at least three components on each flank and two different donors on different components per flank. For the donor check, choose one registered training leg on either flank and read its sealed prefix map in the direction focal to donor. Choose two confirmation legs to that same panel in two other components wholly on the training flank. Each must give forward predictions for at least two distinct mapped labels across its full window, with all such predictions correct and no inverse conflict with the sealed map. Use the same frozen map on a fourth leg in a component wholly on the opposite flank. Require at least two distinct mapped focal labels there and at least one wrong forward prediction. Require the four donor-side intervals to be pairwise disjoint. The donor identity continues across the cut, and alignments may have different offsets. Store signed offsets so the common-offset subset can be identified. Delete each component outside the four witness components in turn and require each flank to retain two components with two different donors represented on different components. A cut with any witness meeting all these requirements counts once, across widths, orientations and choices of witnesses. Keep the first witness in natural lexicographic scan order.

The packet statistic is the number of qualifying panel/cut pairs. For 399 independently seeded-by-stream draws from Python's `random.Random(353399)`, shuffle each body's unprotected contiguous runs as uniform Euler trails, using incident protected cells as endpoints where available and otherwise fixing the original body endpoint. This preserves the full directed-bigram multiset, the protected cells, and the original bigram inventory of each run with its boundary edges. Remine registrations, recollapse and rescore the whole menu for every draw. Count ties in the upper tail and use (1 + number of draws at least the Eye count)/400. Call an Eye lead only if the Eye count is positive, the tail is at most .05 and calibration meets both floors. Report null diversity and exact ceilings from both free geometry and discovered components if exposure fails. Independently rebuild physical cells, masks, all registries, component closures, forecasts, donor witnesses and cut counts.

Generate 24 fresh paired synthetic packets with seeds `35324000+i`, using only the actual lengths, masks and native cut menu as geometry. Sample feasible panel/cut/placement plans without consulting glyphs. Place three nonoverlapping width-8 focal windows on each flank, at least one spacer between them. The continuing donor copies all six of those windows via one chart. Copy the first and last windows on each flank to a separate auxiliary donor, with the two auxiliaries on opposite geographic sides when feasible. Each planted window has four distinct prefix labels in six cells, both forecast cells reuse prefix labels, and two shared labels occur in every window. Fill unpinned positions with no-double 83-label carrier tape. Pair the same source, geographic exposures, charts, underlying repeat patterns and placements with a stationary control. Switch just the focal chart at the native cut by transposing the two shared output labels. Balance their counts on the switched suffix so the observed focal histogram is unchanged relative to the stationary control. Use one fixed injective chart per panel in the stationary packet. The scanner sees only the tapes, masks and cuts. Preserve the answer side separately and seal the scanner results before grading. A synthetic call is any qualifying cut. Select one deterministically by highest smaller flank component count, then highest total number of flank components, then panel order and earlier cut. Require at least 18 switch selections on the correct panel within one native boundary and at most two stationary packets with any call. The Euler tail is an Eye screen, and these paired controls calibrate the structural call before the tail.

Implementation details recorded 2026-12-05T02:56:21Z before running either arm. Sample uniformly among feasible focal panel/cut pairs, then among eligible continuing-donor and ordered opposite-side auxiliary pairs. Uniformly sample the disjoint window starts within each resulting flank or donor menu. The cut cell itself is a spacer. Every packet has six distinct full-window equality patterns, drawn without consulting registry scores. Independently randomize which arm is listed first. The replay uses the archived atlas JSON for coordinates and reconstructs physical trigrams via the pure triangle routine from `scripts/corpus.py`. Running the CLI normalizer would rewrite shared derived files.

Pre-run script pins at 2026-12-05T02:56:43Z. `screen.py` SHA-256 `e702737f3f934f5267c5db82e2198895b35c6f9a97dfb468687f7f9192eced5b`. `carriers.py` SHA-256 `3996abef1657af909902b534f72ef73a45d72feba09977d13cf5380425ec94e4`.

### Follow-up 1 — Exact exposure ceiling with freely chosen holdouts

Fixed 2026-12-05T03:00:21Z after the zero-registration main result and before the width extension. Retain the protected cells and inter-panel requirement. For every width from 8 through the largest available on two different panels, test both the original sealed-suffix rule and an optimistic relaxation that can withhold any two cells. A full window with an injective alignment can support that relaxation exactly when it has at least four extra occurrences above one per label. Withhold two nonfirst occurrences, preserving their labels in training and leaving at least two extra occurrences for training. Conversely two known holdouts consume two extra occurrences, so fewer than four cannot work. Enumerate both masked registries, independently repeating the broader scan by four-repeat seed extension along offsets and verifying the holdout criterion exhaustively on small words. Compute the optimal interval packing on every flank, granting any subregistry and ignoring donor conflicts and overlap on the other panel. This upper-bounds attainable components even if noisy bridging intervals are discarded. A minimum below three on either flank means the cut cannot pass any donor or deletion test under these masks, even with adaptively chosen holdouts. If there are cuts that reach three on both sides, check their attainable donor floor before any map comparison. This is a feasibility certificate, with no significance claim from the relaxed selection.

### Follow-up 2 — Shared donor offset and stationary aliases

Fixed 2026-12-05T03:00:21Z after the 18/24 and 4/24 primary calibration and before additional scoring or fresh seeds. First trace each primary stationary call against the supplied latent chart and source addresses. The diagnostic asks whether the conflicting leg, training leg or both are outside the planted coordinate relationship. This leaves the original calibration unchanged.

Then generate 24 new pairs with seeds `35326000+i`. Retain the main width-8 plant law, matching, masking and six-copy exposures. Sample only geometries with the same continuing donor at a single integer offset on all six copied windows. Choose panel, native cut, donor and offset uniformly from feasible tuples, then eligible placements and the paired auxiliary donors as before. Require all four witness legs to have that same offset. Score the same 34 cuts and apply the same selection and 18/24 and 2/24 thresholds to this new structural arm. Verify the fresh registries and counts independently. On each positive also try a stationary-source witness that keeps a fixed chart per panel and uses the same canonical tape for focal and donors. Allow the continuing donor to copy three relocated, transposed motif occurrences from a contiguous appended source suffix. No changes to geometry or observed tapes are allowed. Replay the entire observed packet and every planted copy. An exact alias demonstrates that a common observed offset cannot authenticate source coordinates when different occurrences of a repeated template are allowed.

### Follow-up 3 — Whole-body transition null

Fixed 2026-12-05T03:00:21Z after seeing that several panels have little diversity under gap-conditioned shuffles. Condition on the same protected cells, the original body endpoints and exact full-body directed-bigram counts. Leave the allocation of edge counts across free runs unrestricted. Collapse each contiguous internal protected block to one marked directed edge and sample uniformly labelled Euler trails of the quotient. Expand the marked edges and reject draws unless every marked edge occupies its original position and all singly protected cells agree. Each accepted tape has the same factorial multiplicity from permuting identical unmarked edges. Generate 399 accepted packets with seed `3534399`, allowing at most 30,000 attempts per draw per body. A draw at the cap is UNKNOWN and produces no calibrated tail. For the completed reference report its diversity, the number of cross-run reallocations and the same complete-menu inclusive tail, using an independent check of the quotient law on small exhaustible masked tapes. Do not treat the zero Eye score as a test of unusually *low* copy evidence.

### Follow-up 4 — Transfer evidence across disjoint windows

Fixed 2026-12-05T03:06:10Z after the one-window ceiling and aligned calibration, before the pooled scan. Test the necessary evidence for a variant that can use returns between windows instead of requiring returns within one short registration. Keep widths 8 and 12, masks, 36 panel pairs, all physically shared offsets and 34 cuts. Grant the analysis any subset of pairwise disjoint aligned windows, ignoring overlap from unused candidates and the auxiliary donor requirements. An injective full training window can predict across either flank. Each of two disjoint same-flank confirmations must give at least two distinct correct forward predictions under the training map and no forward or inverse conflict. The training window and both confirmations must be wholly on the training flank. A disjoint window on the opposite flank must be internally injective, contain at least two distinct train-mapped focal labels, and make at least one of those forecasts wrong. All four windows must share the same donor and offset. A cut counts once. Keep the counts before and after the opposite-flank conflict requirement, the number of pairs skipped by the geometry ceiling, and the witness coordinates. These are optimistic bounds for this particular pooled rule. The independent replay uses explicit map intersections in place of arrow-index joins.

Replay the original 24 shared-offset switch plants and 24 stationary controls as supplied-law diagnostics, leaving their original grades unchanged. Count how often the planted width-8 legs remained registered but were joined by overlapping alternatives on a flank. Compare the number of cut pairs that meet the optimistic pooled rule against the 399 whole-body exact shuffles; independently verify the Eye, all 48 aligned packets, and the first 39 reference packets. The bounded follow-up uses at most 750 process seconds for the reference and replay. A low upper tail would identify a pooled pattern for a new calibration and complete registration test. A zero cut ceiling or insufficient separation from the null closes this specific pooled test. No result from this diagnostic changes the original W353 thresholds.

### Follow-up 5 — Demand a repeated contrary arrow

Fixed 2026-12-05T03:08:44Z after the stationary traceback. Each of the four selected stationary witnesses used an opposite width-12 interval containing a genuine copied width-8 interval plus four different context cells. Check whether a repeated wrong arrow filters this failure without a common-offset requirement. Keep the primary main-arm scanner, exposure rule and same-flank confirmations. Require a second opposite-flank leg of the same donor in another component, with at least two mapped labels and an identical (focal glyph, predicted donor glyph, observed donor glyph) mismatch in both opposite legs. The five donor intervals must be disjoint. The deletion test must pass with either of the two opposite components designated as the original protected witness.

Trace all six originally qualifying stationary panel/cut pairs under the new rule for diagnosis. Then use 24 fresh paired plants under the original offset-flexible source law with seeds `35328000+i`. Keep the original ranking and target thresholds of 18/24 correct calls within one boundary and at most 2/24 stationary calls. Score from tape and geometry alone, seal before grading, and independently enumerate the repeated arrows and deletion certificates. The fixed primary grades stand. The Eye ceiling is inherited from the zero permitted registrations.

### Follow-up 6 — Isolate bridging caused by width twelve

Fixed 2026-12-05T03:14:30Z after the pooled diagnosis. In 22 of 24 aligned positives the true donor's same-offset width-8 windows stayed in three different components on each flank when only the intended donor and offset were considered. Including width 12 reduced that count to zero. Test one ablation on fresh data. Generate 24 new aligned pairs with seeds `35330000+i`, keeping the generator and blinded scoring of Follow-up 2. Run its full 8/12 menu as a paired baseline and scan width 8 alone as the ablation, rerunning the full overlap collapse in each arm. Give the ablation the same common-offset, exposure, forecast, deletion and selection requirements. Require 18/24 correct and at most 2/24 stationary calls. Independently check all registries and cuts and compare loss of planted components. The result can qualify only the shared-offset width-8 chart screen under its specified planted law. The preexisting zero Eye width-8 registry is unchanged and the stationary source-address aliases still apply.

At 2026-12-05T03:16:04Z, after the width-eight calibration met its floors, freeze a check of that last limitation on this same sealed cohort. Regenerate all 24 positives as stationary-source aliases with the exact rule from Follow-up 2. Verify every planted donor copy, every output cell, and every width-eight decision. The alias check asks whether the qualified observations distinguish a chart switch from a single fixed-chart source tape with relocated occurrences. It leaves the original paired calibration grades intact.

## What was run

All commands use the system Python 3.9.6 with `-B` from the repository root. The command paths below are relative to [scripts/work/W353](../../scripts/work/W353/). A score pass read only the tape and geometry packet. It stored a digest before the separate grading pass opened planted coordinates and maps. All source and run settings appear above.

| Commands | Completed scope | Wall seconds |
| --- | --- | ---: |
| `screen.py` | 75,605 Eye start pairs, 34 cuts and 399 exact gap-inventory packets | 4.01 |
| `carriers.py generate`, `score`, `grade` | 24 paired width-8 plants, 48 full-menu evaluations | 1.25 |
| `audit.py` | 1,036 physical trigrams, 448 independent registries, 15,232 cut counts and 136 capacity checks | 7.42 |
| `ceiling.py` | 70 widths, 542,515 start pairs, 399,703 offset-cell checks and 9,837 tiny holdout cases | 0.74 |
| `aligned.py generate`, `score`, `grade` | 186 feasible panel/cut/donor/offset tuples, 24 fresh pairs, 48 independent replays and 24 stationary aliases | 3.16 |
| `whole_null.py` | 399 whole-body draws, 13,932 exact quotient-law controls and 399 independent registry and cut replays | 31.52 |
| `pooled.py` | 3,916 offset groups, 48 aligned carrier packets, 399 whole-body reference packets and 88 independent score replays | 353.28 |
| `repeated_conflict.py generate`, `score`, `grade` | All six prior stationary cut calls, 24 fresh pairs and 48 independent replays | 1.67 |
| `width_ablation.py generate`, `score`, `grade`, `aliases` | 24 fresh aligned pairs in two width arms, 96 independent registries and 24 stationary aliases | 3.85 |

The null and control tapes, answer commitments and score seals were task-local. The independent physical decode matched the derived JSON and every CSV field, including row-pair addresses, digit order and value. The derived corpus inputs and the archived atlas coordinates were read at exact paths. [Input digests and independent audit](../../results/work/W353/audit.json) · [Bulk receipts and reproduction commands](../../results/work/W353/manifest.json)

The 19 compact receipts total 295,784 bytes. The largest is 99,029 bytes. The 14 bulk files are ignored under `generated/work_W353/`. No files were staged, committed or pushed.

## Results

### Frozen Eye scan and calibration

The protected mask covered 579 of 1,027 body cells. That is 216 opening cells and 363 unique atlas cells. Seven cuts could physically fit three disjoint width-8 windows on both flanks, and two could do so at width 12. The optimal geometric counts below grant perfect charts and usable donors.

| Panel and body cut | Width 8 before / after | Width 12 before / after |
| --- | ---: | ---: |
| W2 51 | 3 / 6 | 2 / 4 |
| W2 77 | 6 / 3 | 4 / 2 |
| E3 51 | 3 / 6 | 2 / 3 |
| E3 77 | 4 / 5 | 3 / 3 |
| E3 103 | 5 / 4 | 4 / 2 |
| W3 51 | 3 / 9 | 2 / 6 |
| W3 77 | 6 / 5 | 4 / 3 |

| Width | Eligible starts across nine bodies | Inter-panel start pairs | Starts with two prefix ties | Matching prefixes | Pairs permitting both last-cell forecasts | Registrations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 8 | 332 | 44,746 | 0 | 0 | 0 | 0 |
| 12 | 281 | 30,859 | 18 | 1 | 0 | 0 |

The sole matching width-12 training prefix aligned E1 [37,49) with E3 [98,110). The first withheld cell would map 19 to 6, while the actual donor glyph was 79. The second withheld focal glyph, 49, was unseen in training.

Every panel had exactly zero new components and distinct donors. Every cut had zero exposure on both flanks, including under any single-component deletion. No donor-map check could be attempted on the Eyes. The gap-conditioned reference had 399 distinct packets, with 233–314 changed body cells (median 281). All 399 had zero registrations and zero qualifying cuts. The inclusive upper tail was 400/400. No plaintext outputs were generated. [Eye menu, capacity witnesses and null](../../results/work/W353/eye.json)

Nineteen of 24 switch packets had a call somewhere in the menu. Eighteen selected the correct panel within one native boundary. Four stationary packets supplied six qualifying cuts. The fixed sensitivity floor passed and the specificity floor failed. The complete independent replay checked 3,591 null-body transition inventories and every physical forecast and selected synthetic witness. [Calibration](../../results/work/W353/calibration.json) · [Independent replay](../../results/work/W353/audit.json)

### Follow-up 1 — Exact local ceiling

The longest common fitting width was 77. There were 4,288 eligible individual windows with four extra occurrences and 504 that also had both suffix labels in the training prefix. Across 542,515 inter-panel start pairs, zero fully injective alignments shared a four-repeat equality pattern. The second implementation extended actual partial bijections along offsets and stopped at the first arrow conflict. It produced the same empty registries. The optimal detected packing bound was zero on both flanks at every cut, even granting arbitrary holdout cells and the right to discard bridging registrations. [All-width ceiling and finite oracle](../../results/work/W353/ceiling.json)

### Follow-up 2 — Shared coordinate offset

In all four selected stationary witnesses, the training leg and both confirmation legs each contained all eight cells of a planted copy. In each opposing width-12 window, exactly eight cells were true aligned copy addresses and four were unrelated context. The 12-cell registration admitted each context extension as injective. A wrong forecast in such an extension can be produced under a fixed chart.

The same-offset arm selected 0/24 switches and called 0/24 stationary packets. Every positive failed at the overlap-component exposure step. All 24 visible switched packets also had exact witnesses under one stationary source tape with one fixed chart per panel, once the continuing donor could reuse different occurrences of the same motif shape. The alias relocated 576 donor cells to appended source motifs across the 24 packets and reproduced all 24,648 observed ciphertext cells. The model requires source-address ambiguity and does not establish that any Eye donor used such a schedule. [Calibration, stationary traceback and alias witnesses](../../results/work/W353/aligned.json)

### Follow-up 3 — Less conditioned transition reference

The whole-body quotient produced 399 distinct accepted reference packets. Edges were reallocated across free runs in 398, with 259–347 changed cells (median 309). The largest rejection count for any body draw was 515. All 399 packets again had zero registrations and zero qualifying cuts, for an inclusive 400/400. The small exact oracle checked 13,932 masked tapes, with 17,028 admissible vertex trails across the control cases. For each tape the marked-edge representation assigned the same number of labelled trails to every admissible vertex trail. [Whole-body reference and oracle](../../results/work/W353/whole_null.json)

### Follow-up 4 — Transferred forecasts

Of 3,916 panel-pair offsets, 518 had room for three disjoint windows wholly on one flank and at least one on the opposite flank. Across all cuts and directions these provided 1,902 opportunities. The Eyes and all 399 whole-body controls had zero cuts even at the relaxed two-confirmation stage, before checking contrary arrows. The inclusive upper tail at the final stage was 400/400. The independent all-offset traversal agreed on the Eye count, all 48 aligned packets, and the first 39 reference packets. The suite used 325.58 process seconds and finished within the cap. [Pooled forecast menu and references](../../results/work/W353/pooled.json)

The relaxed stage found 128 supported cut pairs in each synthetic arm. Adding the contrary leg left 126 pairs across the 24 switch packets and 106 across the 24 stationary packets. Every stationary packet still had at least one call. In the complete overlap graph, all 24 aligned positive packets joined at least two of the true six copies on one or both flanks, although all six copies had registered. Restricting the graph to the intended donor at the planted offset still joined copies in all 24 packets with widths 8 and 12. Width 8 alone kept all six in distinct components in 22 of 24 of those restricted graphs.

### Follow-up 5 — Repeated contrary arrows

Five of six originally qualifying stationary cut pairs lost their calls under the repeated-arrow rule. One W2 cut retained a witness. In the fresh cohort the stricter rule localized 16/24 switches and called 0/24 stationary packets. The new specificity met its floor and sensitivity fell below 18. The empty Eye registry also rules out this five-leg witness under the same mask. [Fresh paired calibration](../../results/work/W353/repeated.json)

### Follow-up 6 — Width-eight ablation

On the same 24 fresh aligned pairs, the combined width-8/12 menu separated all six true windows in 0/24 positives and localized 0/24 switches. The width-eight menu separated all six in 21/24 and localized 18/24. Neither menu called any of the 24 matched stationary pairs. The independent replay matched all 96 registries and 3,264 cut decisions. The width-eight rule meets the paired calibration floors for this model of the donor relationship.

All 24 positives also admitted exact fixed-chart stationary-source realizations using relocated motif occurrences. These matched all 24,648 observed cells, including the 576 donor cells assigned to alternative source addresses. The qualified width-eight check called 21 of these observationally identical aliases. Its controlled performance depends on the donor relationship, and the common visible offset alone cannot establish that relationship. [Paired ablation](../../results/work/W353/width_ablation.json) · [Exact aliases of the ablation plants](../../results/work/W353/width_aliases.json)

## Limits

The exact zero exposure applies to the canonical bodies under the published mask and stated registration conditions. It leaves approximate copies, different offsets, rearranged readings, and switches without this donor evidence open. The synthetic sources are short matched motifs in no-double carriers with engineered repeated labels. Neither a source change nor a chart change in the Eye Messages was inferred. No fitted unknown-key recovery gate or Eye decryption was run.

The work ended before the nominal hour after exhausting the admissible contiguous widths, checking the pooled same-offset ceiling, replaying two exact transition laws and resolving the chief synthetic overlap and stationary failure modes. More testing of this donor prediction needs independent source addresses or a different copy relationship.

## Next

1. If independent source coordinates become available, register disjoint donor windows before chart scoring and require repeated contrary arrows on held-out windows. Calibrate on fixed-chart copies with real context extensions. Estimated 60–80 minutes.

WORK_SUMMARY id=W353 verdict=NOTHING readable=no gate=none eye_data=yes minutes=26
