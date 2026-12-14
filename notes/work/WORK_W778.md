# W778 — Do matches come in adjacent pairs on the dealt deck? (Codex worker 1, GPT-6, 2026-12-14 21:46:10–22:36:36 UTC)

## Result
The glyphs have 67 same-clock matches and **zero adjacent pairs**. Eleven rank traces have zero or one pair each. One rotating trace has five.
Those five come from just two comparisons, repeated three times and twice. The first is already present before shuffling.
**UNCLEAR for all four histories.** The two-bit history fails the test on 12 of 13 readers separately, but the joint rule flags only 140 of 200 comparison packets, short of 160. The other histories cannot be rejected even at zero pairs.
In a separate test, the two-bit model with independent random tables fails. Total matches alone suffice for that narrower result.
The pair count does not exclude arbitrary common tables, identify the deal order or recover text.

## Test as fixed before running

Queue W778, batches 46, 47, 49. Tier 1 structural screen only. No fitted key, unknown text or gate. The supplied start is used for elapsed minutes. During interpreter discovery an unmatched shell glob left a grep without its intended file arguments. The truncated output showed public data references in data/raw. That was an accidental out-of-scope search. No private fixture or historical answer appeared. Use named paths only. The system Python lacks NumPy, so use the existing eyeloop venv.

**Exposure and overlap.** Targeted searches of notes/IDEAS.md and data/research-map.json for same-clock / adjacent coincidences, dealt deck, history and COLBEAM found earlier one-clock screens (notably COLBEAM1183-COLUMN). W765 and W769 already give the rank totals. W771 used a different, collapsed cell set. W772's posthoc.py gives 67/0 glyph matches/pairs on the same nine panels, plus random-table glyph controls for H1 and Hb3. These are exposed data, not a fresh discovery test. The new comparison is against *forced* adjacent pairs, including all rank readers, two more histories and a matched frequency null. No rank adjacency computed yet.

**Inputs.** W765/W772 in natural panel order, raw c including c0. Reconstruct data/derived/messages.json values from trigrams.csv digits. Replay W671 deck.json, identity shuffled by descending i, s ← 16807s mod 2147483647 from 234899046, nearest integer i·s/p. Verify stops 9/82/83 (last is a singleton so aliases D), dealt tail = c0, 66,5 and opening tree including the 24/20 triples. c0 external, payload resets per panel. Readers are RF (glyph at c3 onward), and on each of D9,D, stable deletion SD from c1/c3, machine M F3/F2 (c1 untouched deck / c3 with c2 swapped to top), U0/U1 (swap read slot r>0 with top, rotate tail left by 0/r, rank r−1). SD deletes B[0] initially at c1 or c2's glyph at c3, then the previous glyph. Preserve earlier fields.

**Statistic.** Freeze W765's 3,514 other (p<q,c) cells, starting at first body difference, excluding E1/W1 c25–55 and each pair of E4,W4,E5 c21–42 inclusive. Same mask everywhere. K counts equal values. R counts equal values at both c and c+1 for the *same* panels with both cells present. Overlaps count, gaps and panel boundaries never bridge. For each of H1, Hb2, Hb3, Hb4, replace the values by (current letter, history) to get forced counts F and A. H1 takes previous letter with start sentinel. Hb uses the last m bits oldest first with length marker, one iid fair bit per alphabet symbol including space shared throughout a packet. Two identical inputs to any common deterministic table at the same clock have identical ranks, so the forced masks are subsets of the output masks and A ≤ R. No independence of cells assumed.

**Simulation.** Independent labelled substreams rooted at 778. W765 whole-file Kalevala (data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt), NFC uppercase, runs outside A–Z with Finnish ÅÄÖ mapped to a single space, trim, space last. W765 plant_letters and W772 tree check including copy runs. Per history × language × start (16 bands) 10,000 fresh packets for the floor. Separately 500 fresh per band with independent uniform injections by (clock, history) into 82 ranks, additionally 83 glyphs for RF c3 (as W772, doubles allowed there). Couple identical rank laws across compatible readers, physically encode each and verify re-read and bound. Check nested loops against vector counts, input histories independently by substrings, W772 posthoc.stats, W721 readers and independent deck operations. Check full equality masks, including invariance across all U0 decks/frames on common prefixes. Run controls before target scoring.

**Decision.** For each packet and history h use max over 13 readers and both languages of (1 + number of matching-frame calibration A ≤ packet R)/(10001). Apply Holm step-down across the four maxima at .05. Count a flag when rejected, including on controls. Use the same rule on 200 fresh independent W772 N3 packets (uniform labels, opening tree, copy runs and no doubles), and on each physically encoded own-history packet, cross-reading all legal readers. Require ≥160/200 N3 flags and ≤25/500 own flags in *every* generating language/reader cell for that history. Also report reader-only diagnostics (max over languages then Holm four, evaluated on that reader's own plants and N3), without promoting them as global rejections. An undefined rank trace is unavailable, never counted as a low R. NOTHING per history only on powered rejection, otherwise UNCLEAR. Overall UNCLEAR if any remain. Failed checks/caps leave affected claims unknown.

**Other controls.** 999 W771 N1 draws (20 sweeps, β=3, valid endpoints only, original member units, fixed c0–2, full opening and window ties/inequalities, no doubles and each panel's multiset verified). Report joint K,R and inclusive tails descriptively. Also 99 W773 N3 draws (restore external c0), eight common body relabellings and eight random deck-head pairs preserving slots 74–82. Keep counts of invalid readers. Same code and flags. No new decision from these comparisons. Batch 47 X₄ per history, language and k=1..4 over 2,000 paired edits, 20 shared burn-in, k uniform different letters then 60 shared, all reader types, report median and fraction ≤4, censor beyond 40 as 41. No selection by fork results.
Frozen 2026-12-14 21:47:48 UTC before computation.

### Follow-up 1 — eliminate finite-chain uncertainty from the matched null

Before target scoring. Controls show 140/200 global detections on W772 N3 for Hb2 versus 179–190 per reader, and 565/999 global on N1. For a second implementation draw 9,999 iid uniform within-member-set permutations with W771 ties and all hard constraints. First condition each unit on its own internal edges (independent rejection), then reject entire assembled rows on cross-unit edges. Each unit's feasible permutations have equal mass, including repeated labels since their multiplicity factor is constant. Thus every joint feasible arrangement has equal probability after rejection. Verify all rows against raw multiplicities, windows and starts, and the factorization by finite enumeration on a toy. Report joint K,R and rule incidence, compare with the original 999, plus how many failures are attributable to each reader type. Descriptive only, same decision. Use 778/exact substream.
Fixed 2026-12-14 22:08:42 UTC.

### Follow-up 2 — use the joint count for Hb2

Fixed after control diagnostics, before target scoring. Only Hb2 could reject on N3. The global rule loses power when a single reader shows two accidental pairs. Does a reader with two pairs also show the many single matches predicted by Hb2? Use **one** new monotone statistic S = K + 8R, with forced score F + 8A. Eight gives a pair roughly one ordinary null standard deviation of K. No choice from multiple weights. This is a separate sensitivity test selected after the primary controls, never a change to the original decision. Keep all 13 readers and both languages, inclusive plus-one maximum, threshold .0125 (budget one of four histories). Fresh 20,000 per language and start for calibration, 500 further random-table packets per language/reader and 200 fresh W772 N3. Require ≥160/200 global flags, ≤25/500 on each own cell, repeat power comparison on the exact matched null. Also report the total-only and adjacent-only power on these same draws for ablation, no target claims from choosing among tests. For this follow-up use an independent sampler of the same W765 letter distribution, and verify counts by direct loops on a subset. Reader-internal false-flag counts are also conservative upper bounds on composite false flags. Re-read all generated physical packets. Do not select or report an inferred key.
Fixed 2026-12-14 22:10:06 UTC.

### Follow-up 3 — how much does the fair-bit assumption buy?

Before target scoring. In the primary calibration, only Hb2 can flag and its reader cutoff is R ≤ 1. On **fresh synthetic packets only** use 2,000 per language/start. For each of Hb2–4, count exactly the bit assignments forcing zero and at most one adjacent pair. Record both fair-bit mass and fraction of packets admitting any such assignment. Count unused-letter and complement multiplicities. An adjacent start with the same two current letters is forced exactly when every corresponding prior bit agrees at the first clock, since the current letter shifts into the next history identically. Thus each eligible bigram induces a conjunction of at most m equalities on letter bits. Evaluate the conjunctions in parallel over assignments or by parity branching. Compare with direct counting on tiny exhaustives and full-size fair-bit draws, replay positive witnesses by direct forced-pair counting. Report unresolved caps as UNKNOWN (per packet-history, 2^26 active assignment cap after removing free component flips). Descriptive prior sensitivity, no eye fitting or revised verdict.
Fixed 2026-12-14 22:12:02 UTC.

### Follow-up 4 — are five U1 pairs five independent events?

Selected after seeing the primary counts. Investigate the sole Hb2 reader failure, D9 F2U1. For each U1 trace let a[c] be the unrotated tail slot (mod 82). After the first payload clock U1's read slot is a[c]−a[c−1] mod 82, with zero denoting slot 82. Therefore two consecutive U1 hits are a constant translation across the three corresponding U0 slots. Rebuild all four traces using this identity and group starts at the same clock by the unordered pair of U0 triples. Verify which agreements are structural aliases under every deck by explicit tail relabellings. Use a second control conditional on the actual glyphs. Randomize two independent deck heads fixing only the deal (condition B[0] ≠ 66 for c1 legality). Run 99,999 menu draws, both frames on both heads. Compare the maximum R and maximum distinct triple-pair count across the four U1 readers by inclusive plus-one upper tails. Independently check the first 32 pairs of decks by physical replay. Also report raw R maximum over all 13 in the exact matched-frequency null. These are exploratory checks for a surplus, with two U1 endpoints and one matched omnibus count, Bonferroni three for context. No promotion or regrading. No deduplication of the primary test.
Fixed 2026-12-14 22:14:08 UTC.

### Follow-up 5 — what can any monotone count test detect?

Exploratory, after primary results. W772's RF lead was about **random tables**. Separate it from the table-independent floor. Compare both laws with one preregistered bivariate rule and a limit on all monotone rules. Keep exactly K,R on these cells and the 13 readers. Independent uniform table entries subject to injection within each clock and history for the random law. For the floor, prove sharpness by assigning distinct ranks to all distinct visited inputs at each clock (≤9), then extending each row injectively. Verify on fresh plants by physical readback. For each law, history, language and frame (separate RF c3 in the random law), use 10,000 fresh draws to define score D(k,r) = number of training packets having both counts ≤ (k,r), then 20,000 **disjoint** draws to calibrate the inclusive plus-one tail of D. The calibration is essential since D itself is not a p-value. Pair letters across histories and rank alphabets, with shared fair bits for Hb. Max over languages/readers, Holm eight across four histories × two laws. Require ≥80% flags on 500 new W772 N3, ≤5% in each corresponding primary own-plant stratum. Also give exact matched-null sensitivity and local RF p. For the floor, D is nondecreasing, so the control remains conservative even for deliberately chosen tables.

At any observed (k,r), every nondecreasing score including weighted sums must count at least the lower-left rectangle in its inclusive tail. Compute that empirical **bound**, and how often even this optimistic pointwise bound misses .0125 on the exact matched null. It gives a ceiling for power on these draws, never a new valid rejection test. Check a random subset by direct inequalities, separate scoring replay, and physical table controls. This comparison can constrain the independent-table prior only if qualified. It cannot change the primary W778 verdict or supply independent evidence of a cipher.
Fixed 2026-12-14 22:16:15 UTC.

### Follow-up 6 — test the near-identity explanation

After Follow-up 4, both translations use U0 rank 65. A uniformly permuted head is much less ordered than D9. Compare the observed maximum with 99,999 independent start states uniform in 1..p−1, rebuilding the **matched pair** of D9 and D by rounded Park–Miller draws. Use the same legal c1 condition, joint maximum and two endpoints as Follow-up 4. This tests shuffle shape, unconditioned on c0, so is a counterfactual diagnostic. Keep the nine external c0 fields unchanged. Check the first 32 pairs by explicit W721 operations. Identify which physical tail cards give the two translations and replay these starts on identity and each actual shuffle prefix, 0 to 82 draws, retaining both frames separately. Independently compute the translation test using an inverse layout applied directly to the body traces. Post hoc, inclusive plus-one tails, Bonferroni two for this comparison only. No selection of a stopping point and no decision change.
Fixed 2026-12-14 22:17:45 UTC.

### Follow-up 7 — independent check of the random-table finding

Only the Hb2 random-table arm cleared Follow-up 5. Verify the eight-test arithmetic on all original draws via a separate implementation (inclusive order statistics and step-down). Then reproduce the narrower finding on new W765/W772 packets using the original text/history functions and a scalar table sampler independent of Follow-up 5. Same 10,000 training and 20,000 calibration packets per language/start, additionally 500 new own packets each, 82 and RF 83 at c3. Independent 500 W772 N3. Reuse the physical encoding and check every generated reader, compare direct counts on a subset. For this one replay use the conservative first Holm threshold .05/8 for the random Hb2 arm. Reproduction requires global eye p ≤ .00625, ≥400/500 N3 flags and ≤25/500 false flags per own stratum. Also show K-only and R-only sensitivities and tails at the same threshold solely to identify the contribution of the adjacent pairs. No change to W778. To preserve write-up time, if this additional reproduction has not completed after 35 minutes of elapsed compute, keep completed bands and mark the reproduction UNKNOWN.
Fixed 2026-12-14 22:19:14 UTC.

### Follow-up 8 — can an input-independent table avoid the random-row effect?

The sharp floor construction can depend on the plaintext. Test a single legal Hb2 construction determined before drawing a packet. In each W765 book order letters by decreasing whole-book frequency (alphabet index for ties). Give the most frequent floor((82−A)/3) letters four disjoint ranks each, one per history, and every remaining letter one rank independent of history. Use the same allocation on RF, leaving spares. A common per-clock permutation may scramble those ranks without affecting either statistic. Contrast with the same allocation after uniform random choice of four-rank letters per packet. Both constructions are injective in each history. Histories reset and bits are fair as before. No packet-dependent optimization and no fit to the eyes.

Use 10,000 training, 20,000 calibration, 500 own per language/start for both constructions paired with the floor on identical fresh letters. Evaluate the bivariate rule of Follow-up 5 separately, threshold .05/8 for each as in Follow-up 7, on the same Follow-up 7 control packets for power, with the same 80%/5% checks. Replay the own ranks through each reader. Also ask how often the *independent-row* rule from Follow-up 7 would reject these legal alternatives, and report differences from the forced masks. The point is to assess the scope of the random-row result, never to declare a compatible table a solution.
Fixed 2026-12-14 22:21:52 UTC.

### Follow-up 9 — condition on the exact nine dealt labels

The near-identity replay names the actual source tags. To isolate dependence on deal **order**, enumerate all 9! permutations of the nine c0 labels as the tail. For each, construct the unique nine descending swaps on identity placing that tail. Hold the printed messages fixed and score D9 F2U1 and F3U1 for raw and distinct starts only. This is a finite sensitivity analysis, with c0 external. It makes no claim that counterfactual orders are reachable by the given PM state, or equally likely under a PM prior. Check the actual order and verify each distinct realized layout by explicit physical trace or, if there are many, check each distinct head mapping for the two named triples and 100 complete physical layouts. Before enumeration, predict c13 survives every ordering because its six source tags are untouched. For c40 only tag 81 can move among the six slots vacated by the dealt head labels. Predict 81 must occupy slot 36, hence survival on exactly 1/6 by symmetry. Verify the argument independently. Report the full joint multiplicity distribution, including any binding of other starts to these tags. No change to the original rule.
Fixed 2026-12-14 22:24:09 UTC.

### Follow-up 10 — a ceiling on retuning the pair statistic

Final diagnostic, after all preceding results. The pointwise ceiling in Follow-up 5 implicitly allows a different rejection region on each null. Bound how many packets a **single fixed** monotone count rule could flag if it also flags the eyes. No new test on the eyes. Restrict to Hb2, the only primary arm with any power. Use the existing Follow-up 5 floor calibration (20,000 each), nominal first-step .0125, both languages, one arbitrary downward-closed set in (K,R) per start c1/c3, shared across readers of that start including RF at c3. An inclusive plus-one test spends at most 249 calibration points per language/start. All eye points must belong to their corresponding sets. Remove any control that individually cannot join those points within budget, then upper-bound simultaneous flags on Follow-up 5's 500 N3 and 9,999 exact N1 by relaxing all set-membership and packet-flag variables to [0,1]. Check the upper bound by an integer-scaled dual certificate, including a penalty for any residual. Require agreement with enumeration as an upper bound on tiny cases. Allow 300 s per LP. Only a certified ceiling below 80% establishes a bottleneck on that finite comparison. A higher bound is inconclusive. No rejection set, fitted key or revised eye decision is selected.
Fixed 2026-12-14 22:27:54 UTC.

**Follow-up 10, integer check.** The LP ceilings (422/500 W772 N3 and 8,123/9,999 exact N1) narrowly miss a decisive bound. Tighten this same diagnostic by splitting fractional membership variables into 0 and 1, rechecking each child by the same integer dual calculation. Keep both branches. An unresolved node retains its parent's bound. Stop each comparison once all ceilings are below 80%, the largest bound reaches a verified integral relaxation optimum, 256 splits, or 300 additional seconds. No distributional exclusion or new decision even on a tight bound. Save certificates for replay, without selecting a test.
Fixed 2026-12-14 22:28:58 UTC.

## What was run

From the repository root, `sh scripts/work/W778/recreate.sh` gives the sequential regeneration order. I ran the components in that script with up to two concurrent processes, limiting numerical libraries to one thread. Python 3.12.15 in `~/eyeloop/venv`, NumPy 2.5.4 and SciPy 1.18.1. The packet streams use slash-separated labels beginning with 778, passed to Python Random, with 128 bits from that stream for NumPy where used. The small LP check uses NumPy seed 778 directly. No new downloads. [Scripts](../../scripts/work/W778/) and [receipts](../../results/work/W778/) include [input and bulk hashes](../../results/work/W778/manifest.json). Bulk arrays live in generated/work_W778. For a fast check without the generated arrays, run `~/eyeloop/venv/bin/python -B scripts/work/W778/check.py --compact` from the repository root. This verifies the actual counts, tails, reader aliases, local false flags and null decisions. Full cross-reader own controls and assignment certificates require regeneration. Durations below are elapsed seconds per component, which overlap.

| Stage | Programs in scripts/work/W778 | Scale | Seconds |
|---|---|---|---:|
| Floor | common.py, calibrate.py | 4 × 2 × 2 × 10,000 | 128.75 |
| Own tables | own_plants.py | 8,000 new plaintext packets, 48,000 physical encodings plus 4,000 RF | 104.23 |
| Nulls and decision | nulls.py, decision.py controls / target, replay.py | 999 + 200 + 99 + 16 controls, 13 target traces | 12.05 + 0.37 + 0.85 + 0.22 |
| Forks | forks.py | 64,000 edit trials, each on 13 readers | 276.00 |
| Follow-ups 1–3 | exact_null.py, joint.py, bitspace.py, verify_bits.py | 9,999 exact draws, 80,000 score draws, 24,000 packet-history counts | 89.87 + 26.44 + 266.68 + 5.80 |
| Follow-ups 4, 6, 9 | geometry.py, ordered_deal.py, orders.py | 99,999 head pairs, 99,999 state pairs, 362,880 orders | 7.48 + 10.72 + 2.58 |
| Follow-ups 5, 7, 8 | envelope.py, verify_envelope.py, reproduce.py, allocation.py, audit.py | 120,000 paired source draws, 122,000 independent replay draws, 122,000 allocation draws | 48.94 + 4.22 + 210.06 + 31.98 + 11.56 |
| Follow-up 10 | ceiling.py, branch.py, verify_ceiling.py | 24 exhaustive toys, two packet sets, ten proof nodes | 0.91 + 1.02 + 0.56 |

**Run history.** A module-name collision imported W771's plants module and stopped the first decision invocation before scoring. The local program became own_plants.py. A session interruption between 21:51:55 and 22:07:08 UTC left the source arrays and base nulls intact. I restarted the unfinished fork component with the same seeds and used the saved inputs for the controls. The elapsed minutes include this gap. All primary controls finished before target scoring. A secondary eight-test verifier initially removed tied minima together but reduced its remaining-test count by only one. The verifier now counts all remaining hypotheses, agrees with the original sort-based calculation on all 62,499 packets and checks the target via all 255 nonempty subsets. No primary or secondary threshold changed.

**Replay.** W765/W771 loaders and W721 CSV agree on the nine panels. The c0 cards in order are 50,80,36,76,63,34,27,77,33. All 82 archived generator draws and stops 1465118639, 278659395 and 1914101305 agree. Common prefixes rederived from the messages agree with every plant (zero tree redraws by W772). The 3,514 cells yield **3,478 adjacent starts**. I used the exact function bodies of W772 posthoc.stats and W773 n3_packet without invoking their earlier analyses. Nested loops on ordered substrings agree with vector masks on every primary calibration and own source. Every physical encoding passed the inverse-position reader, with 960 further W721 re-reads. All 13 actual streams matched the original readers, nested loops, W772 counts and full forward reconstruction including frames. replay.py separately rebuilt the CSV, swaps, all target counts, and the decisions on 52,000 own encodings plus 1,298 N1/N3 packets by reducing to the largest R at each start.

## Results

### Fixed decision

The menu has 13 traces × 2 languages × 4 histories. Take maxima over the first two dimensions, then Holm four. The largest lower tail for every history came from FI30, c3 on D9 F2U1. Both p columns show exact numerators over 10,001.

| History | Maximum p numerator | Holm numerator | N3 flags /200 | Worst own flags /500, EN / FI | Verdict |
|---|---:|---:|---:|---:|---|
| H1 | 5,885 | 10,001 | 0 | 0 / 0 | UNCLEAR |
| Hb2 | 1,581 | 6,324 | 140 | 2 / 4 | UNCLEAR |
| Hb3 | 5,377 | 10,001 | 0 | 0 / 0 | UNCLEAR |
| Hb4 | 8,138 | 10,001 | 0 | 0 / 0 | UNCLEAR |

**Why the test loses power.** If every trace had R=0, maximum numerators in H1/Hb2/Hb3/Hb4 order would be 296, 15, 215 and 1,186. The second smallest exceeds 10,001 × .05/3. By monotonicity no higher counts can rescue the other three tests. Hb2 passes the first cutoff only at R ≤ 1 on **every** legal trace. Its worst-language numerators for c1 and c3 at R=1 are 64 and 74, rising to 220 and 223 at R=2. Of 200 N3 packets, 32 had maximum zero and 108 maximum one. Of the 60 misses, 21 missed on U1 alone. There is no independent-reader assumption.

### The reader exception and the matched null

All 13 rows are shown. K and R are the actual total and adjacent counts. The Hb2 column is the **reader-only** Holm-four numerator over 10,001. These are diagnostics, with no simultaneous claim from choosing among 13 readers. N3 is the reader's Hb2 flag count of 200. The last three columns count the 999 W771 draws with at least the observed K, at most the observed R, and both. The intersection is a descriptive frequency, not a calibrated two-statistic p-value. [All paired draws](../../results/work/W778/joint_N1.json) and [full per-language tails](../../results/work/W778/target.json) are retained.

| Reader | K | R | Hb2 | N3 | K ≥ | R ≤ | Both |
|---|---:|---:|---:|---:|---:|---:|---:|
| RF | 67 | 0 | 60 | 179 | 30 | 603 | 11 |
| D9 SD c1 | 51 | 0 | 40 | 185 | 233 | 620 | 124 |
| D9 SD c3 | 51 | 0 | 60 | 185 | 233 | 620 | 124 |
| D9 F2U0 | 69 | 1 | 296 | 179 | 24 | 884 | 19 |
| D9 F2U1 | 38 | 5 | 6,324 | 187 | 695 | 995 | 691 |
| D9 F3U0 | 69 | 1 | 256 | 179 | 24 | 884 | 19 |
| D9 F3U1 | 40 | 0 | 40 | 190 | 593 | 611 | 319 |
| D SD c1 | 56 | 1 | 256 | 181 | 119 | 890 | 93 |
| D SD c3 | 56 | 1 | 296 | 181 | 119 | 890 | 93 |
| D F2U0 | 69 | 1 | 296 | 179 | 24 | 884 | 19 |
| D F2U1 | 44 | 0 | 60 | 186 | 395 | 654 | 224 |
| D F3U0 | 69 | 1 | 256 | 179 | 24 | 884 | 19 |
| D F3U1 | 46 | 0 | 40 | 187 | 318 | 651 | 181 |

SD gives identical masks at both starts because all comparisons use raw c ≥ 3. The only SD pair is D, W2/W3 at c12–13. **U0 is invariant** because at c3 the common prefix has put the same card on top for every panel. The remaining tails differ between deck/frame choices by a single permutation of slot names. A swap with the top commutes with renaming the tail slots, so equality of slot names across panels is unchanged at every later clock. This also applies after a common glyph relabelling. The four U0 masks coincide pointwise, with one pair E4/W4 at c65–66. These aliases leave eight distinct reader masks including RF. The two starts still have separate calibrations. All 13 reader-specific Hb2 power checks pass (at most 4/500 own flags in any cell). Only D9 F2U1 escapes that reader-specific rejection.

W771’s 896 slots (883 permutable) and 955 must-differ edges gave 58.65% valid chain endpoints and 97.14% changed permutable slots among retained endpoints. Each draw preserves all panel multisets, each panel’s fixed c0–2 fields, the first differences, no doubles and both equalities and inequalities inside the windows. The unit constraints are stronger than preserving frequencies alone.

The global Hb2 rule flagged 565/999 N1, 62/99 supplemental W773 N3, 6/8 common relabellings and 5/8 head shuffles. No other history flagged. W773 resamples c1–2 jointly across panels. Two of its packets had a c1 top-card conflict, one on each deck, so each c1 reader had 98 valid trials. RF and U0 invariance held on all 16 header controls. Maximum R on these relabellings was 3,1,2,1,1,1,1,1 and on deck controls 1,4,1,1,1,2,1,2.

### Forced pairs versus physical random tables

Each forced column uses 10,000 packets **per start**. Values separated by a slash are c1 / c3. F and A are medians, zero is the count with A=0. The last three columns are median K,R on 500 additional packets per cell. All six physical readers of a given start see the same planted ranks by design. RF separately samples 83 outputs. See [floor histograms](../../results/work/W778/calibration.json) and [joint plant counts](../../results/work/W778/own.json).

| History / language | F | A | Zero | 82 c1 | 82 c3 | RF |
|---|---:|---:|---:|---:|---:|---:|
| H1 EN | 36 / 36 | 9 / 9 | 51 / 44 | 76,10 | 75,10 | 76,10 |
| H1 FI | 30 / 30 | 5 / 5 | 279 / 295 | 69,5 | 71,6 | 71,6 |
| Hb2 EN | 85 / 85 | 13 / 14 | 1 / 4 | 114,15 | 116,14 | 114,14 |
| Hb2 FI | 75 / 75 | 10 / 10 | 9 / 14 | 108,11 | 105,10 | 105,10 |
| Hb3 EN | 47 / 47 | 8 / 8 | 80 / 89 | 81.5,8 | 83,8 | 82,8 |
| Hb3 FI | 41 / 41 | 5 / 5 | 207 / 214 | 79,6 | 78,6 | 77,6 |
| Hb4 EN | 26 / 26 | 4 / 4 | 656 / 677 | 66,5 | 66,5 | 66,5 |
| Hb4 FI | 22 / 22 | 3 / 3 | 1,185 / 1,168 | 62,3 | 62,3 | 61,3 |

The random tables added only 0.476–0.784 adjacent pairs on average across the 24 bands. The gap in total counts is much larger. At any clock there are at most nine distinct visited inputs. Give them different ranks and extend each history row to an injection using the remaining ranks. This simultaneously realizes F and A on that source packet. Physical controls in Follow-up 5 checked the construction. This is a sharp pointwise lower bound, with no claim that a single preselected table realizes it for all texts.

### Follow-up results

**1. Exact frequency control.** The 15 units have 112 edges between units or to fixed slots. The toy has 12 feasible assignments, each with 8 index permutations out of 3,456. On the full data, 10,098/38,400 assembled draws passed. The first 9,999 gave 5,742 Hb2 flags (57.43%, compared with 56.56% by the chain). RF had 310 draws with K ≥ 67, 6,233 with R=0 and 130 with both. This agrees with the chain at the resolution needed here. U1 alone accounted for 1,606 misses. See [exact joint histograms and reader breakdown](../../results/work/W778/exact.json).

**2. Joint score.** On the same fresh 200 N3 controls, K alone flagged 28, R alone 114 and K+8R flagged 165. The respective counts on the exact matched control were 1,136, 5,742 and 7,212 of 9,999. The joint rule met the specified N3 target with zero false flags per own stratum, but its eye maximum was 530/20,001, above .0125. The c1/c3 rejection cutoffs were 68/69. U0 scored 77 and D9 F2U1 scored 78. The joint rule gains sensitivity without settling Hb2.

**3. Bit prior.** Exact counts on 2,000 new packets per language/start. Each entry gives the share of packets for which *some* bit assignment forces at most one pair, then the mean probability that a *fair* assignment does. Probabilities integrate over all alphabet bits, including unused ones. These refer only to A ≤ 1 and do not require the outputs to realize individual observed matches.

| History | EN c1 | EN c3 | FI c1 | FI c3 |
|---|---:|---:|---:|---:|
| Hb2 | 21.20% / 0.164% | 21.70% / 0.179% | 59.75% / 0.652% | 63.30% / 0.656% |
| Hb3 | 57.95% / 3.199% | 57.00% / 3.168% | 90.25% / 8.048% | 91.80% / 8.220% |
| Hb4 | 88.80% / 17.813% | 89.65% / 17.400% | 96.50% / 29.258% | 96.75% / 29.683% |

Each connected component of the letter comparisons can flip all its bits independently. Fixing one bit per component left at most 25 active variables. No cap. Bit-parallel enumeration tracked assignments with zero or one satisfied conjunction. All positive witnesses replayed. Checks cover 900 tiny exhaustive instances, five large star graphs including duplicated clauses and a separate parity meet-in-the-middle count on 269 full cases. See [counts including A=0 and sampling errors](../../results/work/W778/bitspace.json).

**4, 6 and 9. Why one rotating reader gives five.** A U1 rotation leaves the physical swap locations unchanged in the original slot coordinates. The tail origin after a read is the slot just read modulo 82, accounting for the difference formula. c3 itself cannot match on eligible pairs, since it is then the first difference from identical reader states. Grouping by raw clock and the unordered pair of U0 triples leaves 2,997 comparisons from c4 onward. The two distinct matches on D9 F2U1 are below. The triples form an unordered pair. Ranks here use the zero-based U0 convention. The offsets are first triple minus second modulo 82.

| Start | Panel pairs | First triple | Second triple | Offset |
|---:|---|---|---|---:|
| 13 | E1, W1, E2 each with W3 | 18,47,66 | 65,12,31 | 35 |
| 40 | E1, W1 each with W4 | 35,16,13 | 65,46,43 | 52 |

These multiplicities are exact aliases under every tail relabelling. They need no claim of independence between the two remaining events.

| Control and menu | Max raw ≥5 | Max distinct ≥2 | Upper tails, inclusive plus one |
|---|---:|---:|---|
| Two random heads, four U1 traces, 99,999 | 1,064 | 16,575 | .01065 / .16576 |
| Random start, matched D9 and D, four U1 traces, 99,999 | 3,519 | 22,724 | .03520 / .22725 |
| Exact N1, max across all 13, 9,999 | 264 | — | .02650 / — |

Random heads rejected 2,691 invalid individual heads and matched starts rejected 1,237 invalid pairs before scoring. The random-head raw tail survives its local three-comparison correction (.03195), the distinct tail does not (.49728), nor does matched N1 (.07950). Matched generator starts give .07040 / .45450 after the two comparisons. This was an exploratory upper tail chosen after the exception. It is sensitive to the artificial fully randomized head and the repeated paths.

There is a direct explanation. Label a tail position by the card there immediately after the common header and track the position through swaps. At c13 the tags are (19,48,67) and (66,13,32). At c40 they are (66,47,44) and (81,17,14). The first translation already holds on the identity deck and survives draws 0–15. The second holds after draws 7–16. Both hold together after draws 7–15, never on the c1 frame in this prefix sweep. F3 moves tag 66 when processing the extra two glyphs.

Across **all 362,880 orders of the same deal**, the non-tail slots vacated are 27,33,34,36,50,63. None of the c13 tags is touched. Of the c40 tags only 81 moves. It must move to slot 36 for a translation. Relabelling the six vacated positions bijects orders placing 81 in any one of them with orders placing it in another. Exactly 60,480 orders do so. The 720 head layouts occur 504 times each. The actual F2/F3 count pattern (5 raw, 2 distinct / 0, 0) appears in 60,102 orders. Allowing extra starts, 61,674 orders (17.00%) reach five raw and 130,788 reach two distinct. A second exhaustive implementation using unfiltered slot differences matched the [entire joint distribution](../../results/work/W778/orders.json). No deal-order claim follows.

**5 and 7. Random tables versus every table.** The calibrated bivariate comparison below gives maximum p and Holm-eight numerators over 20,001. N3 uses 500 independent packets. Only the random-table Hb2 row passes both sensitivity checks. The extra columns of [envelope.json](../../results/work/W778/envelope.json) give all reader tails and bounds. On RF specifically the four random-table numerators are 651, 8, 373, 2,606.

| Table law | History | Max | Holm | N3 flags | Exact N1 flags /9,999 | Worst own /500 |
|---|---|---:|---:|---:|---:|---:|
| Forced | H1 | 13,580 | 20,001 | 0 | 0 | 0 |
| Forced | Hb2 | 258 | 1,806 | 341 | 5,969 | 0 |
| Forced | Hb3 | 9,880 | 20,001 | 0 | 0 | 0 |
| Forced | Hb4 | 17,468 | 20,001 | 0 | 0 | 0 |
| Random | H1 | 2,222 | 11,110 | 166 | 2,184 | 4 |
| Random | Hb2 | 19 | 152 | 494 | 9,823 | 4 |
| Random | Hb3 | 1,517 | 9,102 | 271 | 4,073 | 3 |
| Random | Hb4 | 6,815 | 20,001 | 19 | 123 | 3 |

On fresh independent scalar draws the **random Hb2** maximum was 24/20,001, with 496/500 N3 flags, 9,823/9,999 matched flags and ≤3/500 false flags per own stratum. K alone gave 77/20,001 and 490/500 N3. R alone gave 2,502/20,001 and 278/500 N3. The narrower negative reproduces even without the pair statistic. This addresses W772's concern about chance coincidences without turning its post-hoc observation into independent evidence.

**8. An explicit counterexample to generalizing the random-row test.** The 18 English and 17 Finnish letters with separate ranks per history cover 94.49% and 97.06% of the respective books. The other letters have one dedicated rank each. Only same-letter, different-history matches among these rarer letters can add to the floor. Extra pairs averaged 0.157–0.158 EN and 0.039–0.040 FI. The frequency-based law gave 290/20,001 on the eyes and only 293/500 N3 flags. Selecting the privileged letters uniformly instead gave 11/20,001 and 497/500. Own false flags were ≤5 and ≤6 of 500, respectively. Crucially, applying the independent-row test to the **frequency-based** legal plants rejected 31–52/500 EN and 124–139/500 FI per reader. Its specificity does not transfer. The floor is close to attainable without knowing a packet.

**10. Limit on joint-count tests.** At nominal .0125 the pointwise rectangle bound permits at most 0, 8,794, 0, 0 flags of 9,999 matched controls for the four forced histories. For Hb2, requiring one set per start that also covers the eye counts costs at least 25 EN and 105 FI calibration points at c1 and 23 EN and 114 FI at c3. After ruling out individually impossible flags, the shared-set ceiling tightened as follows.

| Packet set | Individually possible | Continuous relaxation | Certified integer ceiling |
|---|---:|---:|---:|
| W772 N3, 500 | 435 | 422 | 421 (84.2%) |
| Exact N1, 9,999 | 8,522 | 8,123 | 8,116 (81.17%) |

For constraints Mx ≤ b and objective c·x, a nonnegative vector u gives the upper bound u·b + sum of positive components of c−Mᵀu, since 0 ≤ x ≤ 1. Integer arithmetic after scaling by ten million certifies every bound, including residuals. The replay rebuilt calibration costs using bit sets and checked both branches at each split. See [N3](../../results/work/W778/dual_N3.json) and [N1](../../results/work/W778/dual_N1.json) certificates. Both ceilings exceed 80%, so this diagnostic **cannot prove impossibility**. These are sample bounds at a fixed cutoff. They neither validate a new statistic nor transfer to location-sensitive tests.

### Fork control (descriptive)

Each entry gives the range of cell medians for X₄ and the equally weighted share with X₄ ≤ 4 over languages and applicable decks/frames. A median of 41 denotes censoring beyond 40. [Per-cell results](../../results/work/W778/forks.json) retain each count out of 2,000. The edit trials share random ranks across physical readers. At a shared clock, use the same rank for identical inputs, two distinct uniform ranks for unequal letters with identical history, and independent ranks for different histories. This is the two-panel marginal of the stated injections. The first ten trials of each cell also passed independent first-run and physical rank checks.

| History | Reader | k=1 | k=2 | k=3 | k=4 |
|---|---|---|---|---|---|
| H1 | RF | 2, 100.00% | 3, 100.00% | 4, 100.00% | 5, 1.20% |
| H1 | SD | 2, 99.95% | 3, 99.67% | 4, 65.22% | 5, 1.20% |
| H1 | U0 | 2, 87.92% | 3, 77.95% | 4, 64.28% | 5, 0.95% |
| H1 | U1 | 41, 1.15% | 41, 1.12% | 41, 0.80% | 41, 0.72% |
| Hb2 | RF | 1–2, 100.00% | 3–4, 100.00% | 4–5, 49.60% | 5, 26.95% |
| Hb2 | SD | 2, 99.80% | 4, 82.12% | 5, 41.67% | 6, 18.20% |
| Hb2 | U0 | 3, 87.05% | 4, 72.38% | 5, 36.45% | 6, 17.43% |
| Hb2 | U1 | 41, 0.55% | 41, 0.88% | 41, 1.00% | 41, 0.42% |
| Hb3 | RF | 1–4, 100.00% | 4–5, 51.20% | 6, 24.93% | 6, 12.40% |
| Hb3 | SD | 3–4, 82.67% | 5, 42.12% | 6, 20.77% | 7, 8.60% |
| Hb3 | U0 | 4, 80.70% | 5, 38.92% | 6, 18.12% | 7, 8.28% |
| Hb3 | U1 | 41, 0.53% | 41, 0.82% | 41, 0.38% | 41, 0.28% |
| Hb4 | RF | 1–5, 50.52% | 5, 26.65% | 6, 12.78% | 7, 7.05% |
| Hb4 | SD | 2–5, 50.52% | 6, 26.60% | 7, 12.82% | 8, 4.60% |
| Hb4 | U0 | 5, 48.27% | 6, 23.10% | 7, 10.20% | 8, 4.62% |
| Hb4 | U1 | 41, 0.65% | 41, 0.40% | 41, 0.20% | 41, 0.12% |

The rank inputs agree again once all edited letters have left history. RF then agrees immediately. SD may need further clocks to lose the unequal predecessors. A moving deck can keep different slot arrangements long after rank agreement. Every U1 cell censored at least 1,968/2,000 trials. This is tension with short returns under this edit and table law, outside the decision.

## Limits

- This is a new statistic on previously exposed messages. The predeclared lower-tail decision is the only verdict. Follow-up comparisons were fixed in stages, with no global correction across the exploratory questions. Resampling does not supply new eye data.
- The floor inequality assumes a common deterministic rank table, synchronized starts, the correct reader and equal histories. Its distribution assumes the W765 Kalevala sources with their particular openings and copy runs, plus fair letter bits for Hb. W765 copies text into its declared runs, not necessarily every observed window glyph. The frequency null preserves the observed glyph ties instead. No inference to arbitrary language, to all bit assignments or to other readers is justified.
- No inferred plaintext, selected decryption, fitted eye key or recovery-gate credit. The only observed sequences replayed were glyphs and their known-reader ranks. The exact assignment counts concern synthetic texts. No further scan of these same two counts is justified here. The original decision is limited by the maximum over readers and the discrete floor, the exception has an exact order-sensitivity analysis, and independent tables and explicit shared-rank alternatives have been checked. Further tuning on these packets would reuse the same exceptions.

## Next

One possible separate task (about 45 minutes) is to test transfer to a preregistered non-verse English/Finnish source pair with the W765 ties held fixed. Measure whether the independent-row Hb2 negative and the failure to generalize to frequency-based tables persist. This would test the source assumption, without fitting the eyes.

WORK_SUMMARY id=W778 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=50
