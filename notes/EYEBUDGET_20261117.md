# EYEBUDGET — step 1352, lane 3

**STOP: the bit budget does not calibrate, so no 83-card key-pinning claim or known-letter target is released.** It matches **8/10** tiny census cells (32/40 known-fraction comparisons), but only **2/4** required 29-card directions. All 40 matched shuffled-control comparisons have no unique key: 26 have zero solutions and 14 have multiple solutions. No readable text was recovered; no Eye ciphertext was read, hashed or fitted.

Stage 0 **PASS**. The four row formulas match all permutations at sizes 5–9: **409,080 permutations, 20 law/size checks**, including both sparse and adjacent-reader no-double predicates. Five exhaustive gauge/layout checks also pass, including layout weights by circular reader runs. Full counts at 5–9,29,43,83 are in [ROW_COUNTS.csv](../results/eyebudget_1352_20261117/ROW_COUNTS.csv); these are generic row counts, before pinning row 0.

|83 cards, supplied readers 3j|All rows|No-double rows|Bits per accepted row|
|---|---:|---:|---:|
|L1249|5,696,623|5,606,956|22.419|
|W4, support ≤4|16,725,746|16,461,092|23.973|
|W8, support ≤8|592,860,360,456,380|574,076,273,686,310|49.028|
|Free|83!|56 × 82!|413.332|

The exact formulas are `M_L=1+2*C(n,3)+3*C(n,4)`, `M_Ws=sum_{k≤s} C(n,k)*!k`, and `M_free=n!`. Put `F=M(n−1)`, `E=(M−F)/(n−1)`, and `b=reader[j]−1 mod n`. Accepted rows number `M−1[b∈R]*F−(a−1[b∈R])*E`; the forbidden preimage events are disjoint. Sparse 3j banks use `a=min(27,floor(n/3))`; the 29/43-card A27 receipts instead use `floor(n*j/27)`, counted separately.

Initial names have n! arrangements. L1249/W4/W8 pin T0=identity: their universal positional gauge is the n rotations commuting with +1; supplied readers remove it. Unknown ordered layouts have `(n)_a/n` rotation orbits, or `(n−2)_(a−1)` after T0's no-double restriction. Different banks have different row counts; [GAUGE_CHECKS.json](../results/eyebudget_1352_20261117/GAUGE_CHECKS.json) gives the exact run-weighted sum and finite checks. Unanchored free moves have S_n gauge: unknown readers add zero bits after quotient, while supplied readers retain S_(n−a) gauge. Pinning free T0 breaks that symmetry to rotations.

Both rebuilt 1298 four-gram tables match their committed native hashes exactly. The pinned heldout works are PG74896 and Finnish *Lehmus*, heldout rather than plant sources in 1283 and never planted here. No claim about every other historical task's use is made. [LANGUAGE.json](../results/eyebudget_1352_20261117/LANGUAGE.json) records 388/13 nonoverlapping nine-message blocks.

|Bits per letter|EN|FI|
|---|---:|---:|
|Unconditional full-message likelihood|2.4214|2.7336|
|Unknown suffix given a 50% known prefix|2.3877|2.7250|
|Full heldout four-gram context|2.3962|2.7201|
|Context-free unigram comparison|4.0647|3.8533|

These are predictive cross-entropies, not proven source entropies. Conditioning improves the identical suffix versus resetting its context by only 2.921/1.898 bits per message at 50%: a four-gram sees at most three prefix letters.

Stage 1 enumerates every key/text pair for two laws, 6–8 cards, three letters, eight fixed candidate message pairs, and 0/50/75/100% known prefixes. Names and two legal move rows are unknown; T0 is fixed. Symbolic name completion covers **36,514,349,280 full keys** across ten cells using **8,274,016 row-pair/text trials**. Independent push decoding explicitly enumerates **25,948,800 complete keys**, reproducing all 32 checked counts. The frozen predictor uses key count × exact crib-compatible language size / no-double ciphertext capacity, collapsing shared opening observations and distinct siblings. It misses both seven-card cells: **131 and 2 keys**, each with one plaintext, where it predicts uniqueness. [Census](../results/eyebudget_1352_20261117/CENSUS_SUMMARY.csv), [independent audit](../results/eyebudget_1352_20261117/AUDIT.json).

The required 29-card labels give **L1249/50% PASS; L1249/75% PASS; W8/full FAIL; free/full FAIL**, in both languages. The scalar budget calls all four pinned. At full text it compares W8 **895.4** and free **2773.3** key bits against **4413.2** bits of opening-deduplicated no-double capacity. Exact sibling corrections and pinning free T0 do not rescue the misses. The cited 1325/1330/1335 reports themselves describe capped searches, not certified null/wrong-key witnesses; those requested labels remain supplied calibration requirements, not newly established facts.

The 131-key example has a terminal-only letter: its move cannot affect any later output. All keys give one text, and the matched finite-language null has zero solutions. Thus raw key uniqueness is stronger than the owner's plaintext-plus-equivalence/null rule. Neither this count nor its failure establishes which laws could ever pass that gate. **For all four 83-card laws, readers supplied or unknown, key/text budgets, fewest-known-letter targets, and the 20 random-tie controls are SKIPPED_RULE under the mandatory calibration STOP.** No numbered fact or solver constraint is added.

Start **2026-11-17T03:38:52Z**, cap 9,000 awake seconds; one numerical worker, longest census including replay 6.843 s. A fresh-directory replay reproduces both exact tables, all40 census rungs and both LM hashes in49.995 s. All children are reaped, bulk/temp/cache stay in `generated/eb1352`, and the venv is unchanged. Clock-origin and audit-assertion corrections are retained in CLOSEOUT; an inventory helper also displayed unused U-branch metadata, which entered no calculation. Compact receipts and regeneration: [results/eyebudget_1352_20261117](../results/eyebudget_1352_20261117/).

NEXT: Locate and independently replay the claimed 29-card W8/free null-certification witnesses.
