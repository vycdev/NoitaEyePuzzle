# W452 — Test whether the first fork behaves like a header field (Codex worker, GPT-6, 2026-12-11 20:57:56–21:29:01 UTC)

## Result

The first body fork divides E1/W1/E2 (`5, 48`) from the other six panels (`5, 49`). The proposed E3/W2/W3 minority is incorrect.
In the atlas-masked holdout, the verified split ranked 21st of 84 assignments. All 12 within-side matches over the two transfer windows came from the six-panel side.
The pair-deletion and inventory-matched checks also missed their transfer rules. The fork itself had no strict local diversity peak in the registered comparison.
The result closes this literal same-position prediction in the tested windows. The meaning of the field and the behavior of 66 outside the shared opening remain open.

## Test as fixed before running

Fixed 2026-12-11 20:59:15 UTC. The target inputs are `data/raw/ngraham_trigrams.csv`, `data/derived/messages.json`, `data/derived/trigrams.csv` and `results/eye_passage_context_atlas_20261029/ATLAS.json`. The protocol references `notes/gather/SITTING_PACK_2314.md` and the atlas coordinate specification. The known material is the published opening tree, I2294-2's predicted `5,49` versus `5,48` early pair, the proposed E3/W2/W3 minority and the published copy geometry. The unexamined prediction is that this particular split explains later exact label matches outside that geometry. Every panel has been used in prior research.

Use the natural panel order E1,W1,E2,W2,E3,W3,E4,W4,E5. Written positions count trigrams from 1, frame included. The two raw CSV metadata fields precede the trigrams. Explicitly crosswalk raw CSV fields, zero-based full-sequence indices, canonical written positions 2–3, and zero-based body clocks in `values[1:]`. Check all nine pairs against the proposed partition and tabulate the first all-nine nonshared cell's values, multiplicities and panel names. Independently rebuild the numeric stream from the physical orientation rows and compare with both CSVs and the JSON values. The I2294-2 replay is a check on the published split and cannot itself earn SIGNAL.

Primary menu is one window, body `[24,48)` in `values[1:]`, and one partition, minority E3/W2/W3. Mask the union of both core intervals of all atlas entries in each respective body. Exclude a pair at a clock if either endpoint is masked. Sum exact label agreements and exposed clock-pair opportunities separately within either side and across sides. Score `within hits / within opportunities − across hits / across opportunities` as an exact rational. Hold the labels, window and mask fixed and enumerate all 84 three-of-nine assignments. Count ties in the upper rank and include the proposed assignment. Transfer passes only if the stated header membership replays, the two observed denominators are each at least 12, the contrast is positive and the inclusive rank is at most 4/84. A failed membership or opportunity check is unresolved for the transfer test. If the controls below pass and the observed split is eligible but misses the rule, the registered positive transfer test found nothing in that window. A transfer pass is a structural lead under the stated assignment reference. It does not identify a plaintext field or assign maker intent.

Run 256 paired field-only and field-plus-transfer synthetic packets, seed 452010. Use the same lengths, atlas mask and literal first 24 body clocks as the observations. Replace the tails with independent uniform no-double draws on 0–82, conditioned on distinct first successors of the previously identical E1/W1/E2 trio at clock 24. The transfer mate shares the underlying field-only draw, but at clocks 27,31,35,39,43,47 gives every panel in each side a common label distinct across sides and different from every adjacent neighbor of a receiving panel. The only modified clocks are those six. Score both arms by the same rank rule. Operational controls pass if at most 32 field-only draws and at least 230 transfer draws flag. Separately replay all 84 Eye assignments by scanning physical clocks, counting opportunities with binomial counts and agreements from label multiplicities. Check the same replay for the first 8 paired draws. Replay atlas intervals by direct coordinate containment. Unit checks cover counts, ties and window endpoints.

Diagnostics use written forks corresponding to body clocks 2,5,9,20,24. At each depth, group by exact literal prefix ending just before the fork. Report successor counts and plug-in Shannon entropy in bits within each group and the all-nine size-weighted conditional entropy. For the actual branching node at each depth, compare its fork entropy descriptively to the next four clocks in that same fixed set of panels. Report strict peaks and ties. This five-node comparison can describe local variation but has no discovery threshold.

For the interior-66 diagnostic, use post-frame adjacent pairs with source and successor in the same body. In each panel compare the successor histogram after interior 66 to the empirical histogram after all other sources with successor 66 excluded, since 66 cannot follow itself. Report sample sizes, histograms and total variation where both samples exist. Pool the panelwise two-row log-likelihood deviances as one diagnostic statistic. Use 999 independent packets of exact multiset permutations of each panel's body, seed 452066, rejecting doubles within the shuffled body and at the fixed 66-frame seam. Recompute the marginal and statistic for each packet, and report the inclusive plus-one upper tail. Cap each panel draw at 50,000 attempts and report UNKNOWN if this stops the diagnostic. Give no separate SIGNAL credit for the opening values, entropy or interior-66 rates. The interior test measures a recurring glyph's sequel in the body and cannot test dependence of the invariant frame directly.

Nearest earlier work in the targeted ledger and map is W006 for the registered fork geometry and literal swaps/gaps, POSTDIV1272 for same-clock returns after per-pair divergence, and SHAREDPOST2119 for a masked equal-clock versus offset score on planted shared decks. The atlas already records coverage and is reused. The sitting pack has a design and a published control reading, not the predeclared masked 6/3 assignment comparison. W452 tests transfer of one named early split, with an absolute holdout range and a panel-assignment rank rather than pooled returns, offsets or deck fitting.

**Coordinate correction fixed 2026-12-11 21:03:06 UTC, after the header check and before any body statistics.** The assumed constant leading frame failed the loader assertion. The raw CSV's first numeric column is the panel-specific frame. The first body glyph is 66, at raw numeric column label `2`. Body positions 2–3 are CSV labels `3` and `4`, whereas literal raw labels `2` and `3` contain `66,5`. The observed minority in the header is E1/W1/E2. Keep the primary assignment and score rule exactly as fixed. For the interior diagnostic, exclude the shared initial body 66 as well as the separate frame from the source positions. Hold that body-initial glyph fixed and shuffle the remainder with the same rejection algorithm, seed and draw limit. Compute successors from body sources at clock 1 onward. The atlas already uses the intended body origin, so the main window, entropy depths and mask are unchanged. The primary synthetic packets retain the actual header and therefore validate the response to a planted tail grouping, with the nominal primary groups only planted in the tail. The follow-up below uses the actual header groups for both regions.

### Follow-up 1 — does the verified split transfer beyond one pair?

Fixed 2026-12-11 21:03:06 UTC, with only the opening and atlas geometry read for this decision. The verified E1/W1/E2 minority is selected deterministically by the less frequent value at the first nonshared body cell. The same `[24,48)` score and all 84 assignments give the simple transfer result for that split. Separately test breadth in two disjoint windows, `[24,48)` and `[48,96)`, with the same atlas mask. At each assignment/window remove each of the 18 within-side pairs in turn and take the minimum contrast. Require at least 12 remaining opportunities in each class. Rank the minimum contrast in the full 84 assignments and in the 40 assignments that preserve the minority's two-East/one-West composition. For a structural SIGNAL from this follow-up, require the ordinary early score to pass 4/84 and the pair-deletion score on each window to be positive and pass 4/84 and 2/40. This is a joint rule over two windows with the assigned split fixed from the head. Report individual component ranks descriptively if the joint rule fails. Removing each pair tests whether the effect depends on a single known early rejoin, E1/W1 in particular. A matched comparison conditions on coarse East/West composition without requiring clock-pair independence.

Use the same observed prefix and geometry for 256 paired controls, seed 452011. In each structure-matched field-only packet, generate the remaining body with the ordinary fixed no-double law and with the E1/W1/E2 successors distinct at the first scored clock. In the persistent-transfer mate share labels on the actual sides at both clock sets 27,31,35,39,43,47 and 51,59,67,75,83,91. In a separate single-pair mate share labels only on E1/W1 at those 12 clocks. Apply the same distinct-label and no-double constraints to modified sites. To interpret the joint rule, require at least 230/256 persistent mates to pass and at most 32/256 field-only and at most 32/256 single-pair mates to pass. Use the same packets to check how often the ordinary early score flags the single-pair mate. Independently recount the pair deletions for all Eye assignments and the first eight controls per arm. This compares a persistent family effect with accidental grouping and with one repeated pair.

At 2026-12-11 21:15:06 UTC, the follow-up control run stopped at the opportunity check, before any follow-up Eye scores. A label-free count found one late assignment with only nine across-side opportunities, E2/W4/E5. Keep the 12-opportunity floor and both denominators. Count an ineligible assignment conservatively as at least as extreme as the observed score for the full and side-conditioned rankings. Report both the calculated and worst-case ranks. An ineligible observed assignment would leave that window UNKNOWN. No windows or thresholds changed.

### Follow-up 2 — keep the masked glyphs and panel inventories fixed

Fixed 2026-12-11 21:17:12 UTC after the assignment results. For the verified split, take the smaller of the two minimum pair-deletion contrasts in the same early and late windows. Retain the full opening, body `[0,25)`, and every atlas-covered glyph at its original clock. Draw 999 independent packets under each of two nulls. The inventory null uniformly permutes all free labels per panel by rejection, preserving the panel histogram and requiring no doubles including the joins to fixed cells. The rotation null chooses a legal cyclic rotation of each maximal free contiguous run uniformly from its distinct legal rotations, preserving that run's inventory and cyclic neighbor order. Check every null preserves its fixed cells, histograms and no-double constraint. Use seeds 452020 and 452021 and at most 50,000 proposals per panel for the inventory null. A cap leaves its diagnostic UNKNOWN. Count upper ties and report plus-one tails over 1,000 per family. Call the sensitivity criterion met only for a positive observed score and both tails at most .025. This can corroborate an assignment lead, but cannot supply a group-specific SIGNAL when the assignment test fails, since the nulls also break incidental between-panel synchronization.

Calibrate the sensitivity statistic on 256 independent held packets from each null, seeds 452022 and 452023. On the inventory packets build three paired effect sizes, targeting 1, 3 or 6 clocks per window. Select clocks by evenly spaced quantiles of the exposed clock list with at least two available panels per side. Exclude all protected clocks. At each selected clock, use swaps of two free cells to impose one common label per side on as many exposed panels as possible without introducing doubles. Exclude all selected clocks from swap donors and use distinct labels on the two sides. Randomly select among maximally feasible labels, then among their legal donor locations. A side with fewer than two feasible receivers stays as drawn and counts as a missed placement. Use fresh seed 452024 for these swaps. Count achieved group clocks, affected pairs and pass rates. This dose comparison estimates what the mask and histogram permit under this plant law. A held null flag rate over 32/256 in either family would leave this calibration unclear. Independently replay the target and the first 16 draws of each null and each plant dose by a clock-first count. Check small duplicate-label and seam cases by enumerating legal permutations and rotations.

### Follow-up 3 — replay interior 66 after removing the shared opening and the atlas cores

Fixed 2026-12-11 21:20:06 UTC, after the pooled per-panel successor diagnostic. A successor shared across panels can be invisible to the within-panel deviance when each panel has only one or two observations. List all post-head 66 transitions with source and successor clocks. Then retain source clocks at least 25 and exclude a transition if either cell is in an atlas core. Count how many distinct panel pairs share at least one successor value among the remaining transitions. Require at least four represented panels and at least 12 exposed panel pairs. Use 999 inventory permutations and 999 rotations as defined above, seeds 452030/452031. Additionally freeze every occurrence of 66 in both nulls to retain sample sizes and all occurrence clocks. Reference rank counts upper ties plus one. Treat the diagnostic as unusual only if both tails are at most .025. If opportunities are insufficient or a sampler caps, the corresponding comparison is UNKNOWN. This follow-up can distinguish common body successors from the copied opening in the recorded panels. It gets no separate SIGNAL credit.

Use 128 additional inventory null draws, seed 452032, to plant a common eligible successor by legal swaps, preserving every fixed site, panel histogram, and no-double rule. At each draw pick a successor label with the greatest feasible panel count, using seed 452033 to break ties and choose legal swaps. Require at least three panels to count a successful placement. Report completion and diagnostic flag counts for all 128 and among successful placements. For the actual transitions and the first 16 draws per arm, replay the cross-panel count a second way by unioning pairs per successor value. Report where the four previously observed `66→62` transitions occurred, without a separate label-62 test.

After the geometry reconnaissance, document opportunity limits without doing a new label scan. Using the fixed atlas and lengths only, enumerate all contiguous subwindows of `[48,98)`, the remaining range shared by all nine panels, at widths 8, 12, 16 and 24. Report how many windows have at least 12 opportunities in both classes in all 84 assignments even after deleting any within-side pair. Recount by clock-first exposure with constant distinct dummy panel labels. This addresses whether shorter common-length windows could provide a fresh localized follow-up under the same coverage rule.

### Follow-up 4 — test whether both field values have their own agreement excess

Fixed 2026-12-11 21:23:54 UTC after seeing that the pooled verified-split surplus is entirely on the six-panel side. The strongest remaining alternative is a repeated template confined to one side. Use the same `[24,96)` union and atlas mask. Retain only clocks with at least two unmasked panels on each side so both side rates have simultaneous support. Require at least 12 opportunities in each of the minority, majority and across-side classes. Take the smaller of the two within-side agreement rates and subtract the across-side rate. For comparison, also calculate the usual pooled within-side rate minus the across-side rate on those exact clocks. Use the inventory and rotation nulls from Follow-up 2 with fresh seeds 452040/452041 and 999 draws each. Count inclusive plus-one upper tails for each score. A positive score with both null tails at most .025 flags for that statistic. The pooled score measures whether this matched counter-hypothesis can masquerade as transfer. The two-sided score asks the additional question of whether both values mark their own excess. It has no separate SIGNAL credit.

Use 256 fresh inventory packets, seed 452042, and an independent swap RNG, seed 452043. Each base packet is its own field-only control and supplies three matched plants at the fixed 3-clock-per-window schedule from Follow-up 2, one on the six-panel side only, one on the three-panel side only, and one on both sides. Apply the same histogram-preserving legal swaps at the same clocks. Require at least 230/256 two-sided controls to flag under the two-sided score, with at most 32/256 flags per one-sided or field-only control. Report achieved placements, both scores and control flag counts. Independently recount the Eye counts and the first 16 packets in each arm via exact pair enumeration and atlas-coordinate replay.

## What was run

Each command used the Python 3.9.6 standard library and one serial process, from the repository root. Settings and decision rules are above. The receipt paths below are under `results/work/W452/`.

| Command | Completed computation | Measured seconds | Receipts |
| --- | --- | ---: | --- |
| `python3 -B scripts/work/W452/screen.py` | Three input views and physical reconstruction, 84 assignments, 256 paired controls, five forks, 999 successor-null packets | 3.14 | [screen.json](../../results/work/W452/screen.json), [controls.json](../../results/work/W452/controls.json), [interior66.json](../../results/work/W452/interior66.json) |
| `python3 -B scripts/work/W452/verified_split.py` | Eighty-four assignments in each of two windows, 256 packets in each of three control arms | 16.90 | [verified_split.json](../../results/work/W452/verified_split.json), [verified_split_controls.json](../../results/work/W452/verified_split_controls.json) |
| `python3 -B scripts/work/W452/masked_null.py` | 999 reference and 256 held packets per null, plus 256 plants at each of three effect sizes | 8.18 | [matched_null.json](../../results/work/W452/matched_null.json) |
| `python3 -B scripts/work/W452/recurrence.py` | Fourteen interior events, a coverage check and 144 label-free windows | 2.12 | [recurrence.json](../../results/work/W452/recurrence.json), [late_geometry.json](../../results/work/W452/late_geometry.json) |
| `python3 -B scripts/work/W452/two_sided.py` | 999 reference packets per null and 256 packets per control arm | 19.61 | [two_sided.json](../../results/work/W452/two_sided.json) |

The initial Python compatibility correction preceded input access. The frame assertion and the insufficient-opportunity assertion stopped their respective preflights. The corrections and frozen criteria are recorded above. The repository corpus loader supplied the JSON production view. A separate base-5 reconstruction from the physical orientation rows replayed all 1,036 trigrams, their coordinates and digits, against both CSVs and the stored JSON. The script left the corpus files in place. `scripts/work/W452/replay.py` provides the separate clock-first label-count replay. It checked the 84 main Eye assignments and 1,344 synthetic assignment scores. The deletion replay covered all 168 follow-up Eye assignment/window rows and 4,032 assignment/window rows from synthetic packets. The fixed-inventory and two-side count replays checked 113 and 97 target/control draws, respectively, and the final geometric audit independently checked 12,096 assignment/window rows.

A final check parsed all six scripts as Python 3.9, recomputed the two early ranks and the primary successor tail from the receipts, and exercised recurrence planting and replay on 32 eligible synthetic packets. The nine JSON receipts total 1,780,578 bytes. The largest is 655,126 bytes.

## Results

### Opening and primary transfer

| Physical CSV field, 1-based | Raw numeric column label | Full JSON index | Written body position | Body clock | Value |
| ---: | ---: | ---: | ---: | ---: | --- |
| 3 | 1 | 0 | Separate frame | — | Nine distinct panel values |
| 4 | 2 | 1 | 1 | 0 | 66 on all nine |
| 5 | 3 | 2 | 2 | 1 | 5 on all nine |
| 6 | 4 | 3 | 3 | 2 | 48 on E1/W1/E2. 49 on W2/E3/W3/E4/W4/E5. |

So literal raw numeric columns `2,3` are `66,5` for all nine. Written body positions `2,3` are `5,48` or `5,49`. The first body cell with disagreement has two values of multiplicities 3 and 6. The published `5,49` multiplicity survives the replay. The named trio in I2294-2 has value 49 along with E4/W4/E5. The ledger's apparent difference between one shared glyph and the fork at 2 is resolved by indexing the two common body glyphs and the distinct frame separately. [Sitting Pack 2314](../gather/SITTING_PACK_2314.md) · [F2294-8 and I2294-2](../gather/GATHER_2294.md)

The atlas covers 363 unique body cells, including 66 in `[24,48)`. Its 18 pre-existing passage links all lie within the verified split, five on the three-panel side and thirteen on the six-panel side. The mask reduces 864 possible primary pair-clocks to 427. It removes both endpoints of each catalogued passage from eligible positions in every candidate assignment.

| Split and window | Within | Across | Difference, percentage points | Inclusive rank |
| --- | ---: | ---: | ---: | ---: |
| Registered E3/W2/W3, `[24,48)` | 8/193 | 4/234 | +2.44 | 30/84 |
| Verified E1/W1/E2, `[24,48)` | 10/237 | 2/190 | +3.17 | 21/84 |
| Verified E1/W1/E2, `[48,96)` | 2/124 | 0/102 | +1.61 | 8/84 |

The primary transfer rule fails both the predicted membership and the rank. The planned synthetic arms flag 5/256 and 256/256 for the null and planted tail grouping. The later verified-split comparison also misses the designated 4/84 threshold. Within the two windows, the three-panel side contributes zero agreements. E4/E5 account for six of the first window's ten within-side hits.

### Does either window survive deleting a pair?

| Verified split window | Omitted within-side pair at minimum | Retained within | Across | Minimum contrast, percentage points | Inclusive rank, all / side-matched |
| --- | --- | ---: | ---: | ---: | ---: |
| `[24,48)` | E4/E5 | 4/229 | 2/190 | +0.69 | 15/84 · 6/40 |
| `[48,96)` | E3/E4 | 1/116 | 0/102 | +0.86 | 9/84 · 3/40 |

The late rank includes the one ineligible assignment at the conservative end of the tie count. On eligible assignments the late counts at least as extreme were 8 of 83 and 2 of 39. The ordinary early score flagged 6/256 field-only, 25/256 single-pair and 256/256 persistent-transfer controls. The joint rule flagged 0/256, 0/256 and 233/256, respectively, passing its control requirements.

The paired-window minimum gives upper tails .070 and .067 against inventory permutations and free-run rotations. The two held null cohorts flagged 3/256 and 7/256. The one-, three- and six-clock-per-window plants flagged 200/256, 256/256 and 256/256. The plants covered a median of 15, 45 and 81 within-side pair-clocks, respectively. With both sides exposed, the plants could place matches only at clocks 25–32 and 86–95 while holding the full opening, masked values and histograms fixed. Detection is strongest for effects of the scale planted here.

### Can one side produce the pooled score?

Across the 19 clocks where both sides can supply within-side comparisons, the three-panel side has 0/27, the six-panel side 9/152 and the cross-side rate 2/182. The two-sided score is −1.10 percentage points with tails .736 and .711. The pooled score is +3.93 percentage points with tails .025 and .030. Both miss their sensitivity rule.

| Matched control | Two-sided flags of 256 | Pooled flags of 256 |
| --- | ---: | ---: |
| Field only | 4 | 5 |
| Three-panel side only | 34 | 241 |
| Six-panel side only | 15 | 256 |
| Both sides | 256 | 256 |

Every planted packet placed all six scheduled agreements on each targeted side. Positive pooled transfer can result from agreement deliberately planted on just one side. The two-sided score distinguishes most of those cases. Its three-panel-only arm exceeds the fixed false-flag limit of 32 by two, so this follow-up's calibration is unclear. The observed one-sided counts and the earlier assignment decisions stand on their separate replays.

### Fork entropy and interior 66

The branching cohort at each depth shares its own exact prefix through the preceding clock. All-nine conditional entropy also includes cohorts that do not branch there. Values are in bits.

| Body clock | Branching cohort size | Successor counts | Branching cohort entropy | All-nine conditional entropy | Same cohort at next four clocks |
| ---: | ---: | --- | ---: | ---: | --- |
| 2 | 9 | 48×3, 49×6 | .918 | .918 | .918, .918, 1.753, 1.753 |
| 5 | 6 | 2×4, 23×1, 69×1 | 1.252 | .834 | 1.252, 1.252, 1.252, 1.792 |
| 9 | 4 | 2×3, 78×1 | .811 | .361 | .811, .811, .811, .811 |
| 20 | 3 | 33×1, 60×1, 77×1 | 1.585 | .528 | .918, 1.585, .918, .918 |
| 24 | 3 | 29×1, 69×1, 80×1 | 1.585 | .528 | 1.585, 1.585, 1.585, .918 |

There are no strict peaks and three tied maxima. At the first fork the apparent diversity is lower than two of the next four clocks.

| Panel | Interior 66 successors | Nonself reference transitions | Total variation |
| --- | --- | ---: | ---: |
| E1 | 62 | 94 | .989 |
| W1 | 62 | 98 | .959 |
| E2 | 62, 80, 77 | 109 | .963 |
| W2 | 62 | 97 | .969 |
| E3 | 73 | 132 | .992 |
| W3 | 49 | 119 | .983 |
| E4 | 68 | 114 | .974 |
| W4 | 18, 64, 47, 23 | 109 | .972 |
| E5 | 64 | 109 | 1.000 |

The pooled deviance is 100.826, with null median 105.830 and upper tail 789/1,000. The large raw total variation comes from one to four eligible successors per panel and an 83-label alphabet. Under the stricter coverage rule, three `66→62` transitions are a single copied clock (11→12) on the E1/W1/E2 opening, while W2 has the same transition at 64→65. Five transitions in five panels remain after removing opening and atlas cells. All five successor labels differ. Their ten exposed panel pairs fall short of the required 12. The matched recurrence nulls and their plant arm were skipped under the fixed rule, and the comparison is UNKNOWN.

The geometry audit tested 43, 39, 35 and 27 late windows of widths 8, 12, 16 and 24. Zero of the 144 windows had sufficient coverage across all 84 assignments after pair deletion. This is a label-free limit on those shorter common-length windows under the specified floor.

The only Eye outputs were glyph labels, positions and aggregate statistics. No decryption candidate was generated or selected for a readability check.

## Limits

The outcome concerns exact same-clock ciphertext labels outside the registered atlas cores under the stated windows and nulls. The assignment ranks use exchangeability of panel group membership as their reference. The inventory and rotation controls retain observed structure and break some other sources of cross-panel alignment. The result leaves a marker that affects only a local slot, a shift, a relabelling or a smaller effect open. It leaves the semantics of the opening and construction of the panels open. The panels, atlas and opening tree were previously exposed. No independent panel holdout or recovery gate ran.

## Next

Close W452 after the independent counts, four scoped follow-ups and the late-coverage audit. The usable late clocks cluster near the end of the fixed window, and the interior-66 sample falls short after conditioning on known copying. Further scans of these same pairs would reuse those observations. A new prediction based on independently specified source structure or additional panels would provide a new comparison.

WORK_SUMMARY id=W452 verdict=NOTHING readable=no gate=none eye_data=yes minutes=31
