# W395 — Test phase pooling against distinct shifts on separate panels (Codex worker, GPT-6.2 Sol, 2026-12-05 06:51:49–07:51:58 UTC)

## Result

The separate-panel gain called all 32 distinct-shift controls in both editions, so the registered holdout failed the exact-shift qualification.
All 16 exact-pair packets called, and 4/8 English and 6/8 Finnish packets recovered at least 12 exact pairs.
With the glyph order and alphabet supplied, the exact wire filter found the unique true start mask on every paired packet and rejected all 48 original controls.
All 24 deliberately constrained nearest wires had exact paired representations and still called. A known-book source prior resolved the chart type on those fixtures.
On the reused original-size cohort, the absolute fit plus the conditional phase score met the pairing and call criteria on 13/16 paired packets and called 0/48 controls.
The task used synthetic wires and produced no Eye plaintext, Eye-data result or owner-gate credit.

## Test as fixed before running

Fixed 2026-12-05T06:53:03Z. The targeted ledger and map check found I2257-11 and no record of this combined test. W350 C learned a perfect matching with known common starts. W376 B found predictive aliases when all nine panels contributed fitting cells, E transferred a grouping to three unseen panels against Euler alone, and G tried an equality discrepancy with the within-panel split. W395 uses B's clock-preserving alternatives with E's panel separation. [W350](WORK_W350.md) · [W376](WORK_W376.md)

- Use only the pinned local Gutenberg Kalevala editions 5186 and 7000 as sources, normalized as in W376. Draw eight new matched quartets per edition, indices 0–7, from whole runos XLIV–L. Use `W395|primary` with B's seed fields, uniform legal start draws and 256-proposal cap. Draw runos with replacement and disallow overlapping source intervals within an edition, including with W376 G. Recover the G exclusions by rerunning B's pinned generator in memory with G's runo remapping, original seeds and caps. Check the historical training and holdout commitments against regenerated opaque inputs. Only the original generation receipt is read. W376 F used whole-runos reference frequencies including XLIV, without sampling planted windows there. The new source windows share the poem and edition with W376.
- Match the three natural arms on normalized source windows, phase scaffold, glyph permutation, framing and start mask. Use B's uniform spaced anchors for 17 exact duplicate shifts, its anchor/+1 nearest-neighbor arm and its independently uniform 34-distinct-shift arm. Keep E1 at start 0 and sample the other eight starts from a uniform nonzero mask over 0 and 17. Jointly require every natural arm to have the nine W376 panel lengths (98, 102, 117, 101, 136, 123, 118, 119, 113), initial 66, the full 83-glyph palette among encrypted cells, and no adjacent doubles including the frame boundary. Add the paired arm's endpoint-fixed Euler twin, using the same namespace and W376's sampler. Require a changed packet, preserve each panel's first 24 framed positions, endpoints and complete directed bigram counts. Keep all four intended tickets in the denominator after a proposal/Euler cap or failed condition.
- Hide edition, arm, sources, shifts and true starts behind opaque tickets. Train on the full suffix after the first 24 framed positions in E1 through W3 (533 cells). Use W376 E as written, with 32 candidate masks, 561 edges per mask, all `33!!` perfect matchings per mask, six leave-one-panel-out folds, add-one gain, 10⁶ integer rounding, and lexicographic ties. Seal the grouping, training masks and certificate before opening the registration prefixes of E4, W4 and E5. Register each on its first 24 post-mask cells by maximum pooled likelihood across starts 0 and 17, with exact ties to 0. Seal registrations before opening the final half of the same entire post-mask suffix (140 cells in aggregate), and score pooled and separate log probabilities at the pooled start, using only training counts. Keep E's separately registered absolute score as a diagnostic. Also use zero-width registration (all 0), true test starts with the learned training model and, after sealing, true starts and the nominated scaffold as separate diagnostics. No diagnostic changes the test decision. Keep the 75 CPU-second per-arm fit cap, with no transfer of time between arms. Count caps as unresolved and allow neither a call nor inferred pairs without a completed run.
- A packet calls when its pooled-minus-separate gain Δ is at least +0.02 nats per glyph. Qualification requires at least six of eight paired packets both calling and matching at least 12 of the 17 exact pairs, and at most one of eight calls in each of the three control arms, separately for both editions. Report a predictive alias separately for any edition/control with at least six of eight distinct-shift calls, regardless of scaffold recovery or paired qualification. Report every capped unit out of the frozen eight and use completed calls to bound rates. A cap-dependent comparison remains UNCLEAR. This is a fixed synthetic discrimination benchmark with four arms and one qualification width. No population p-value is assigned.
- Independently replay the source draws and rotations in every natural arm, check Euler invariants, rebuild all phase histograms and probabilities, check exact start choices using rational products, and verify W376's matching certificates with its separate edge builder. Recheck each call by comparing the independent pooled-to-separate likelihood ratio to exp(140 × .02) at high precision. The predictor emits probabilities, phase pairs and starts. There are no candidate plaintexts, Eye inputs or owner recovery-gate runs.

Owned paths are this note and `scripts/work/W395/`, `results/work/W395/` and `generated/work_W395/`. Inputs are the requested local briefing, queue and conventions, targeted ledger and map matches, W350/W376 notes and named helpers and their local dependencies, W376's `congruence_generation.json` receipt, and the two editions. Neither derived Eye file is an input.

### Follow-up A — Test exact wire feasibility with the naming and starts supplied

Fixed 2026-12-05T06:59:22Z. Apply a stronger conditional test to the same disclosed quartets once the primary audit finishes. W350 D asked for a different pairing on paired wires with known resets. Here, ask whether any chart with exactly 17 doubly used shifts can generate each natural or Euler wire with the common naming permutation and true panel starts supplied. Decode into contiguous normalized letter-rank alphabets of size 26 in English and 28 in Finnish. Require different ranks across physically adjacent retained encrypted cells. The external 66 is framing and has no rank. Use four nested views, the 533 fitting cells, those cells plus 72 registration cells, those plus 140 scoring cells, and all 1,018 encrypted cells. Keep physical offsets and omit adjacency constraints across skipped cells. A full admissible witness must reproduce every glyph, including the leading frame, under a legal paired chart. Rank-valid strings need no natural-language plausibility.

Use a complete phase-pair/shift cover and a separate phase-by-phase search with literal rotated read tables. Each gets 1.5 CPU seconds and 100,000 nodes per view per ticket. One independently re-emitted witness decides admissibility. Call a rejection only if both routes exhaust. Test both against exhaustive 4- and 6-phase examples with variable starts before grading. Report the full-wire condition as separating only if at least six of eight paired wires are admissible and at most one of eight in each control arm is admissible, including unresolved upper bounds. Report predictive calls with a checked full-wire rejection, and report any full-wire admissibility in a distinct-shift control separately as a physical rank-alphabet alias under the supplied information. Earlier masks are descriptive and the primary grade stays fixed.

Audit correction at 2026-12-05T07:03:54Z. The independent physical verification rejected the phasewise solver's attempted terminal witness because it used a shift once. The phasewise search now requires every used shift to occur twice at its terminal node. The exact-cover search, inputs and rule are fixed. The first launch also needed a local driver import correction before reaching the searches. The restarted stage reruns the small exhaustive checks and both whole searches.

### Follow-up B — Increase fitting exposure on the same charts

Fixed 2026-12-05T07:04:17Z after the primary score and replay. Both distinct-shift controls called on every ticket even at registration width zero, so this test isolates sparse fitting as an explanation. Reuse the 16 primary layouts and the same three unseen panels per ticket. For each of the six fitting panels, draw three additional natural windows from runos I–IX of its edition. Each additional wire has 126 framed cells and uses the primary quartet's chart, naming and that fitting panel's planted start. Use the primary normalization and joint leading-66/no-double legality across all three natural arms. The paired wire supplies the ordinary endpoint-fixed Euler twin. Retain the first 24 framed positions only for legality and Euler generation, then give E the remaining 102 cells, exactly three full 34-phase cycles.

Within each edition draw in primary index, extension-block and fitting-panel order. Sample one start uniformly over the union of eligible windows in increasing runo and start order. Disallow overlap across all added windows within each edition. The seed syntax is `W395|exposure|<edition>|<index>|<block>|<body>|start`, with block 1–3 and body 0–5. For Euler draws use W376's sampler with namespace `W395|exposure` and index field `<index>|<block>|<body>`. Permit an individual identity Euler extension, with the original twin retained. If the union is empty or an Euler draw caps, retain the prior complete doses and mark this and larger doses incomplete. Check the original full palette and all added wire invariants.

Prepend each complete block to its original fitting panel in block order. The 102-cell increments preserve the original phase coordinates and keep the six leave-one-panel-out folds on the same panel groups. Compare 533, 1,145, 1,757 and 2,369 total fitting cells. The three unseen panels, scored cells, 32-mask menu, width-24 registration rule, and gain and pair thresholds stay fixed. Keep the 75 CPU-second cap per ticket and new dose. Use zero registration and oracle starts as diagnostics. Seal groupings, then registrations, then scores independently for each dose. Replay every added physical wire, draw rank and Euler invariant and check the matching and scores again. Call the higher-exposure version a separation only if a dose passes W395's original arm-wise decision rule in both editions. Report predictive-alias calls at each dose, including if more data improves correct pairing while the predictive aliases survive. This is a matched exposure diagnosis with previously disclosed charts and reused test cells, with no change to the primary grade.

### Follow-up C — Hide the starts from the exact wire filter

Fixed 2026-12-05T07:07:56Z after A. Use the same 64 full wires and keep the glyph naming permutation and alphabet size supplied. Enumerate all 256 masks, including common reset, with E1 fixed at zero. Prune a mask only if at least one phase's all-cell rank domain is empty. Independently rebuild the 256 domains per ticket from rotated inverse tables and confirm every pruning decision and its first conflicting phase. On every survivor apply A's two completed routes with the same per-mask budgets. Keep a separate 10 CPU-second total search cap per ticket across survivor checks. Count an exact case rejection only when every start mask is ruled out. Admit a case when there is a physically replayed witness at any mask, and report lower and upper bounds on the number of admissible masks when a cap intervenes. Seal the mask decisions before rejoining the primary arm and true-start metadata. This uses full wires rather than the primary held-out score and reuses the A cohort.

Use the same arm-wise 6/8 paired and ≤1/8 control criterion as A. Record whether the true start is uniquely admissible on admitted paired packets and whether admissibility changes after supplying a cyclic rotation of the same naming order on the fixed tiny oracle. Check unary domains against exhaustive held-out small keys with both start origins, and check that re-emission rejects malformed multiplicities and two altered glyphs. This conditional test can verify starts in the specified chart model when it passes. Its inputs still supply the glyph naming order and alphabet shape.

### Follow-up D — Plant nearest-neighbor wires that also admit a paired chart

Fixed 2026-12-05T07:10:13Z after C. The conditional filter rejected the ordinary distinct-shift controls. Test a stronger alternative by drawing 12 fresh chart-matched triples per edition in runos XXXVIII–XLIII, a band W376 used for reference frequencies, with no W376 planted windows. Use B's paired and nearest-neighbor charts, same two start origins, shared glyph naming, fixed nine lengths, runo sampling with replacement, and 256-proposal cap. Under the neighboring chart an anchor-plus-one phase reads a natural rank one slot higher than the anchor. Precompute eligibility such that adding one to the source rank at those phases stays inside the edition's alphabet and introduces no adjacent equal ranks. The other phases keep the source rank. The constrained nearest-neighbor wire then has a second, exactly paired representation under the anchor chart. Its distinct shifts and natural source remain legal.

Opaque arms are the paired and constrained nearest wires on the same natural windows, and an ordinary nearest wire on different windows from the same assigned runos and chart. For each panel draw the constrained window uniformly first, then the ordinary window uniformly from remaining joint paired/neighbor legal windows in that runo. Disallow overlap across both kinds of window within each edition. Require the complete encrypted palette and framed no-double anatomy in each emitted arm. Use namespace `W395|dual-wire` with B's purposes for chart draws and `start|<body>|<constrained-or-ordinary>` for windows. Record the support loss due to the extra rank condition before each constrained draw. Run unchanged E with the 75 CPU-second cap and the same staged seals. Also apply C's 256-mask filter with supplied naming on each wire, with separate sealed outputs.

Verify every constrained nearest wire twice, by independent natural re-emission under the 34-shift key and by explicit rank edits and paired wheel re-emission. Replay the ordinary eligibility, all physical atoms and E's certificates and scores independently. Report the construction as a transferable predictive alias in an edition if at least nine of twelve constrained nearest packets both have the checked dual representation and call under width 24. Report C admissions on the ordinary nearest arm for comparison, with caps in the denominator. The constructed cohort tests a source-conditioned counterexample to identifying which chart generated a wire.

### Follow-up E — Exclude shared shifts using glyph counts without the naming order

Fixed 2026-12-05T07:15:02Z. C depends on the naming order. Test the necessary condition available with only glyph labels and the alphabet size. Two phases with equal shifts can jointly display at most the edition's alphabet size in distinct glyphs, because they use the same shifted alphabet. For each of the 256 anchored start masks, rebuild the observed phase supports and retain exactly the edges whose union fits 26 English or 28 Finnish ranks. A wire is excluded by this condition only if no mask has a perfect matching of those edges. A surviving mask and matching verify this necessary condition alone.

Use the four B exposure levels and each one's 72 registration and 140 scored cells at their physical offsets. At each level give the test the whole observed set of 745, 1,357, 1,969 or 2,581 cells. Include the same paired, nearest, unrelated and Euler arms. Keep a five CPU-second cap per ticket and exposure. Use independently rebuilt literal supports for every nontrivial decision. Check witness edges, isolated phases, odd connected components and exact W350 matching upper bounds when the simpler checks leave a mask unresolved. Exhaust the small finite matching controls. Seal outcomes before rejoining the arm labels. Call this necessary condition separating at maximum exposure only if at least six of eight paired wires survive and at most one of eight in each control arm survives, accounting for unresolved cases. Report both distinct-shift arms at each exposure and keep the original gain decision separate. A survivor makes no claim that a common circular naming or a complete legal paired chart exists.

### Follow-up F — Ask whether a glyph predicts its phase inside a learned pair

Fixed 2026-12-05T07:19:01Z. Reuse the sealed B fits and the same three unseen panels. For each learned pair `(r,s)` estimate the two add-one separate glyph probabilities `p_r(g),p_s(g)` from the six fitting panels. At the registered starts, score a glyph in phase `r` by `log(2 p_r(g)/(p_r(g)+p_s(g)))` and use the symmetric expression at `s`. Average within each phase, then across the 34 phases so unequal exposures cannot supply an advantage. The target is phase membership conditional on the glyph. Under identical marginals, any fixed binary predictor has an expected balanced score at most zero. With correctly estimated distinct marginals the expected score is their Jensen–Shannon divergence. Natural-source conditioning can change those expectations, so use the paired and three matched control arms rather than a theoretical tail.

At the 2,369-cell fit, make an equality-screen call only when the original gain is at least .02 and the balanced phase-membership score is nonpositive. Compare the same 6/8 paired-plus-pairing and ≤1/8 control rules. Report smaller doses and true-test-start scores descriptively. Seal the opaque conditional scores before grading. Independently rebuild all predictions with phase counters and verify the sign by integer likelihood products with a common denominator for the phase counts. Test a finite symmetric tie, a genuinely predictive difference and a misleading predictor. This diagnostic reuses the established controls and does not qualify a fresh predictor.

### Follow-up G — Add an exact source-window prior to the dual-wire comparison

Fixed 2026-12-05T07:22:18Z after D. Every constructed nearest wire admitted both a 34-distinct chart and a paired rank-alphabet representation. Ask whether both interpretations survive when the source must be a contiguous normalized substring from the same pinned edition. Supply the glyph order and edition but withhold the shifts and starts. The source menu covers all 50 runos, with unknown location and no overlap restriction on hypothesized windows. Use D's paired, constrained nearest and ordinary nearest arms. Fit charts only on E's six fitting suffixes. At each panel scan for the complete 34-lag difference pattern. Its shifts cancel, so any source substring must match the pattern. Recover the phase shift vector from its first 34 retained ranks. Keep both exactly paired and completely distinct legal charts and intersect these charts across the six panels with E1 anchored at zero and the other starts 0 or 17.

On each remaining chart register from the same 24 cells on each unseen panel. Retain every corpus window and start that reproduces that prefix and passes full candidate framing and no-double checks. Seal charts, registration/window menus and every predicted 140-cell suffix fragment before comparing to the true scoring cells. Compare two exhaustive indexing routes, one using substring search on difference streams and one using a rare-symbol position index with direct per-symbol verification. Independently rotate supplied wheels, check retained windows and re-emit all matching test predictions. Use a ten CPU-second fit and registration cap per ticket and preserve caps. Require at least 10/12 tickets in each arm and edition with exactly the planted chart type as the only surviving type and a unique verified test prediction in each panel for this source-conditioned comparison. Report if any nearest wire has both types after fitting. This is a supplied-order, known-book result on D, with no Eye or recovery-gate test.

### Follow-up H — Compare absolute and relative training likelihood

Fixed 2026-12-05T07:26:19Z after B. At 2,369 fitting cells, the gain selector misregistered exactly three of six fitting panels on every paired plant. At the same dose it recovered no plant with 12 true pairs. Test whether maximizing gain favors start masks that damage the separate reference. Keep the 32-mask menu, LOPO folds, edge weights and lexicographic criteria. For each mask add the rounded separate-column training log probability, multiplied by 10⁶, to the existing sum of rounded edge gains. The sum approximates absolute pooled training log probability within nine millionths of a nat. A fixed per-mask constant can be added to all edges incident to phase zero since each matching uses exactly one of them. Use this alternative only on the already disclosed 2,369-cell cohort. Keep the 75 CPU-second cap per ticket and E's registration, holdout and width-24 call rules. Seal the alternative fit, starts and scores at the usual boundaries. Independently check all 32 baseline sums, the augmented matching bounds, and the untouched scores.

Compare numbers of true fitting masks, packets with 12 recovered pairs, calls, and all-arm qualifications. Call the pairing rescue successful only if both editions gain at least six packets with 12 recovered pairs and at least six exact fitting masks at this dose. Apply W395's original control criteria separately. Count antipodal links, whose endpoints differ by 17, in the chosen matchings. For the all-antipodal partition, pooled phase counts and exact LOPO pooled probability are invariant under independent half-turns of any panels. Verify that identity on all 32 masks using exact probability-factor counts. Its pooled score can stay fixed while start changes lower the separate reference and inflate the reported gain. Report whether the observed gain selector exhibits this failure mode, including any differing cases. This follow-up compares two objectives on the same fixtures, with no change to the primary grade.

### Follow-up I — Repeat the conditional contrast after changing the fit objective

Fixed 2026-12-05T07:33:21Z while H was running. If H meets its pairing-rescue rule, apply F's unchanged phase-membership contrast to H's sealed width-24 starts and 2,369-cell absolute-likelihood fits. The original gain threshold, sign threshold and joint paired-plus-pairing rule are fixed. Use both separate replay routes again and report all four arm counts in each edition. This tests whether the contrast in F was masked by the start and pairing errors in the gain fit. The reused heldout panels make the comparison diagnostic even if its counts meet the rule.

### Follow-up J — Return the absolute fit to the original exposure

Fixed 2026-12-05T07:37:05Z after H's alternate selections and scores were sealed. Apply H's exact absolute objective at the original 533 fitting cells with the original 64 tickets. Change only that objective. Use the same registration cells, score cells, diagnostics, 75 CPU-second cap, and paired and control criteria as the primary. Keep new choices and scores in their own seals. Rebuild the 32 separate baselines and matching certificates on each ticket again, including the exact half-turn invariance check. This tests whether the evidence for absolute likelihood depends on the supplemental fitting windows. Report both the original and high-exposure comparisons. This is a fixed reanalysis of existing fixtures, with a separate grade.

### Follow-up K — Return the conditional contrast to original exposure

Fixed 2026-12-05T07:40:23Z after I and before J's choices and scores had sealed. Apply the unchanged joint gain and conditional phase-score rule to J's 533-cell fits. Keep the 6/8 paired-plus-pairing rule and ≤1/8 control limit in each edition. Rebuild the integer signs and floating scores, seal them before arm grading, and compare the results with I at 2,369 cells. This checks whether the contrast can separate the controls at the original exposure. Neither comparison is an independent replication on fresh packets.

## What was run

Run `python3 -B scripts/work/W395/run.py` with stages `freeze generate select register score audit tiny`, as separate invocations in that order. The primary runner uses W376 E's selection, registration and scoring with only widths 0 and 24. It compiles the two unchanged W376 edge builders with Apple clang, C++17 and `-O3`. `packets395.py` produces opaque splits. `replay395.py` independently checks source draws, wire re-emissions, exact certificates, registration products and call decisions. Python was 3.9.6. [Primary freeze](../../results/work/W395/freeze.json) · [Grouping seal](../../results/work/W395/transfer_selection_seal.json) · [Registration seal](../../results/work/W395/transfer_registration_seal.json) · [Score seal](../../results/work/W395/transfer_score_seal.json)

The 16 primary quartets took 30 proposals with at most five per quartet, after replaying 39 W376 G proposals to recover 216 excluded windows. The regenerated W376 G training and holdout hashes matched its original receipt. W395 used 144 nonoverlapping primary source windows, 48 natural wires and 16 Euler twins. Primary generation, selection and independent replay took 2.28, 81.66 and 174.60 wall seconds. Selection used 70.75 aggregate CPU seconds and at most 7.22 seconds on any ticket. Registration and scoring took under one wall second each. [Generation and exclusion receipt](../../results/work/W395/generation.json) · [Primary audit](../../results/work/W395/audit.json)

The independently compiled edge builder agreed with all 64 weight digests, including 1,148,928 distinct mask-edge entries across the 32-mask menus. Verification checked 81,952 matching certificate nodes including repeated bounds from padded masks, plus literal selected-mask weights. The largest total score discrepancy was 1.14×10⁻¹³ nats. The exact registration and high-precision call checks agreed on every ticket. The small oracle exhausted 31,488 matching objectives and the anchor sampler replay checked 2,169 cyclic subsets. Each Euler twin changed 741–770 glyphs and preserved its prescribed endpoints, prefixes and directed bigrams. [Small audit](../../results/work/W395/small_audit.json)

The clean primary rebuild used the same stages with `--rebuild`. It reproduced eight artifacts byte for byte and matched three scientific receipts with their timing fields omitted. The replay refused four in-memory alterations to a registered start, score, Euler endpoint and frame glyph. A global glyph renaming that fixed 66 preserved the checked weight digest, registrations and likelihoods. [Primary reproduction](../../results/work/W395/reproduction.json)

The follow-up drivers in `scripts/work/W395/` are `wire395.py` (A), `exposure395.py` (B), `starts395.py` (C), `dual395.py` (D), `capacity395.py` (E), `contrast395.py` (F), `source395.py` (G), `absolute395.py` (H), `contrast_absolute395.py` (I), `absolute_primary395.py` (J) and `contrast_original395.py` (K). The staged drivers' command help lists their generation, selection, registration, scoring and audit stages. The artifact manifest pins their source and the compact receipts.

The 85 compact receipts total 885,381 bytes. The largest is 98,423 bytes. The primary rebuild and all large packet and certificate files are local under the ignored `generated/work_W395/` path. [Artifact manifest](../../results/work/W395/artifact_manifest.json)

## Results

### Frozen primary comparison

The gain compares pooled and separate histograms at the pooled-registered starts. The ranges and means are in nats per glyph. The pairing column measures the nominated scaffold. Only the paired arm has any true equal-shift links.

| Edition and arm | Calls at 24 cells | Gain, mean [range] | ≥12 scaffold pairs | Correct starts / 24 | Calls at width 0 | Gain with true test starts |
|---|---:|---:|---:|---:|---:|---:|
| English paired | 8/8 | +.1534 [.0491, .2317] | 4/8 | 20 | 6/8 | +.1613 |
| English nearest | 8/8 | +.1085 [.0537, .1653] | 0/8 | 13 | 8/8 | +.1206 |
| English unrelated | 8/8 | +.1064 [.0602, .1564] | 0/8 | 13 | 8/8 | +.1136 |
| English Euler | 1/8 | −.0309 [−.0717, .0236] | 0/8 | 14 | 0/8 | −.0286 |
| Finnish paired | 8/8 | +.1980 [.1146, .2558] | 6/8 | 23 | 5/8 | +.2017 |
| Finnish nearest | 8/8 | +.1225 [.0353, .1839] | 0/8 | 9 | 8/8 | +.1341 |
| Finnish unrelated | 8/8 | +.1315 [.0766, .1826] | 0/8 | 13 | 8/8 | +.1318 |
| Finnish Euler | 0/8 | −.0099 [−.0429, .0157] | 0/8 | 11 | 0/8 | −.0227 |

Both distinct-shift arms met the predictive-alias rule in both editions. Qualification failed in both editions because the distinct-shift control limits were exceeded. English also missed the pairing requirement. With both true starts and the nominated scaffold supplied, unrelated-arm mean gain was −.0743 in English and −.0609 in Finnish. The learned matching, which never reached 12 scaffold pairs in either distinct arm, found other distributions that could profitably pool. At width zero the nearest and unrelated controls still called on all 32 tickets, so the effect survives removal of registration-based selection. The sealed outputs comprise glyph scores, starts and phase partitions. There was no selected plaintext to read. [Primary audit](../../results/work/W395/audit.json)

### A — Exact wire feasibility with known starts and naming

Each entry is admitted / excluded / unresolved out of eight. English and Finnish paired wires were admitted on every mask. Every full-wire decision completed.

| Edition and control | Fit | Fit + register | Fit + register + score | Full |
|---|---:|---:|---:|---:|
| English nearest | 5 / 2 / 1 | 5 / 2 / 1 | 2 / 6 / 0 | 0 / 8 / 0 |
| English unrelated | 2 / 5 / 1 | 1 / 5 / 2 | 0 / 8 / 0 | 0 / 8 / 0 |
| English Euler | 0 / 8 / 0 | 0 / 8 / 0 | 0 / 8 / 0 | 0 / 8 / 0 |
| Finnish nearest | 1 / 6 / 1 | 0 / 7 / 1 | 0 / 8 / 0 | 0 / 8 / 0 |
| Finnish unrelated | 0 / 8 / 0 | 0 / 8 / 0 | 0 / 8 / 0 | 0 / 8 / 0 |
| Finnish Euler | 0 / 8 / 0 | 0 / 8 / 0 | 0 / 8 / 0 | 0 / 8 / 0 |

The full-wire test met its conditional rule in both editions. All 32 natural distinct-shift control calls and the single Euler call had checked full-wire rejections. Partial-mask results include seven unresolved comparisons. A completed in 58.25 wall seconds using 38.50 CPU seconds across its 512 search-route checks. The two routes agreed with the 96 exhaustive tiny cases. [A runtime and outcomes](../../results/work/W395/wire_audit.json) · [Corrected checker freeze](../../results/work/W395/wire_freeze_r2.json)

### B — More fitting exposure

All 192 additional fits completed. The separate replay checked 288 extra source windows, 864 re-emitted natural wires and all attached Euler invariants. Each table cell gives English / Finnish counts out of eight.

| Fitting cells | Paired calls | Paired calls with ≥12 exact pairs | Nearest calls | Unrelated calls | Euler calls |
|---:|---:|---:|---:|---:|---:|
| 533 | 8 / 8 | 4 / 6 | 8 / 8 | 8 / 8 | 1 / 0 |
| 1,145 | 8 / 8 | 2 / 0 | 8 / 8 | 8 / 8 | 0 / 2 |
| 1,757 | 8 / 8 | 0 / 0 | 8 / 8 | 8 / 8 | 0 / 1 |
| 2,369 | 8 / 8 | 0 / 0 | 8 / 8 | 8 / 8 | 0 / 1 |

At 2,369 cells mean paired gains were +.1700 and +.1794 nats per glyph. Nearest gains were +.1654 and +.1595, and unrelated gains were +.1646 and +.1775. Every paired fit misregistered three of its six training panels at that dose. Across the 16 paired packets, the median scaffold recovery was 0.5 pair in English and one pair in Finnish. The increased exposure preserved the predictive aliases and reduced pair recovery in this cohort. B generation took 7.00 wall seconds, the three fits took 94.71, 103.20 and 122.20, and independent source, certificate and score replay took 608.83 seconds. [Exposure audit](../../results/work/W395/exposure_audit.json) · [Largest dose](../../results/work/W395/exposure3/audit.json)

### C — Exact filter with hidden starts

Of 16,384 masks, the two unary rebuilds agreed that 16,336 had an empty rank domain. Exactly one mask per natural wire survived unary pruning. It was the true mask. The remaining paired-chart search admitted every paired survivor and rejected every natural distinct-shift survivor. The Euler controls had no unary survivor. All 16 paired wires had a unique verified start mask and the 48 controls were rejected, with no case-level caps. The 144 tiny masks agreed with direct exhaustive enumeration and were invariant under a common deck rotation. The witness replay refused one malformed key and two individual glyph alterations. C took 13.23 wall seconds and used 1.10 CPU seconds across the survivor searches. [Filter audit](../../results/work/W395/starts_audit.json) · [Opaque result seal](../../results/work/W395/starts_result_seal.json)

### D — Fresh wires with two exact physical representations

All 24 triples completed in 39 proposals and all 72 gains met the call threshold. In every constrained nearest wire, a rank increment of one at anchor-plus-one phases gave a legal paired-chart representation. The independent physical audit re-emitted both representations exactly. A median 9.29% of the ordinary joint legal starts remained in English and 10.57% in Finnish after the extra rank condition, calculated over the selected panels' proposal support.

| Edition and arm | Gain calls / 12 | Mean gain | Supplied-order filter admissions / 12 |
|---|---:|---:|---:|
| English paired | 12 | +.2134 | 12 |
| English constrained nearest | 12 | +.1179 | 12 |
| English ordinary nearest | 12 | +.1116 | 0 |
| Finnish paired | 12 | +.2358 | 12 |
| Finnish constrained nearest | 12 | +.1427 | 12 |
| Finnish ordinary nearest | 12 | +.1322 | 0 |

The construction met the transferable predictive-alias rule in both editions. The paired representation certifies rank legality, including no repeated adjacent ranks. Its natural-language status was tested separately in G. The 72 selections used 55.31 CPU seconds, and all source and matching replays took 266.40 wall seconds. [Dual-wire audit](../../results/work/W395/dual/audit.json) · [Conditional filter seal](../../results/work/W395/dual/filter_seal.json)

### E — Capacity with glyph naming hidden

All paired and nearest wires survived at every exposure except for one unresolved Finnish nearest wire at 2,581 cells. All 64 Euler ticket-by-exposure checks yielded an exclusion. The unrelated controls behaved differently by edition.

| Visible glyphs | English unrelated excluded / 8 | Finnish unrelated excluded / 8 |
|---:|---:|---:|
| 745 | 0 | 0 |
| 1,357 | 0 | 0 |
| 1,969 | 4 | 0 |
| 2,581 | 8 | 0 |

The 65,536 masks produced 36,518 overfull-phase, 17,920 odd-component and 159 matching-proof exclusions, 10,774 verified matching witnesses and 165 capped masks, all in one Finnish near ticket. The independent literal route checked 74,058 proof nodes, and the 432 tiny masks agreed with exhaustive solutions. Wider exposure supplied an exclusion without naming for the unrelated English controls. Nearest controls survived this necessary condition in both editions, so E failed separation. Solving and proof replay took 172.64 and 34.83 wall seconds. [Capacity audit](../../results/work/W395/capacity_audit.json)

### F — Phase membership conditional on glyph

At maximum fitting exposure, adding the nonpositive-contrast requirement left the paired and nearest calls at 8/8 in both editions. The unrelated calls stayed at 8/8 English and fell to 7/8 Finnish. The English paired, nearest and unrelated mean phase scores were −.0557, −.0546 and −.0491. The Finnish means were −.0535, −.0328 and −.0411. Supplying the true test starts also gave negative means in all arms. The contrast failed the frozen criterion. Exact integer-ratio signs and the separately rebuilt floating log scores agreed. The maximum absolute discrepancy at the largest dose was below 7×10⁻¹⁶ nats. [Contrast audit](../../results/work/W395/contrast_audit.json)

### G — Exact corpus-window prior

The six training suffixes found one unique planted numerical chart on each of 72 supplied-order tickets. Neither nearest arm retained a paired chart under the exact 50-runo source prior. After sealing the matching corpus windows, 201/216 unseen panels had one distinct predicted suffix equal to the true suffix. Every remaining panel retained multiple predictions. No scoring glyph was used to choose a candidate.

| Edition and arm | Unique correct chart / 12 | Unique correct suffix / 36 | Qualified tickets / 12 |
|---|---:|---:|---:|
| English paired | 12 | 34 | 10 |
| English constrained nearest | 12 | 35 | 11 |
| English ordinary nearest | 12 | 35 | 11 |
| Finnish paired | 12 | 31 | 9 |
| Finnish constrained nearest | 12 | 32 | 10 |
| Finnish ordinary nearest | 12 | 34 | 10 |

The chart-type comparison succeeded on all 72 tickets. The stricter full transfer criterion missed the Finnish paired threshold by one. The tiny control retained both chart types when both exact source windows were present. This identifies the effect of knowing the full source dictionary, with the shared glyph order supplied. [Source-transfer audit](../../results/work/W395/dual/source_audit.json) · [Sealed predictions](../../results/work/W395/dual/source_prediction_seal.json)

### H — Absolute pooled training likelihood

The absolute selector recovered all 48 natural fitting masks and all 144 natural holdout starts at the 2,369-cell dose. It got all 17 exact pairs on every paired plant. The pairing rescue met the declared rule. Finnish met the gain and control thresholds at this larger exposure and on these reused fixtures. English still exceeded both distinct-control limits.

| Edition and chart | Width-24 calls / 8 | Mean gain | Correct fitting masks / 8 |
|---|---:|---:|---:|
| English paired | 8 | +.2220 | 8 |
| English nearest | 7 | +.0550 | 8 |
| English unrelated | 4 | +.0233 | 8 |
| English Euler | 0 | −.0215 | 1 |
| Finnish paired | 8 | +.2298 | 8 |
| Finnish nearest | 0 | −.0347 | 8 |
| Finnish unrelated | 0 | −.0502 | 8 |
| Finnish Euler | 0 | −.0138 | 0 |

The original gain selector chose all 17 antipodal links in 14 of the 16 paired fits. The other two had 15 antipodal links each. All 32 natural distinct-control fits also chose the full antipodal matching. The absolute selector chose no fully antipodal partitions. The independently rebuilt all-antipodal pooled likelihood was exactly invariant across all 32 masks on all 64 tickets. On the paired fits, switching objectives increased the separate training score by an average of 1,233.92 English and 1,310.64 Finnish nats. The gain objective could reward the deterioration of its reference predictor when the pooled score stayed fixed.

All 64 selections finished in 411.36 wall seconds and 228.62 CPU seconds. The longest used 65.77 CPU seconds. Independent replay checked 322,810 certificate nodes, the 2,048 baseline sums and the exact antipodal invariances in 233.78 wall seconds. [Absolute-fit audit](../../results/work/W395/absolute/audit.json) · [Absolute-fit grouping seal](../../results/work/W395/absolute/transfer_selection_seal.json)

### I — Conditional contrast after absolute fitting

At 2,369 fitting cells the combined rule called 8/8 English paired and 7/8 Finnish paired wires, all with at least 12 correct pairs. Each of the six control strata called 0/8. Mean phase-membership scores were −.0410 and −.0324 for paired wires, +.1073 and +.2020 for nearest controls, and +.1313 and +.2121 for unrelated controls. The conjunction met the numerical rule on these reused high-exposure panels. The comparison with F shows that correctly aligned fitting panels can expose differences that the gain-selected antipodal grouping hides. [Combined high-exposure audit](../../results/work/W395/absolute/contrast_audit.json)

### J and K — Absolute fit and conditional contrast at 533 cells

The absolute fit found all 48 natural fitting masks and all 144 natural holdout starts at the original exposure. Raw gain still called on 26 of 32 distinct-shift controls. The full combined rule met the fixed paired and control criteria in both editions on the reused original cohort.

| Edition and chart | Raw gain calls / 8 | Combined calls / 8 | Combined calls with ≥12 pairs / 8 | Mean phase score |
|---|---:|---:|---:|---:|
| English paired | 8 | 8 | 7 | −.0326 |
| English nearest | 8 | 0 | 0 | +.0625 |
| English unrelated | 7 | 0 | 0 | +.0620 |
| English Euler | 0 | 0 | 0 | −.0086 |
| Finnish paired | 8 | 6 | 6 | −.0369 |
| Finnish nearest | 4 | 0 | 0 | +.0948 |
| Finnish unrelated | 7 | 0 | 0 | +.0968 |
| Finnish Euler | 0 | 0 | 0 | −.0117 |

Fit time was 577.26 wall seconds and 401.19 CPU seconds, with a maximum of 33.95 CPU seconds per arm. Replay took 191.48 wall seconds and checked 366,274 certificate nodes. The registration, scoring and exact rational sign checks all completed. At the larger exposure the paired successes were 8/8 and 7/8 with the same zero control calls. The original-size result supports a fresh synthetic test of this combined criterion. The primary result still applies to the frozen gain threshold. [Original-size absolute audit](../../results/work/W395/absolute_primary/audit.json) · [Combined original-size audit](../../results/work/W395/absolute_primary/contrast_audit.json)

## Limits

The benchmark covers a fixed 34-phase clock with two starts, shared glyph naming, the declared shift laws, legal-window conditioning and two normalized editions of one poem. The matching menu and both editions were fixed before generation. Eight quartets per edition provide direct counterexamples to specificity in this menu. Population alias rates in other books, key schedules and source laws remain unmeasured.

C supplies the full cyclic glyph order and the contiguous rank alphabet. The Eye Messages’ order and rank alphabet remain unknown. The D construction changes source eligibility on purpose and shows physical ambiguity under the rank-alphabet model. Its alternate ranks meet the alphabet and adjacency rules. G strengthens the source prior to exact windows of a known edition. Its chart and transfer results are conditional on that prior, including the multiple predictions from a 24-cell registration prefix.

Capacity survival in E is a necessary-condition result. Admissibility of a common naming, shift chart and legal source remains open for its survivors. The B exposure diagnosis uses multiple disjoint windows tied to each of six fitting starts. Its largest fits use 2,369 cells, beyond the original nine-panel exposure. The conditional score and absolute fit combined successfully on disclosed fixtures at both exposures. Performance on a fresh collection remains unknown. The capped A and E comparisons also remain UNKNOWN in their stated views. The real-Eye grouping, cyclic naming and decoder remain unresolved. No owner recovery-gate protocol was run.

## Next

- Test absolute-likelihood fitting and the fixed conditional phase score on a fresh book per edition, with six original-size fitting panels and both distinct-shift controls. About 75 minutes.
- Calibrate the exact filter with a partially supplied glyph order, keeping the constructed dual wires among the controls. About 90 minutes.

WORK_SUMMARY id=W395 verdict=TOOL readable=no gate=none eye_data=no minutes=60
