# W658 — Use the altar alphabet complement as a running key (Codex worker, GPT-6, 2026-12-14 04:00:52–04:17:58 UTC)

## Result

None of the 16 BADMAGICK product settings yielded readable English or Finnish.
The alphabetical complement reached 12 consecutive letters or spaces, versus 14 in reverse.
Even with just one clock, 66.5% of all complement orders matched or beat 12.
With a shared phase, every reordering of both lists needs at least 57 distinct plaintext ranks.
This rules out small source alphabets under this rule. Other uses of the altar remain open.

## Test as fixed before running

G2265 F2265-19 and CHECK_2265 describe a reported reconstruction. IDEAS.md under “Altar keyword-alphabet and glyph comparison” and the October 23 glyph and 7,452-setting keyword checks cover ambiguity and prior named ciphers including a longer phrase. Targeted altar, BADMAGICK and keyword-alphabet searches there and in data/research-map.json disclosed no matching two-speed product with wire feedback. No claim of independent identification.

Use Batch 32 E via W649 physical reconstruction and CSV comparison, natural order, sorted body chart, preserve raw first and 66. Use W060 ALPHABET, all alphabetic characters including lowercase plus ordinary space for L. Stable unique BADMAGICK gives BADMGICK, V is A–Z minus U in ascending or descending order. With U fast index U by t mod 8 and V by floor(t/8) mod 18. Exchange roles for V fast. Reset t=0 and previous wire=66 per payload. Encode c = x + s U V + previous wire mod 83 with s=+1 or −1, both letters A=1 or both lowercase ASCII. Thus 16 literal settings. Compare independent rectangular table inversion and cumulative re-encryption including physical rows. Check all ranks at all phases, bilingual K first nine runo prefixes, and single-wire damage against known input.

For each of 199 N packets uniformly shuffle each payload independently rejecting doubles including join, take longest within-panel uninterrupted letters/spaces over all 16. For 199 independent shuffled V orders use same actual wires and max over the eight forward settings per order against ordinary ascending's eight (also record paired reversed maxima). Seeds big-endian SHA256(W658|N|i) and SHA256(W658|V|i), i=1..199, Python Random. Inclusive plus-one upper tails, Holm .05 over both. Read every literal packet and strongest N and shuffled-V controls in full, first in enumeration on ties. Require significant N excess, sustained clauses on two panels continuing on a third, exact replay and no comparable readable control. Attribute to ordinary complement only with strict win over reversal and every scrambled order plus significant V comparison. No score alone qualifies. A miss closes only this menu. No fitting.

### Follow-up 1 — Can a different complement order or reset rescue the text?

Fixed after the L miss. Derive lower bounds on compulsory out-of-palette cells without selecting a key or decoding any new text. Use four nested/overlapping palettes in W060 order as in W649 capacity checks (30 uppercase including ÅÄÖ and space, 41 adding . , ? ! : ; - ' " ( ), 45 all letters/space, 56 adding the same punctuation to 45). For each speed, sign, mapping and **every** cyclic phase (144), pool observations at each V slot. Charge each slot the minimum mismatch count over its 18 possible letters independently, allowing even repetitions. Also obtain the transposed bound for arbitrary U order with ordinary or reversed V. Sum before minimizing over phase for a shared reset and separately per panel for fully independent resets and orders. Repeat dropping the first 24 payload ticks throughout to allow uninterpreted openings. Report the most permissive lower bound. Positive bounds rule out fully in-palette text, with ≥10% required exceptions a separate robustness benchmark. No probability or language inference. Verify by independent rectangular lookup and direct schedule counting, zero bound on in-palette EN/FI K controls, and exhaustive reduced examples. The map’s outer-gap-skip-linear-depth already addresses small consecutive codes on two 82-way carriers. This asks for error counts on mixed palettes and independent phases under W658's 83-way product.

### Follow-up 2 — Any split, both halves free

Fixed before the broader calculation. Allow **every** split of 26 letters into two nonempty lists, either speed, either order, any nonzero numeric values modulo 83 (even repetitions), either sign absorbed in one list, any common cyclic phase. Test all 25 fast widths w, slow height 26−w. Use the same four palettes, full and after skipping 24 payload ticks. Count compulsory exceptions across all panels. First ignore product structure entirely and allow a free additive mask per tick. Then pool ticks at each table cell after phase rotation. In each pair of rows the two masks must have constant nonzero ratio across columns. For each ratio and each column separately charge the fewest exceptions possible for the two cells, sum, then take the smallest cost over ratios. Sum across all row pairs, dividing by the multiplicity (height minus one) and rounding up. Also test the transpose and use the strongest valid bound, including independent cells. Minimize over phases and widths. This only bounds costs, never selects masks, ratios, keys or text. Check by a second route, exhaustive small examples and supplied product plants. Same positive and 10% criteria as Follow-up 1. No random inference.

### Follow-up 3 — Remove the W060 source alphabet assumption

Fix before running. For Follow-up 1 shared-reset rules, bound the number of distinct plaintext ranks needed **under any fixed injective source chart**, allowing arbitrary scattering of letters, space and punctuation over 83 positions. For each variable slot and possible letter form a set of required residues by pooling wire differences at that slot and translating by the prescribed product. Use (a) maximum of individually compulsory support sizes and (b) maximum over every pair of slots of the smallest union size for distinct choices. Use also (c) disjoint consecutive triples of slots starting at slot zero, minimizing union size for three distinct choices and taking the largest lower bound. Keep only counts. Minimize over all phases and rules, separately for either list free, full and trimmed. Bounds above 30 or 41 disallow even scattered versions of the corresponding normalized source inventories. This gives no claim against larger alphabets. Check with an independent set computation, known synthetic plants and tiny exhaustive permutations.

### Follow-up 4 — Exact counting check on complement attribution

Fixed after the sampled V comparison. Count over all 18! orders without generating keys or scoring individual plaintexts. For U fast, runs of length 12, 13, 14 or 15 span exactly two or three 8-cell slots. Mark the adjacent ordered pairs and triples sufficient to witness such a run at their position on any panel under any of the four U-fast sign/mapping settings. Count permutations avoiding all witnesses by subset dynamic programming. For 12 and 13 compare to the ascending score (tie-or-better and strictly better), for 14 and 15 also include the reversed order of each permutation against the full orientation maximum. These exact fractions for U fast are lower bounds on the corresponding full speed menu fractions. Keep original tests unchanged. Check constraints by direct character runs on sampled orders, count in reverse traversal too and exhaust small instances. No order reconstruction. A positive strict count refutes a strict ordinary win even without Monte Carlo. A lower bound above 1/2 would additionally put ordinary at or below median. No new significance claim.

### Follow-up 5 — Distinguish lack of power from a literal miss

Freeze a supplied-key sensitivity study only. Use all valid W649 K windows (spaces between alphabetic runs, 50 runos per language, no crossing). For each language, length and all 16 literal settings count windows with no wire double including the head. This condition is pointwise x[t] ≠ −sUV mod 83. Cross-check two exact counts, multiply fractions only as a **model diagnostic** for independent uniform window draws, without a significance claim. Then for each of the eight ascending keys in each language generate 24 independent nine-panel packets with per-panel uniform starts conditioned on no doubles, redrawing packets missing any wire rank (limit 10,000 attempts). Test the maximum-run and attribution criteria on known positives versus 199 N and 199 scrambled orders, with all menu arms and Holm as before. Also check sensitivity to 10% and 25% nonletter insertions by replacing floor(p×length) random payload cells per panel with uniform nonletters other than space, rejecting the forbidden rank, maintaining support. Couple levels by nested replacement positions and random symbols. Seeds SHA256(W658|power-LANG-KEY|i) from i=1, C++ mt19937_64 seeded by high 64 bits for controls. Verify independent replay and best score recount. Count strict order wins, joint statistical passes and ties, by language and speed. At least 18/24 joint passes per clean key/language is the descriptive power benchmark. This assesses the numeric screen, without regrading actual text or testing any fitted recovery.

### Follow-up 6 — Both orders free with scattered source ranks

Fixed after Follow-up 3. Cover all 8! × 18! orders of the two original letter sets simultaneously, both mappings, signs and clocks and every common phase. Take only full nine-way payload ticks 24–96 inclusive. Choose 4×4 rectangles by taking four consecutive nominal slow rows starting at floor(24/w)+1, and fast columns 0–3 or 4–7, w=8 or 18. Check all ticks are in range. A phase adds a constant to the slow index plus at most one carry cut within a nominal row, so at least one of these two blocks has no internal cut. Every such block has four distinct letter choices on each axis without further order constraints. Certify lower bounds on support via unions of observed translated sets over all local injective assignments, with pruning only when adding more cells cannot reduce support. Retain counts, no key, assignments or text. Check by traversing in the other axis order and with exhaustive toy examples. Require >30 or >41 for the corresponding chart-size obstruction. No charge against the earlier thresholds for an inconclusive bound.

Pre-run indexing correction from W060 lengths: 5×18+7=97 is outside the shortest payload. Use columns 0–3 and 3–6 for both widths. Their three internal boundaries are disjoint, so the carry argument still holds.

### Follow-up 7 — Does the 56-character palette survive arbitrary placement?

Fixed after the 4×4 bound cleared 41 but fell below 57. Use 5×5 blocks starting at payload ticks 24 and 28 with row stride w and column stride 1. Include only panels present at each tick through 104. Four boundaries per block, disjoint modulo 8 and 18, again ensure coverage. Count all local injections whose translated support uses ≤56 ranks, pruning supersets as soon as the threshold fails. If any remain, the bound is inconclusive for that block, report its minimum support and stop extending this diagnostic. Zero throughout excludes even an arbitrary scattered 56-symbol source under both orders. Verify with a second traversal, explicit phase check, exact small histograms and supplied scattered 56-rank cases.

## What was run

From the repository root with Python 3.9.6 and the installed Clang C++17 compiler. All scripts are in [scripts/work/W658](../../scripts/work/W658/). JSON files of the same stems are in [results/work/W658](../../results/work/W658/). Runtime fields are elapsed seconds per script, with some runs overlapping. The only generated files are local compiler products, regenerable as follows.

```sh
mkdir -p generated/work_W658 results/work/W658
export TMPDIR="$PWD/generated/work_W658"
for name in ratio support orders power blocks five
do
  clang++ -O3 -std=c++17 -fno-modules scripts/work/W658/$name.cpp -o generated/work_W658/$name
done
for name in trial bounds ratio support orders power blocks five
do
  python3 -B scripts/work/W658/$name.py
done
```

## Results

### Literal test and controls

Physical triangles agreed with JSON and CSV, and replay rebuilt all rows. The nine payloads have lengths 97, 101, 116, 100, 135, 122, 117, 118 and 112, totaling 1,018 after the nine indicators. U = BADMGICK and V = EFHJLNOPQRSTUVWXYZ. The rectangular implementation uses explicit letter numbers, transposes the product table for U fast and re-encodes by cumulative summation. The 16 schedules passed 83 ranks × 288 ticks each, 32 bilingual packet round trips and 32,576 one-cell perturbations. Increasing a wire by one increases its decoded rank by one and decreases only the next by one when present, modulo 83.

[trial.json](../../results/work/W658/trial.json) records all readings, controls, zero-based witness starts and null maxima. Runtime 19.94 s. Key codes give V orientation F/R, fast list U/V, 1 for A=1 or a for lowercase ASCII, then encryption sign. All runs below are measured within one panel.

| V order | U1+ | U1− | Ua+ | Ua− | V1+ | V1− | Va+ | Va− |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ascending | 12 | 8 | 8 | 9 | 8 | 9 | 10 | 9 |
| Descending | 10 | 10 | 9 | 10 | 9 | 8 | 14 | 12 |

I read all 16 distinct nine-panel outputs in full. None contained sustained clauses. The best ascending span was `bNKYmaElFCÅF` at W4[47,59), the reversed winner `LDloPZBQoXMaTe` at W4[45,59). Only 531–578 of 1,018 characters were letters or spaces. Exact re-encryption passed throughout, as expected for reversible arithmetic.

* N produced 139/199 maxima ≥14, p=.700. The V comparison produced 169/199 ≥12, p=.850. Both Holm-adjusted values were 1. Including both orientations in every V control gave 144/199 ≥14 descriptively.
* I also read the full strongest controls. N draw 104 RU1+ reached 21, scrambled draw 133 FUa− reached 24 and reverse-scrambled draw 28 RU1− reached 25. None was readable. These rankings do not establish that the reverse order is meaningful.

### Follow-up 1 — Required exceptions

[bounds.json](../../results/work/W658/bounds.json), 336.90 s. Entries are lower bounds in palette order **30 / 41 / 45 / 56**. With V free the original U stays fixed. With U free both regular and reversed V are covered. Independent panels may even change speed, mapping and sign. Each lower bound holds for every permitted order, since allowing a fresh choice at each slot drops the all-different constraint.

| Free list | Ticks omitted | Phase zero | Shared phase | Independent panels |
|---|---:|---|---|---|
| V | 0 | 494 / 349 / 309 / 191 | 480 / 335 / 296 / 179 | 214 / 101 / 65 / 3 |
| U | 0 | 554 / 411 / 368 / 245 | 536 / 398 / 353 / 231 | 367 / 221 / 186 / 83 |
| V | 24 | 389 / 284 / 241 / 151 | 386 / 277 / 239 / 141 | 131 / 44 / 18 / 0 |
| U | 24 | 442 / 328 / 292 / 198 | 420 / 317 / 280 / 181 | 263 / 153 / 131 / 47 |

The full and trimmed denominators are 1,018 and 802. Zero leaves feasibility open. Two implementations packed counters along different axes and agreed for all 24 rules × 144 phases × two trims. Checks included 60 small exhaustive assignment comparisons and 48 bilingual plants.

### Follow-up 2 — Any alphabet split

[ratio.json](../../results/work/W658/ratio.json), 151.53 s. For observed differences d at cell i, write Cᵢ(k) for the count with d−k outside the palette. For rows a,b, charge min over nonzero r of the sum over columns j of min over nonzero k of Cₐⱼ(k)+Cᵦⱼ(rk). The true factor ratio and masks are admissible, so each charge is a lower bound. Dividing the sum by the number of partners avoids double counting. Whole-row phase shifts only rename rows, leaving 325 phase classes across 25 widths. Two enumerations of ratios and two aggregations of pairs agreed. All 20 tiny 2×2 checks matched exhaustive rank-one enumeration and four planted packets had zero bound.

| Family | All ticks | Omit 24 |
|---|---|---|
| Free common additive mask each tick, zero allowed | 304 / 111 / 145 / 19 | 259 / 98 / 126 / 18 |
| Any split, nonzero products | 319 / 155 / 152 / 37 | 269 / 130 / 131 / 32 |
| Width 8 | 326 / 168 / 157 / 46 | 276 / 144 / 134 / 39 |
| Width 18 | 322 / 157 / 154 / 39 | 271 / 130 / 132 / 32 |

Even the broadest product row clears 10% exceptions for each of the first three palettes. The 56-symbol bound is positive but below 10%.

### Follow-up 3 — Arbitrary placements

[support.json](../../results/work/W658/support.json), 103.51 s. Minimum compulsory distinct ranks, shown as singleton / pair / triple / strongest combined before phase minimization, were 35 / 53 / 60 / 60 with V free and 58 / 73 / 75 / 76 with U free. Omitting 24 gave 32 / 49 / 56 / 56 and 54 / 70 / 71 / 74 respectively. Union and complementary intersection counts agreed, with 40 tiny permutation checks and 48 scattered-chart plants.

### Follow-up 4 — Exact order comparison

[orders.json](../../results/work/W658/orders.json), 5.98 s. Of 6,402,373,705,728,000 permutations, U fast alone reaches 12 for 4,257,283,594,589,465 (66.50%) and 13 for 3,064,956,448,948,976 (47.87%). Allowing either orientation it reaches 14 for 51.43% and 15 for 35.99%. Thus even a subset of the menu puts both observed scores at or below their respective medians. These fractions count dependent runs only once per order. The DP stores the used set and last letter, splitting by penultimate letter only when a forbidden triple requires it. Counts agreed in both directions, on 24 small exhaustive instances and with direct witness tests for 201 orders.

### Follow-up 5 — Sensitivity

[power.json](../../results/work/W658/power.json), 105.15 s. Bit masks of forbidden starts and a direct scan agreed on all 100 runos. Under independent K windows, the probability of nine double-free panels ranged from 5.68×10⁻⁷ to 3.28×10⁻⁵ for EN and 1.89×10⁻⁶ to 4.77×10⁻⁵ for FI across the 16 settings. Real shared openings violate independence. This explains why the power study conditioned on legal windows. No support redraws or caps occurred. Within packet, levels reuse the same control RNG seed.

| Language, fast list | Clean | 10% replaced | 25% replaced |
|---|---:|---:|---:|
| EN U | 96 | 91 | 11 |
| EN V | 96 | 95 | 9 |
| FI U | 96 | 95 | 11 |
| FI V | 96 | 94 | 13 |

Counts out of 96 require both numerical tests and a strict ascending win. Every clean setting reached 24/24. At 25% replacement, 124/384 passed both statistical comparisons but only 44 also won strictly. The clean benchmark therefore supplies little assurance for symbol-heavy text. These are numeric checks on supplied keys only.

### Follow-ups 6 and 7 — Joint order obstruction

[blocks.json](../../results/work/W658/blocks.json), 31.15 s. Each 4×4 block gives an exact support histogram over 8P4 × 18P4 = 123,379,200 local injections. The smallest support across the 16 blocks was 50. Direct residue translation and rotating bit sets on transposed axes agreed, including four brute-force small histograms.

[five.json](../../results/work/W658/five.json), 57.83 s. Each of the 16 entries is an empty histogram **below or at 56**, after accounting for 8P5 × 18P5 = 6,909,235,200 local injections per block. The C++ traversal counts the number of completions at pruned branches and asserts full coverage. The transpose intersects missing sets in reverse axis order and gives the same counts. Three small exhaustive planted histograms match at thresholds 83 and 56, including positive witnesses. Neither enumeration reconstructs an order.

For any phase, the slow index changes at only one boundary modulo the fast width. The two five-column starts 24 and 28 have disjoint sets of four internal boundaries modulo either width. Thus at least one rectangle has five intact rows, each with the same five fast indices and a different slow index. For its true letters, each observed wire difference minus the signed product must be a plaintext rank. A source using at most 56 ranks would therefore have contributed to one of the recorded histograms. **At least 57 distinct ranks are necessary** even if both lists are permuted, the phase is unknown and the opening 24 payload ticks are ignored. This is a lower bound, with no assertion that 57 suffices.

## Limits

The reported altar reading is uncertain. G2208 F2208-9 describes MAGICK as a deduction. This test assumes ascending wire ranks, additive previous-wire feedback, one digit per plaintext symbol, a product of the specified lists and a reset per panel. The scattered-rank certificate requires common phase, sign, mapping and clock and fixed letter sets. It cannot exclude a larger source inventory, homophones using more ranks, a different wire chart or different feedback. No fitted Eye key recovery, gate run or holdout claim. All controls and certificates are specific to this work item.

I stopped before the hour because the literal menu, direct control comparisons, exact median check, planted sensitivity and joint order obstruction settle the stated prediction through the widest declared source inventory. Further shuffles or longer blocks would not change that decision. A new interpretation would require an additional clue.

## Next

No further W658 run recommended without independent evidence for a different use of the altar alphabet.

WORK_SUMMARY id=W658 verdict=NOTHING readable=no gate=none eye_data=yes minutes=17
