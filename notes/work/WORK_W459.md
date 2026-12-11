# W459 — Test whether a rare geminate class predicts glyph neighborhoods (Codex worker, GPT-6, 2026-12-11 21:43:48–2026-12-11 21:59:29 UTC)

## Result
The rare-label rule flagged 5/24 English and 1/24 Finnish dedicated-sign packets. None of those six calls selected even one dedicated sign.
After masking, only 0/24 English and 2/24 Finnish packets could expose training-qualified signs in two held panels, even with their identities supplied.
A real source preference for vowel neighbors survives in pooled controls, but the individual-packet test misses it.
The 18/24 requirement failed in both languages. I used Eye geometry only and drew no conclusion about which doubling rule the Eyes use.

## Test as fixed before running

I2247-8 concerns the double budget. I2295-3 and I2335-1/F2335-6 suggest a class of signs for doubled consonants. The October 6 research-map cyclic bound and notes/IDEAS.md post44 discussion of cyclic-pools-at-most77 already rule out these small fixed cyclic inventories as literal Eye encoders. I found no matching masked transfer screen. Here the carriers are controlled examples for the proposed local signature only.

Use the checked-in pg5186 and pg7000 verse (omit headings), lowercase alphabetic words, retain ä/ö in FI, fold accents otherwise, remove boundaries after marking nonoverlapping same consonant pairs with a letter on each side inside the word (aeiou plus FI yäö are vowels). Rank by counts in I–XVI, alphabetic ties. Seed 459, draw nine independent uniform word starts in XVII–L with room, same starts for all arms, truncate after coding to 98/102/117/101/136/123/118/119/113 body cells. Add separate leading 66. D compresses each of the top four pairs to its own rank, retaining other pairs as letters. O drops second of all internal consonant pairs. A keeps letters. For 24 paired packets per edition, try up to 128 joint draws each. Permute 83 ranks, reserve first four for D. Give every represented ordinary letter one common rank, then round robin alphabetically skipping exhausted letters (minimum count across arms). Cycle continuously through the nine bodies. In O/A add each reserved rank to a different ordinary pool at a phase giving exactly its D count, searching feasible distinct hosts by backtracking. Reject missing symbols, incomplete 83 coverage in bodies or any within-message adjacent repeat including lead. Caps are unknown, no substitutions.

Use W162's zero-based body half-open atlas endpoint convention. Delete union of all 18 endpoint pairs and first 24 body cells per panel. Native starts are raw indices 26,52,... (first cell per new row pair), minus one for lead. Audit against both derived files using geometry only. Use only intact neighboring triples for flanks. Compare whole-body counts to pooled min/max of accepted D reserved counts across both languages, with low counts capped at floor(1027/83)=12. This eligibility is invariant to shuffling. Require four intact centers in training panels 1–6. On each side select two most frequent neighboring labels (numeric ties, no zero padding). Rank by sum of both observed proportions minus corresponding pooled training side frequencies, numeric center tie, take up to five. In panels 7–9 count hits of these same side-specific labels minus expected hits at held pooled flank frequencies, summed across intact selected centers. Require positive excess, selected intact centers in at least two panels and no selected unmasked native starts (even without intact neighbors). Assign zero if any condition fails. One statistic per packet. Inclusive p=(1+#null>=observed)/1000 from 999 independent within-panel permutations of unmasked cells with full selection and scoring repeated, including for zero scores. Call at p<=.05. Report actual reserved recovery separately. Independently check source sites, counts, coordinates and scores. Only score Eyes if both languages complete and each yields D>=18/24, O and A each <=3/24. Same test for Eyes, no key fit or plaintext claims.

## Follow-up 1 — opportunity and audit, fixed before diagnostics

Independently rebuild panels from offsets and keys, check every triple and selected observed score with rational arithmetic and replay every null rank with a separate scorer. Count how many D packets could expose true signs in two held panels even if an oracle chose all qualifying dedicated labels, before testing flanks or starts. Repeat the exposure bound allowing all four regardless of count. For a finite-sample reference compute exact probabilities for one sign to qualify in training and appear in two held panels if its n sites are uniformly sampled without replacement among all 1027 cells. These are opportunity diagnostics only.

## Follow-up 2 — separate source behavior from carrier dilution

Freeze a supplied-class diagnostic on the same 48 triples. For each of the four reserved labels in D/O/A, compare (a) raw flank hits in the two most frequent training labels per side, (b) the same after replacing neighbors by their source letters using supplied pools, (c) vowels on both sides, and (d) native row-start occupancy. Count held intact centers with at least one training example for (a,b), all intact held centers for (c), all free held cells for (d). Repeat with no deletions except missing flanks at body boundaries, to separate masking loss. Report fractions and denominators, no optimization. For (c) compare D to O and A with a paired one-sided randomization of whole packet differences in both-vowel totals holding exact matched counts, using all body-interior centers (ends count as misses), exact sign-flip distribution, Bonferroni four contrasts. The paired null assumes exchangeable arm totals under no association. For (d) compute the exact probability of zero starts conditional on panel counts of the four reserved labels in free cells, via hypergeometric sampling. No target test.

## Follow-up 3 — how much could perfect flank classification buy?

The supplied-pool contrast motivates a fresh synthetic power study. Freeze 96 paired attempts per language under seed 45903 and the same carrier, rejection and cap. Compare two levels of extra information, granting all four identities and true vowel labels, or granting only true vowel labels. With identities, select all four. Without identities, select up to five eligible training centers by proportion of occurrences surrounded by two vowels, then higher sample count, then lower label. Keep the primary rarity and training rules. Score held both-vowel count among selected centers. Require two panels and zero native starts as before. Use a stronger conditional null. Hold selected positions fixed, permute the remaining free labels within each held panel subject to their histogram. Fixing positions automatically conditions on exposure and starts, and training is fixed. Compute the inclusive upper tail exactly, accounting for shared flank positions. For a diagnostic upper comparison also report calls without the start requirement and then without either positional requirement. Repeat in a synthetic unmasked packet using all interior centers. No transfer of settings to Eyes. For each of these 12 diagnostics report rates at nominal .05, flag a useful separation only if >=75% D and <=12.5% each rival in both languages on complete cohorts with the original positional requirements. Require at least one true selected hit for D attribution. Validate the combinatorics by tiny enumeration and a separate simulated shuffle. This tests where information is lost, without assuming that anyone can identify vowels or dedicated signs from ciphertext.

## Follow-up 4 — no-adjacent null and independent transfer

Freeze a second null that shuffles the free cells of each panel, rejecting the entire panel permutation until all adjacent pairs differ, including across mask edges. This is uniform conditional on the panel histogram, fixed cells and no repeats. Cap at 10000 tries per panel draw (unknown on cap). Keep the original raw-label statistic, use 999 fresh full refits (if observed score is zero, p=1 exactly by nonnegativity). Recheck the original 144, then test 96 new paired packets per language at seed 45904, shuffle streams 4594000+packet-arm index and 4595000+index. Randomize round-robin letter order and distinct-host matching order on new draws to challenge alphabetical bias. Keep 1–12, 4+, five-label limit. Record D attribution and require >=72 D and <=12 per rival per language as a descriptive replication bar, no Eye eligibility. Compare fresh D over O and A call differences by exact paired sign test on discordant packets (four one-sided contrasts, Bonferroni). This checks whether the extra English calls travel with a dedicated arm even without sign identification.

## Follow-up 5 — exact opportunity envelope

For each original D count vector, under uniform placement of the four disjoint classes among 1,027 positions compute the exact probability that the union of **all** qualifying true signs touches two held panels with intact flanks. This gives an upper bound on two-panel true-sign exposure for any ranking rule under that placement law, excluding hits due to ordinary labels. Marginalize training counts first, then use inclusion–exclusion on the held panels. Report the mean across 24 count vectors at the primary 4/12 cut, dropping only the rarity ceiling, dropping both cuts, and for all four signs even with no masking. Validate against exhaustive small decks and the single-label formula. This separates scarce source material from a poor top-five selector. No change to the test.

## Follow-up 6 — strictly training-only rarity

The primary rarity filter uses a whole-packet histogram, invariant under the null but including counts from masked and held cells. To enforce exclusion even for eligibility, freeze a second version that never consults those cells. On the original 48 paired plants use the empirical min–max D reserved counts on the 365 free training cells only, capped at floor(365/83)=4, based on the uniform mean as in the primary. Also test the more permissive entire empirical free-training range without the mean cap. Require four intact centers, rank and score as before. Use the same 999 histogram shuffles and seeds per packet as primary, sharing draws across these two versions. Replay all nonzero observed statistics with rational arithmetic and verify the ranks by a second scorer. Exact p=1 for zero. Record the original 18/3 thresholds for comparison only. Neither change can reopen Eye scoring.

## Follow-up 7 — all word starts, without carrier rejection

Replace the uniform-site reference by the actual source law. Enumerate every allowed held-book word start separately for each of the nine D panel lengths and masks. Count exactly over their independent Cartesian product using saturated training multiplicities (0 through 4 for each sign), whole-panel presence bits and held intact presence bits. Compute the probability of at least two held panels exposing any of the four signs and any sign with four training occurrences (union allowed), unconditional and given all four occur in the packet. Include a diagnostic with all body interiors, same cuts. Ignore the upper frequency cut and start veto in these upper bounds. Do not condition on carrier matching, ordinary support, or adjacent rejection. Verify against direct enumeration on tiny products and independent all-four coverage by inclusion–exclusion. These calculations address true sign opportunities, not calls carried by ordinary labels.

## Follow-up 8 — same-consonant omission rival

The matched cyclic O/A assignments can attach a sign to a different consonant or a vowel. Challenge the apparent supplied-vowel advantage with a stricter conditional rival. Collapse only the top four pairs, then treat each sign as an alias of its own consonant. In each original D panel permit exchange only among occurrences of that consonant with no identical adjacent parent and away from the lead (exclude first body cell). Freeze other positions and condition on the sign count in this stratum. Permuting these labels preserves the entire per-panel histogram, source skeleton and ban on adjacent repeats. This is a contextual-control null, not another cyclic carrier. Test whether supplied-sign both-vowel hits still exceed this rival over intact held positions, masked and full. In parallel test the same pooled top-two raw flank hit total with supplied centers, training the top two on true first-six signs (at least one training example), fixing every flank rank by also freezing immediate neighbors of any of the four possible exchange classes for the raw test. Specifically only sites whose two parents are outside the four target classes can exchange for the raw test. Count only exchangeable held hits, including in the shuffle pool sites outside the scored subset with weight zero. Use exact without-replacement weighted sums per stratum and convolve across panels, signs and packets. Compare inclusive upper tails for two languages × two views × two masks with Bonferroni eight. Verify by small enumeration. This asks whether even a supplied class has a distinctive flank signature beyond the consonant itself.

## Follow-up 9 — replicate the supplied-sign exception

The unmasked supplied-sign EN raw contrast in Follow-up 8 clears .05/8. Freeze a replication at seed 45909, 192 fresh paired attempts per language with the original alphabetical carrier. Keep capped attempts as unknown and report completion. Retain all eight contrasts with .05/8, same masks and exact same-consonant exchange. Require the EN raw unmasked effect to repeat above its conditional mean at adjusted p<=.05. Split totals by the four host consonants descriptively to reveal domination by a single source. Independently recompute the tail by a site-by-site subset recurrence, including the original contrasts. This is a supplied-identity pooled diagnostic and cannot qualify the primary screen.

## Follow-up 10 — eliminate text overlap and continuous phase

The full-interior supplied-sign raw contrast replicates when pooled over many packets. Test whether reused text or a running homophone cycle is necessary. For each edition partition XVII–L in half by runo (XVII–XXXIII training, XXXIV–L held). Greedily take consecutive nonoverlapping word windows consuming enough D cells per body, discard partial last words, stop when either split runs out. Shuffle the order of windows within each body slot before assembling packets (seed 45910). No rejection based on signs being present. Use D alone with four slots always reserved, remaining 79 given as before up to demand, random round-robin order. Compare continuous phase with independent per-panel random rotations for each ordinary pool on the same text. Keep panels with missing ranks or doubles for this mechanism diagnostic and count such packets. Use the same supplied-sign raw conditional contrast as Follow-up 8, both masks × two languages × two phase conventions, Bonferroni eight. Require the full-interior effect in both phase conditions for each language to call it robust there. Report how many individual packets achieve an inclusive raw conditional tail <=.05 and have two exposed panels, to distinguish a pooled finding from packet detection. No new Eye protocol.

## What was run

Run from the root with system Python 3.9 and no packages. The command below regenerates the JSON in `results/work/W459/`. Runtimes in seconds measured per script during the study, with at most two heavy processes. Each script uses its own fixed seed or deterministic inputs.

```sh
for script in plants screen audit source_check oracle conditional opportunity strict census host replicate disjoint
do
    python3 -B "scripts/work/W459/$script.py" || exit 1
done
```

| Script | Seconds | Receipt |
|---|---:|---|
| plants | 2.3 | plants.json, offsets and keys |
| screen | 142.9 | screen.json, ranks and choices |
| audit | 233.4 | audit.json |
| source_check | 3.1 | source.json |
| oracle | 8.8 | oracle.json |
| conditional | 152.9 | conditional459.json and conditional45904.json |
| opportunity | 1.1 | opportunity.json |
| strict | 236.9 | strict.json |
| census | 53.3 | census.json |
| host | 1.7 | host.json |
| replicate | 18.1 | replicate.json |
| disjoint | 12.0 | disjoint.json |

Inputs were the two `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt` files, `results/eye_passage_context_atlas_20261029/ATLAS.json`, and geometry from `data/derived/{messages.json,trigrams.csv,source_audit.json}`. The geometry audit parsed the files containing glyphs but used only row lengths and panel, index and row-pair fields. Lead 66 was implicit in the synthetic representation, checked against the first body label. The source sampler reserves 136 words of room even in short panels. The common support requirement rejects draws where the arms use different sets of ordinary letters. Host assignment takes the first feasible distinct-host solution, trying alphabetic order and the first compatible phase. The primary shuffle seed is 459000 plus zero-based packet-arm index in EN then FI, D/O/A order. Scores use integer units of 1/70 of a held hit.

## Results

### Primary calibration

Development counts were EN ll 552, tt 286, mm 210, ss 183 and FI ll 1941, tt 1160, kk 650, nn 604. All 48 triples completed. Of 435 EN draws, 300 lacked a sign, 103 failed exact alias matching, 2 failed support and 6 failed adjacency. Of 87 FI draws those numbers were 2, 56, 1 and 4. Accepted four-sign totals were 243 EN and 727 FI in each arm. The individual counts ranged from 1–7 EN and 1–20 FI. All 96 EN signs and 84/96 FI signs met the pooled 1–12 criterion.

| Language, arm | Rare of 1,992 labels | Eligible after training | Selected | Reserved among selected | Two panels | Calls /24 | Min p |
|---|---:|---:|---:|---:|---:|---:|---:|
| EN dedicated | 1217 | 144 | 110 | 0 | 12 | 5 | .001 |
| EN omit | 1203 | 135 | 107 | 1 | 16 | 1 | .039 |
| EN alternate | 1192 | 136 | 107 | 2 | 11 | 1 | .009 |
| FI dedicated | 1101 | 203 | 119 | 12 | 15 | 1 | .029 |
| FI omit | 1081 | 181 | 102 | 12 | 11 | 2 | .027 |
| FI alternate | 1065 | 163 | 105 | 11 | 12 | 1 | .024 |

One refitted test per encoding, 144 tests in calibration. The minima describe the menu, with no individual discovery claim. Even the .001 English hit was on ordinary signs. The rivals met the false-call limit but the dedicated arms missed the required sensitivity. No Eye label scoring, selected Eye outputs, readout, key search, or recovery gate.

### Follow-ups 1, 4 and 6 — replay and controls

The atlas covered 363 distinct body cells. After both deletions, free counts were 49/23/33/77/84/99 and 43/19/21. Intact centers were 45/17/27/75/80/97 and 39/14/17. Held native starts surviving the mask were E4 25,51, W4 25 and E5 25,103 (zero-based body). Separate regex scanning, cyclic iterators, row-length reconstruction, rational ranking and direct Fisher–Yates replay matched the 144 encodings, selections, observed scores, inclusive ranks and positive-null counts across 143,856 refits. An initial audit launched before screen.json existed stopped on that dependency and was rerun in full.

No EN sign had four intact training sites. In FI 27 did, 16 remained after rarity filtering, and those 16 had only six intact held occurrences combined. Taking all qualifying signs could expose two panels in 0 EN and 2 FI packets. Even taking all four regardless of training or rarity reached just 5 EN and 13 FI packets.

The no-repeat null changed no original calls. Randomizing pool and host order on fresh packets gave D/O/A calls 6/5/4 of 96 EN and 11/4/6 FI. Of D calls, zero EN and two FI had even one selected dedicated center in held triples. Smallest paired p was .032715 for FI D over O, adjusted .13086. No generation caps or conditional shuffle caps (max 71 tries). Using strictly free training counts, 0–4 gave 3/1/1 EN and 2/3/1 FI calls. The entire empirical 0–11 range gave 4/4/6 and 3/3/4. Both versions selected zero EN dedicated signs and two FI dedicated signs across the 24 D packets per language. The two independent scorers agreed.

### Follow-ups 5 and 7 — why there are so few opportunities

Under uniform placement a single sign occurring six times has probability .000499 of four training hits plus two held panels. At 12 occurrences this is still only .05956. Selecting every qualifying sign, the exact probabilities averaged over the 24 packet count vectors were as follows.

| Placement | EN | FI |
|---|---:|---:|
| Uniform, masked, primary count rules | .000185 | .04225 |
| Uniform, masked, no upper cut | .000185 | .12707 |
| Uniform, masked, all four | .09577 | .45844 |
| Uniform, full interiors, all four | .78732 | .99614 |

The placement calculation sums hypergeometric training allocations, then subtracts the union of placements confined to one or zero held panels. Exhaustive eight-cell examples and 20 single-sign comparisons passed.

The source census instead counts every independent nine-start tuple, 88,213⁹ EN and 47,947⁹ FI. All four signs occur with probability .327895 EN and .979945 FI. Conditional on this coverage alone, exact opportunities were as follows.

| Actual source, before other rejection | EN | FI |
|---|---:|---:|
| Masked, four training sites required | .000318 | .18526 |
| Masked, all four signs allowed | .07608 | .52782 |
| Full interiors, four training sites required | .03767 | .95038 |
| Full interiors, all four signs allowed | .69613 | .99566 |

A direct 3⁹ enumeration and independent inclusion–exclusion check on coverage agree. These bounds allow pooling across different true signs. They do not bound panel exposure by unrelated labels or condition on the other rejection steps.

### Follow-ups 2 and 3 — supplied language information

Both neighbors were vowels at 198/243 D sites versus 65 O and 72 A in EN, and 683/727 versus 240 and 248 in FI. All four paired sign-flip p-values were <=1.20e-7 before correction. Internal pairs need not be surrounded by vowels. In masked held data, with at least one training occurrence and true signs supplied, transferring the top two neighbors per side hit 0/26 raw versus 6/26 decoded letter flanks EN, 9/92 versus 35/92 FI. True signs avoided all held starts in 23/24 packets per language, with conditional expectations 22.47 and 20.69. Avoidance also occurred in 22–24 packets per rival. Row starts offer little discrimination.

On fresh paired data, the supplied-vowel conditional tail counts assignments along paths whose edges join the two flanks of a selected center. The recurrence handles shared neighbors and fixes selected sites. All 660 small enumerations agreed, with max absolute simulated mass error .00289 in 30,000 draws on a longer example.

| Supplied vowels, 96 per arm | EN D/O/A calls | FI D/O/A calls | EN/FI D calls with true hit |
|---|---|---|---|
| Masked, signs supplied | 4/0/0 | 19/2/1 | 4/19 |
| Masked, signs selected | 2/3/3 | 15/7/2 | 0/9 |
| Full, signs supplied | 55/4/4 | 66/13/12 | 55/66 |
| Full, signs selected | 14/21/17 | 57/44/42 | 1/47 |

Even removing both positional requirements in the masked supplied-sign version yielded only 11 and 32 D calls. Full-interior FI with signs supplied went from 95 calls with two-panel exposure to 66 after the start veto. These 12 variants are diagnostics only.

### Follow-ups 8–10 — matched ordinary consonants

The table gives observed hits versus expectation under within-consonant exchange, conditional on the supplied centers' identities and panel counts. Raw counts score sides separately. Vowel counts require both sides. Each original and replication menu has eight contrasts. A separate site-level recurrence and independent stratum construction reproduced the exact tails.

| Language and view | Original 24 | Fresh 192 | Fresh p |
|---|---:|---:|---:|
| EN raw masked | 0 / 0.33 | 15 / 9.37 | .0190 |
| FI raw masked | 9 / 7.41 | 51 / 47.30 | .2720 |
| EN raw full | 12 / 5.71 | 111 / 63.48 | 1.66e-12 |
| FI raw full | 34 / 30.59 | 390 / 318.75 | 7.50e-8 |
| EN vowel masked | 15 / 5.56 | 116 / 55.84 | 1.16e-21 |
| FI vowel masked | 52 / 31.51 | 390 / 272.57 | 1.58e-20 |
| EN vowel full | 65 / 29.70 | 606 / 268.86 | <1e-200 |
| FI vowel full | 240 / 160.02 | 1992 / 1385.85 | <1e-200 |

All four original vowel comparisons passed .05/8. Only EN full passed among original raw contrasts (p=.004614), with ss contributing 8 of 12 hits and 45 of 111 on replication. Neither fresh masked raw result passed. All 384 fresh triples completed.

Disjoint runos and nonoverlapping text replicated full raw enrichment with supplied signs. Continuous/rotated phases gave pooled EN p=6.56e-11/9.58e-9 and FI p=.0000726/2.43e-8. None of four masked contrasts passed .05/8 (minimum .01260). Even full interiors produced just 2/340 and 1/340 individual EN successes, 5/257 and 15/257 FI. This mechanism check retained incomplete coverage in 227/280 EN and 5/176 FI packets respectively and adjacent repeats in 37/40 EN and 20/41 FI packets respectively (counts by phase). It cannot qualify as primary calibration.

## Limits

The result is underpowered for the Eye question. The test relied on specific source editions, word segmentation, exact alias-count matching and a panel layout unrelated to source word starts. The full-histogram eligibility choice was checked separately using only free training cells. Repeated samples can reuse source passages except in the disjoint experiment. The paired and conditional p-values test the stated exchangeability models, with family corrections within each follow-up. Pooled effects depend on supplied information and cannot validate a label finder. No evidence here excludes dedicated signs, omission or other homophone mechanisms in the puzzle.

I stopped before the hour after the ten follow-ups exhausted the useful checks on this prediction. Every eligible source start entered the exact exposure calculation, both mask interpretations failed, and even supplied signs did poorly at one packet. Further draws cannot repair the frozen threshold. A new source model, added side information or a different selector would change the question.

## Next

No further W459 run recommended. Retain the census as a feasibility check before testing another rare-class transfer proposal (about one minute for both editions).

WORK_SUMMARY id=W459 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=16
