# W385 — Try the two bear-eye charms as paired cribs (Codex worker, gpt-6.2-sol, 2026-12-05 06:09:40–06:38:32 UTC)

## Result

Neither quoted bear-eye charm fit the paired crib under the fixed chart. All 36 placements failed on the doubled L in “I’ll,” and both supplied-chart controls passed.
Allowing different glyphs for the same letter, or removing consecutive letter copies before substitution, produced no fit in the two triples. Within the opening-head menu, the nearest one-to-one fit required 62 glyph changes even with the reduced spelling.
A different chart at every position allowed eight crossed placements with zero aligned letter agreements. All eight failed when each position could only shift one shared chart.
Four additive placements needed two hypothetical one-pupil changes. Near-fits were ordinary under both matched nulls, and no Eye text was recovered.

## Test as fixed before running

Fixed at 2026-12-05T06:11:12Z before opening either derived Eye file or generating controls. The F2253-24 fact row fixes the English renderings below. The checker verifies the two uses in Sarmela's account and distinguishes the hunter acquiring senses from the bear losing sight. The item tests these two particular renderings. [Gathering fact row](../gather/GATHER_2253.md#L636) · [Source check](../check/CHECK_2253.md#L55)

- Hunting, **H** — `I'll take old Bruin's eyes along with the eye before, but not to be the only one`
- Cultivating, **C** — `I'll take old Bruin's eye and leave him with no sight`

Uppercase and keep only A–Z. The shared stem is `ILLTAKEOLDBRUINSEYE`, before the plural `S` in H and the opening `A` of `AND` in C. The whole suffix starts at the first differing normalized letter on each side. The two source lines keep their original singular and plural. The source alone predicts an adjacent `LL` in each stem.

Use canonical glyph ranks from `data/derived/messages.json` and `data/derived/trigrams.csv`. Drop raw index 0 from each panel, retain 66 at body index 0, and use zero-based body indices. The two opening triples are E1/W1/E2 with common-prefix length 24 and E4/W4/E5 with length 20. First divergence means the first index following the common prefix, including the first differing glyph in the test window. Verify each pair's divergence on both derived inputs. The primary uses the same start on both branches, either body index 0, 1 or the triple's first fork index. Consider all six ordered pairs of distinct panels per triple, H first and C second, for 36 settings. Read forward and fit no cipher key beyond the local constraints imposed by the supplied text. [Eye facts 1–3, 43 and 98](../EYE_FACTS.md) · [Recorded fork representatives](../POSTDIV_20261110.md#L5) · [Full opening tree](../DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md#L48)

Learn one partial letter-to-glyph bijection from H's shared stem. Freeze it for forecast credit. First require all of C's stem to match the same chart. Each held-out suffix cell gets forecast credit only if its letter was bound in H's stem and the observed glyph equals that prior assignment. Check the two complete suffixes, including a common bijective extension to previously unseen letters, with no contradictions. Both branches need at least eight post-stem forecasts and an exact replay of all supplied cells to qualify. Read every qualifying Eye result in full. Supplied text alone counts as crib compatibility. Re-encrypt and independently replay any credible readable Eye result before widening.

The score is the count of qualifying settings across the entire menu. Run 999 draws with Python `Random(3852253)`. Shuffle H's whole suffix and C's whole suffix independently, keeping their lengths, exact letter multisets and common stem. Each draw uses one permuted pair across all 36 settings. The inclusive tail is `(1 + number of null scores at least the Eye score) / 1000`, retaining ties and duplicate draws. A lead needs a positive score and tail at most .01. Zero exact fits closes the declared conjunction of literals, chart and placements. A zero score with an exact fit would still be reported as compatibility. No search cap applies to this finite menu.

Run two supplied-chart packets with `Random(3852266)`, placing H/C at E1/W1 start 0 and W4/E5 start 20, respectively, in separate nine-panel packets with the published lengths. Use one fresh injective A–Z chart per packet and legal rank filler with no adjacent repeats outside the supplied spans. Use `I` mapped to 66 when the crib opens the body. Permit the positive controls to contain the literal `LL` and to differ in opening geometry from the Eyes. Grade both with the full menu and the same 999 draws. In each packet also swap the full branch assignments and confirm the ordered setting reverses. Then delete the plural `S` from H in both explicit comparisons, scoring a singularized source against each intact packet and scoring the intact source on each singularized packet. A swap must fail at the original ordered coordinates and pass in reverse, and each singularized comparison must fail at its nominated coordinates. Report any off-site survivors. Use the existing W221 chart binder and W134 physical framing check. Independently rebuild the indexed glyphs from CSV and compare every equal/equal, unequal/unequal and conflict pair for every Eye placement, including the first chart conflict. Regrade the null menus by comparing joint equality signatures.

Targeted searches of `notes/IDEAS.md` and `data/research-map.json` found earlier paired crib screens under different sources and methods. W299 used two Finnish Kalevala excerpts and W341 used the fire-eyed bird lines. Neither the bear quotations nor a prior test of their exact pairing appeared in those searches. W385 changes the source and tests the held suffixes under one chart spanning the full pair. [W299](WORK_W299.md) · [W341](WORK_W341.md)

### Follow-up 1 — Cross the stated starts

Fixed at 2026-12-05T06:15:32Z after the synchronous result and before scoring crossed starts. Keep both literal strings, source nulls, chart, forecasting and decision rule. Choose each branch start independently from its same three allowed indices in the same triple. Replay 108 settings, 36 already tested and 72 new, and rerun the 999 suffix draws against the full 108. Grade the supplied-chart controls under the expanded menu. Since every body has no doubles, the training `LL` is an exact obstruction at any in-bounds start. Check whether it is first in each case and retain all other induced contradictions separately.

### Follow-up 2 — Test two explanations for the doubled L

Fixed at 2026-12-05T06:15:32Z before grading either alternative. Keep the two full renderings, ordered assignments to distinct panels in one triple, canonical ranks and forward reading. In each branch allow every integer start from 0 through its triple's fork inclusive, independently, for `6 × (25² + 21²) = 6,396` settings. Include the 108 originally permitted settings as a fixed subset. Test these two model changes.

- **Stationary homophones.** Each glyph always decodes to one letter, but several glyphs may decode to the same letter. Learn glyph meanings in H's stem. Count a held prediction only when a glyph whose meaning was frozen by that stem reappears with the correct letter. Require an exact common extension, eight or more such predictions in each suffix, and an inclusive tail at most .01 against 999 full-menu suffix permutations with seed 3852253. The score is the count of exact settings meeting both forecast minima. The control qualification is at least 18/24 positive planted sites detected and at most 2/24 background packets flagged by the same full-menu tail. Keep the 108-site subset descriptive.
- **Common clocked bijection.** Permit a different chart at every absolute body index, identical across the two selected branches at that index. At every overlapping time require equal glyphs if and only if the two known plaintext letters agree. A time with only one supplied cell fits by construction. The menu's complete consistency is an exact feasibility check. This model cannot predict a letter at a different clock, so a feasible site establishes compatibility only. Report stem and suffix contradictions by direction.

For structure-matched controls retain public lengths, first body glyph 66, the entire pairwise opening tree and no adjacent repeats. Before planting, count the sites where the known letters already disagree inside an identical opening, plus sites with equal aligned letters at the first differing glyph for the clocked model. These conditions are exact necessary checks. For the stationary arm, use seed 3853852 and 24 positive/background pairs, split evenly among original-aligned, original-crossed and newly allowed starts, sampled without replacement from each feasible group if possible. Construct the nine panels in absolute clock order, keeping required prefix equalities and fork inequalities. Use disjoint sets of three ranks per letter for positive observations and uniform ranks for unforced cells. Prefer the letter's usual rank when legal, using its other two ranks as needed at adjacent repeats or fork inequalities. Prioritize forced groups at each fork. Use a fresh shared rank bank per packet. Pair the positive carrier with an opening-tree-preserving, no-double carrier with no forced text. Recheck all fork depths and round-trip each forced span. Independently re-evaluate the exact stationary decisions by grouping positions by glyph and the clocked decisions by indexing the two branches by absolute cell. Regrade stationary null scores from the independent constraints, and verify clocked checks on reduced exhaustive cases plus both one-letter and one-glyph conflict directions.

### Follow-up 3 — Test one clock shift shared by all letters

Fixed at 2026-12-05T06:21:30Z after the clocked comparison and before testing shift constraints. Keep all 6,396 sites. At absolute body time `t`, require `glyph = B(letter) + d(t) mod 83` for one static injective letter chart `B` and an arbitrary offset `d(t)` shared by the branches. This allows adjacent equal letters to emit differently and includes constant, linear and periodic additive offsets. At a shared time, subtract the two emissions and constrain the difference of the two letter names. Distinct letters must have distinct names. Test exact existence by graph potentials, cycle consistency and disjoint cyclic translations of any disconnected components. Positions with only one supplied letter can always choose their offset. Count candidates, contradictions and unresolved cases for the same menu groups. A survivor would establish compatibility only. No uncribbed letters or Eye chart may be emitted.

Check sensitivity to one or two corrupted glyph cells. One inconsistent time in the unrestricted clocked-bijection model needs one repair, so a site with more than two such times cannot fit under this budget. For every other site, test exact additive feasibility after removing at most two entire aligned times from the difference equations, counting the minimum required. At a removed time a single edited glyph can restore the equation while keeping the other glyph fixed. The repair ignores possible adjacent doubles in the hypothetical corrected ciphertext, so the minimum is conservative when that additional constraint is imposed. Restrict exact replay of edits to synthetic controls. Independently solve the modular equations by elimination and exhaust the bounded sets of removed times. Include reduced exhaustive finite-chart checks of cycle, injectivity and packing logic.

Use controller seed 38522535. Plant eight fresh additive packets in each of the three placement groups, drawing without replacement among sites compatible with the public tree under a common clocked bijection. Preserve the lengths, initial 66s, no doubles and all fork depths, and re-encrypt both supplied spans under the planted law. In eight additional matched cases with two source-letter matches after the fork, alter one and then two of the matched glyphs in C, avoiding adjacent doubles, and require minimum one and two repairs respectively. In eight cases with the same unequal ordered letter pair repeated after the fork, change one C glyph without producing either a new aligned agreement or an adjacent double. This keeps the arbitrary-clock bijection legal and must introduce a nonzero additive cycle with minimum one repair. Report exact synthetic classifications and any unresolved stage.

At 2026-12-05T06:21:58Z the source-only geometry audit found six feasible original-aligned sites, so cover all six once and draw two additional sites from those six for independent chart and offset draws. The rule and Eye menu stay as fixed above.

### Follow-up 4 — Remove consecutive letter copies before substitution

Fixed at 2026-12-05T06:25:14Z before computing these scores. Apply one deterministic source convention to both renderings. Collapse every maximal run of the same normalized letter to one, including runs where normalized words meet. Keep all other letters and the complete continuations. Test the same 6,396 starts under the original one-chart procedure, including the two thresholds of eight stem-trained forecasts. For a lead require a positive count and inclusive tail at most .01 against 999 full-menu suffix permutations with seed 38522534. Independently shuffle each collapsed suffix preserving its length and exact letter inventory, redraw any suffix with an adjacent repeat inside it or across the stem seam, and keep the shared stem unchanged. A zero unchanged by these comparisons closes the declared reduced spelling. It gives no credit to a different translation.

Use the published opening-tree constraints to find which sites could contain both transformed renderings under a shared static chart while retaining no adjacent repeats. Check required equalities within shared prefix nodes, inequalities at forks and adjacency between forced letters. Draw 12 positive and 12 paired no-text controls with seed 3853854, sampling up to four from each supported group and using remaining eligible sites to fill unrepresented groups' allocations. Preserve the same full geometry as in Follow-up 2. Require at least 10/12 positive nominated sites detected and at most 1/12 background packets flagged for a lead. Replay the geometry and all exact and null results independently.

For both original and run-collapsed text, measure the exact minimum number of observed cells that would have to change at each placement if an arbitrary static bijection were true. Solve a maximum-weight assignment between plaintext letters and glyph ranks, with weight equal to their frequency as a paired observation. Every candidate chart then keeps exactly its total matched weight. These are relaxed counts allowing replacement with any legal rank, including corrections that would introduce adjacent repeats. Two wrong observed cells can rescue a placement only when the minimum is at most two. Independently check all matching dual certificates and compare reduced cases and the minimum-scoring Eye sites by a separate exhaustive or subset optimization. Emit counts, no repaired ranks, chart or text.

### Follow-up 5 — Calibrate the arbitrary-clock compatibilities

Fixed at 2026-12-05T06:25:14Z before generating any comparisons. Keep the original literals and the 6,396-site arbitrary-clock menu from Follow-up 2. Report the count of exact fits and the greatest number of equal-letter aligned cells at any exact fit, taking zero when none fit. Use two 399-draw conditional controls. Fix the observed first 25 body cells of all nine panels in both. With seed 3853855, permute each panel's remaining positions preserving its exact histogram and reject a panel draw with an adjacent repeat, including at the seam, allowing 10,000 attempts before marking that arm incomplete. With seed 3853856, permute ranks not present in the corresponding panel's fixed head independently for each panel. This preserves the entire within-panel equality pattern and the multiplicity multiset while varying labels between panels. Independently verify the invariants and repeat both ratings with a separate representation of the aligned equalities. Use inclusive tails and a factor of four for the two scores and two control types. These remain calibration for a compatibility model with no cross-clock forecasts.

### Follow-up 6 — Check one-pupil errors in the close additive cases

Fixed at 2026-12-05T06:30:35Z after the relaxed edit counts and before considering any pupil replacements or additive null scores. Reuse the two canonical inputs and all 6,396 placements. A physical edit changes one of the three base-five digits in one observed trigram to a different digit and leaves its resulting rank in 0–82. Allow changes only after the selected triple's fork, preserve no adjacent doubles in the corrected bodies and retain the original starts. Exhaust up to two different cells, permitting edits to both branches at the same time. The relaxed cell-error minimum from Follow-up 3 is a necessary bound, allowing all greater-than-two sites to be skipped. For the other sites test the altered difference constraints by graph potentials and component packing. Independently generate alternatives by scanning all 83 ranks and replay feasible repair decisions by modular elimination. Emit minimum counts or greater than two, with no changed ranks. Check the existing eight matched agreement-edit carriers with a one-pupil change and then two one-pupil changes, and the eight cycle carriers with a single one-pupil change that leaves the two aligned glyphs different.

Independently of pupil restrictions, compare the count of at-most-one relaxed cell-error fits to the two 399-packet conditional nulls fixed in Follow-up 5. Reselect across the same entire 6,396-site menu for every draw. Reuse their exact seeds, preserved head and drawing rules. Count any site whose equations are feasible without repair or after removing one overlapping time, even if the implied pupil change would be illegal. Use the inclusive upper tail and adjustment for two nulls. This comparison addresses the observed closeness under the additive model. A positive diagnostic would still require new confirmation because the relaxed repair count was investigated after the fixed original screen.

### Follow-up 7 — Finish the stationary menus over both triples

Fixed at 2026-12-05T06:33:33Z before scoring any later placement. Use each ordered assignment of H and C to distinct members of either opening triple. Take every pair of independent whole-span starts that fits in its two bodies, including starts past the fork. Run the literal stationary homophone arm from Follow-up 2 and the run-collapsed one-to-one arm from Follow-up 4 unchanged, except for the larger placement menu. The untouched literal one-to-one arm has the same adjacency obstruction at every start. Keep at least eight stem forecasts per suffix, the same suffix randomizations and the full-menu fit count. A new qualifying count needs an inclusive tail at most .005 in its arm to allow for the two menus. Record exact single-leg fits and exact paired fits separately. Verify all decisions by independent grouping or previous-occurrence signatures, including the later-window null scores.

Use controller seed 3853857. For each chart arm generate 12 fresh supplied-chart plants and 12 paired no-text controls, six assigned to each triple, sampling without replacement from sites where both starts are strictly past the fork. Preserve the same lengths, entire public tree and no doubles using the earlier law for the respective arm. Require at least 10/12 positive nominated detections and at most 1/12 background flags in each arm. Omit late arbitrary-clock variants because they can separate the two supplied spans completely and thereby remove all shared-clock constraints. This completes forward stationary searches for the two fixed renderings in the two selected triples.

## What was run

Python 3.9 ran the scripts below with `-B` from the repository root. Read only the pinned source notes, the two derived Eye files and W385 receipts. No corpus regeneration was run because `scripts/corpus.py` rewrites the derived files. All code and receipts stay in the W385 paths.

| Script under `scripts/work/W385/` | Arguments in order | Runtime by stage, seconds |
| --- | --- | --- |
| `screen.py`, `replay.py` | `plants`, then `eyes`, then `crossed`, each immediately followed by its replay | 0.30 / 1.28, 0.17 / 0.58, 0.47 / 0.80 |
| `alternatives.py`, `replay_alternatives.py` | `controls`, then `eyes`, each followed by its replay | 6.55 / 18.02, 0.48 / 1.26 |
| `additive.py`, `replay_additive.py` | `controls`, then `eyes`, each followed by its replay | 0.73 / 2.00, 0.32 / 0.89 |
| `collapse.py`, `replay_collapse.py` | `controls`, then `eyes`, each followed by its replay | 22.86 / 11.31, 2.69 / 1.73 |
| `margin.py` | No arguments | 30.66 |
| `clock_nulls.py` | No arguments | 5.12 |
| `pupil_errors.py` | No arguments | 41.35 |
| `later_windows.py` | `controls`, `verify-controls`, `eyes`, `verify-eyes` | 17.49, 117.63, 3.15, 10.24 |

The primary binder reused W221's chart logic and W134's parser. The independent physical check rebuilt each raw trigram from JSON pupil orientations in CSV row order, including all 1,036 raw trigrams and their 3,108 pupils. It verified the 1,027 retained cells and both published divergence depths. The 25 receipts total 1,986,093 bytes, with a largest file of 761,185 bytes. [Scripts](../../scripts/work/W385/) · [Receipts](../../results/work/W385/)

## Results

### Fixed chart and crossed starts

The normalized H and C are 61 and 41 letters long. H carried 36 potentially forecastable suffix cells and C carried 15. Every fixed and crossed Eye placement failed on H stem offsets 1 and 2, both `L`. For E1 at start 0 those body cells contain 5 and 48. Since the bodies have no adjacent doubles, the conflict holds for any other in-bounds placement of the unmodified stem under this chart. No Eye candidate reached a suffix forecast. [Primary screen](../../results/work/W385/primary_eyes.json) · [Crossed screen](../../results/work/W385/primary_crossed.json)

| Comparison | Eye settings | Exact fits | Qualifying score | Null scores at least as large | Inclusive tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Synchronous starts | 36 | 0 | 0 | 999/999 | 1.000 |
| Independent starts | 108 | 0 | 0 | 999/999 | 1.000 |

Both intact positives passed and re-encrypted all 102 supplied cells per packet. Each attained a score of one and p = .001 in both menus. Swapping the planted branches made the original ordered site fail and the reversed assignment pass, with no additional exact settings. All four singularized comparisons failed throughout both menus. The positive packets deliberately allowed source-mandated doubles. A shuffle of the source suffixes leaves the `LL` conflict fixed on the Eyes, so those null scores tie by construction. [Control packets](../../results/work/W385/primary_plants.json)

The direct CSV pair replay checked all 185,436 unordered cell pairs from the synchronous menu and 556,308 from the expanded menu. Across the original 36 settings, 638 pairs agreed in both source and glyph, 170,472 differed in both, 2,292 had equal glyphs for different source letters and 12,034 had different glyphs for the same source letter. It independently reproduced all first contradictions and shuffled-menu scores. [Fixed replay](../../results/work/W385/replay_eyes.json) · [Crossed replay](../../results/work/W385/replay_crossed.json)

### Homophones and clocked charts within the opening heads

| Placement group | Settings | Stationary homophone stem pairs reaching suffix checks | Stationary homophone exact | Clocked bijections consistent with public fork geometry | Clocked bijection exact on the Eyes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original aligned | 36 | 0 | 0 | 6 | 0 |
| Original crossed | 72 | 0 | 0 | 48 | 4 |
| Other starts through the fork | 6,288 | 6 | 0 | 486 | 4 |
| Total | 6,396 | 6 | 0 | 540 | 8 |

In the stationary homophone arm, 5,360 H stems failed, followed by 1,030 C stems. Two of six surviving stem pairs had enough opportunities for forecasts in both suffixes. Both contradicted the supplied continuations. All 999 shuffled scores were zero, giving p = 1.000. All 24 supplied-chart positives passed with tails at most .01, and zero of 24 geometry-matched backgrounds flagged. The independent scorer agreed on 307,008 synthetic placements, 6,396 Eye placements and 48,951 stationary null scores. Reduced chart enumeration covered 1,296 stationary and 3,888 clocked cases. [Alternatives](../../results/work/W385/alternatives_eyes.json) · [Matched controls](../../results/work/W385/alternatives_controls.json) · [Independent replay](../../results/work/W385/replay_alternatives_controls.json)

The eight arbitrary-clock fits all crossed E1/E2 or W1/E2. The hunting span began at 24 and the cultivating span at 1 or 2. Their overlaps were 18 or 19 cells long, with no aligned equal source letters, so the fits certified inequalities only. The fixed-head position null produced 0–34 exact fits and the fixed-head glyph-renaming null 0–10. The count of eight gave raw upper tails .990 and .7125. The best exact fit on the Eyes had zero equal-letter support, giving tails of 1 in both nulls. All four adjusted tails were 1.000. Both nulls completed 399 distinct packets and agreed under both scoring implementations. [Conditional clocked nulls](../../results/work/W385/clock_nulls.json)

### Additive clocks and local error sensitivity

No set of shared additive shifts fit the observed input. The first certificates for six of the eight arbitrary-clock survivors were nonzero cycles in the letter-difference equations. The other two certificates forced distinct letters to share one chart rank. With arbitrary rank corrections, six of 6,396 placements could fit after one changed cell, six after two, and 6,384 needed more than two. The additive controls accepted all 24 intact carriers and returned the expected minima on all 24 adverse trials. Independent modular elimination rechecked all Eye settings and 1,690 repair subsets and agreed with 10,109 reduced exhaustive checks. [Additive screen](../../results/work/W385/additive_eyes.json) · [Replay](../../results/work/W385/replay_additive_eyes.json)

When each edited glyph could change only one pupil and no doubles could be introduced, zero placements survived one edit, four survived two, and eight of the original 12 near-fits failed that budget. The four settings again involved the same two unordered panel pairs. All 24 synthetic pupil-edit trials recovered their known minimum. The relaxed score of six at-most-one-edit placements had inclusive tails .345 and .120 under the two matched nulls, adjusted to .690 and .240. The apparent closeness supplies no lead. This calculation tested compatibility of hypothetical ciphertexts without changing any input. [Physical edit and near-fit nulls](../../results/work/W385/pupil_errors.json)

### Consecutive-copy reduction and static edit margins

Removing adjacent repeats shortened H to 58 letters and C to 40, with an 18-letter shared stem. H lost the doubled `L`, a doubled `E` across “the eye” and a doubled `T` across “not to.” The unchanged suffix rule then had 34 and 15 forecast opportunities. All 6,396 Eye placements still failed on H's stem. All 12 structure-matched positives passed, and zero of 12 backgrounds flagged. The 999 distinct no-double suffix permutations all scored zero, giving p = 1.000. Independent replay checked all 153,504 control placements and 6,396 Eye placements. [Run-collapse screen](../../results/work/W385/collapse_eyes.json) · [Controls](../../results/work/W385/collapse_controls.json) · [Replay](../../results/work/W385/replay_collapse_controls.json)

| Starts through the first fork | Fewest rank changes, 102 literal cells | Fewest rank changes, 98 run-collapsed cells |
| --- | ---: | ---: |
| Original aligned | 66 | 62 |
| Original crossed | 75 | 70 |
| Other starts through the fork | 66 | 62 |

All 12,792 exact assignment optima passed dual checks. A separate residual-flow implementation matched the minimum sites in each group and agreed with direct enumeration on 7,380 reduced cases. The calculation did not emit repaired glyphs or charts. [Assignment margins](../../results/work/W385/margin.json)

### All in-bounds stationary placements

| Full stationary menu | Ordered pairs of whole-span starts | Exact H legs | Exact C legs | Exact pairs | Inclusive tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Literal with homophones | 43,838 | 0 | 0 | 0 | 1.000 |
| Run-collapsed with a one-to-one chart | 47,050 | 0 | 0 | 0 | 1.000 |

In the homophone menu, twelve stem pairs reached suffix checks and three had enough forecast opportunities on both sides. No suffix pair was compatible. The collapsed arm had zero joint-stem candidates. All 999 shuffled scores in each arm were zero. All 24 supplied-chart positives passed with p = .001, and zero of 24 paired backgrounds flagged. Independent replay checked all 2,181,312 control placements and all 90,888 Eye placements. In the later-window receipt, the homophone counts are ordered by zero, one and two starts past the fork. [Expanded Eye receipt](../../results/work/W385/later_eyes.json) · [Controls](../../results/work/W385/later_controls.json) · [Independent replay](../../results/work/W385/later_verify-eyes.json)

The two supplied English renderings were read in full. No Eye placement produced a readable output, and no chart was fitted from unknown Eye plaintext. No recovery gate was run.

## Limits

The conclusions cover only the two pinned English translations, the stated normalization or consecutive-copy reduction, the tested panels and the declared chart laws. The full stationary menus allow independent forward placements. Clocked and additive comparisons are limited to starts through the respective first fork. The relaxed and one-pupil repairs are bounds on these fixed charts. JSON and CSV supply independent checking routes and share source provenance. The fixed-head nulls condition on the observed prefixes and estimate comparison distributions for their particular rearrangements. The underlying plaintext, other translations, transcription error rates and stateful encoders remain unknown.

## Next

No further W385 run is proposed. The tests exhausted the forward stationary windows in both triples, then checked clock variation, doubled-letter handling and local errors where the opening premise has predictive content. Further widening would require a separately sourced translation or a separately motivated stateful rule.

WORK_SUMMARY id=W385 verdict=NOTHING readable=no gate=none eye_data=yes minutes=29
