# Aligned ancestry and matched-dose return sites — step 878

No readable unknown text appeared. The ordered law label is **CANNOT_REACH**; the anatomy label is **ANATOMY_NOT_MATCHED**. This is a synthetic Tier1 screen, with no Eye key fit, raw Eye read/hash, cipher SIGNAL, family exclusion, Tier2 promotion or recovery-gate credit. The owner98% plus proven-equivalence gate is unchanged and unused.

**Gate interpretation:** no setting met the task's selection-half MAPW>=5% prerequisite. The two predeclared fallback choices are diagnostic pilots only. Their numerical S2>=45 rates are89/128 and81/128, so they do clear the numerical10% reach threshold. The prompt provides no separate empty-selection label; CANNOT_REACH is used here for the selected-law pipeline's failed selection prerequisite, **not** for inability of AS to reach the S2 band. A1024-trial law main and512-trial own-null mains are forbidden by that prerequisite and were not run. No law-machine main result is claimed.

Start **2026-11-02T04:25:31+00:00**; all elapsed UTC is charged awake under the never-sleep Mac contract. Stage clock receipts are in [CLOCK](../results/aligned_ancestry_20261102/CLOCK.jsonl). Machine results below are **pilot only**; anatomy results are **main**. One Python numerical process plus at most one single-thread Node child; all children are collected.

## Recheck of875

The planner tally agrees: **True**; no LATE5 flag disagreements. First-failure order is S2<45, S2>95, bin0>6, bin1<8, bin2>24, bin3<28, bin4>24. Earlier failures can conceal later clause failures.

|Cell|n|S2 in45..95|LATE5|First failure counts|
|---|---:|---:|---:|---|
|BIN|512|48|11|{'PASS': 11, 'S2>95': 464, 'bin0>6': 5, 'bin1<8': 2, 'bin2>24': 26, 'bin3<28': 2, 'bin4>24': 2}|
|HALF|512|447|85|{'PASS': 85, 'S2<45': 53, 'S2>95': 12, 'bin0>6': 125, 'bin1<8': 59, 'bin2>24': 57, 'bin3<28': 116, 'bin4>24': 5}|
|NONE|512|32|1|{'PASS': 1, 'S2<45': 480, 'bin0>6': 24, 'bin1<8': 1, 'bin3<28': 6}|
|REAL|1024|887|302|{'PASS': 302, 'S2<45': 7, 'S2>95': 130, 'bin0>6': 243, 'bin1<8': 57, 'bin2>24': 158, 'bin3<28': 100, 'bin4>24': 27}|
|SHIFT|512|322|11|{'PASS': 11, 'S2<45': 105, 'S2>95': 85, 'bin0>6': 113, 'bin1<8': 65, 'bin2>24': 50, 'bin3<28': 74, 'bin4>24': 9}|

## Pre-text plans

All plans are constructed before text or ciphertext. REAL is875's supplied-map/opening/lead-in SB3L anchor. BIN_M starts with875 BIN and removes anchors in seeded order while retaining875 feasibility-addition order. RUN_M moves maximal expanded REAL runs whole within pair and start lag bin; PAIR_M moves them to another pair at the same relative lag. Moves are all-or-none under opening/no24 feasibility. Dose thinning can remove individual sites after a whole run is moved; the move manifest separately verifies that movement itself never splits a run. SUM_M creates uniformly sampled pairs and seeded starts using only five closure counts and mean run length, plus generic supplied framing; no REAL pair or clock enters its proposal function. It receives the same base-map feasibility and dose-thinning channel as the other anatomy cells.

Matching is the frozen128-plan mean within10% of REAL in each of the first four lag bins. Failing cells remain **ungraded**, even when their machine rows are printed. No positional or dose-sufficiency inference is made from an unmatched cell.

|Plan|Mean forced bins1–4/5–8/9–16/17–32/33–64/>64|Relative errors first four|Status|
|---|---|---|---|
|BIN_M|[9.6015625, 18.3828125, 32.4296875, 79.7421875, 0.4453125, 0]|[-0.46658, -0.47478, -0.29501, -0.37211]|NOT_MATCHED|
|PAIR_M|[12.125, 30.6640625, 41.328125, 109.9296875, 0.359375, 0]|[-0.32639, -0.12388, -0.10156, -0.13441]|NOT_MATCHED|
|REAL|[18, 35, 46, 127, 2, 0]|[0.0, 0.0, 0.0, 0.0]|MATCHED|
|RUN_M|[10.109375, 29.375, 43.3671875, 108.140625, 1.8671875, 0]|[-0.43837, -0.16071, -0.05724, -0.1485]|NOT_MATCHED|
|SUM_M|[10.953125, 29.4375, 41.8828125, 110.8828125, 1.703125, 0]|[-0.39149, -0.15893, -0.0895, -0.12691]|NOT_MATCHED|

Summary description: **124 bits** (five uint12 closure counts and one float64 mean, generic framing/seed excluded equally); REAL full plan: **2686 bits**, 178 selected sites and36 runs (uint16 count, each selected site uint4 pair body + uint4 pair body + uint7 clock). Summary values=[18, 35, 46, 127, 2, 4.944444444444445]. This is an explicit coding convention, conditional on common framing, not an optimized Kolmogorov/minimum-description-length claim.

## Census and aligned stemma

AS uses the supplied complete opening tree, including its root fork. At each fork, child groups independently keep each ancestor strip word with probabilityq or replace it with an exactly equal-length public word/run. Descendants edit inherited text. Fork symbols remain distinct; no mutation shifts a clock. Strip length counts the normalized alphabet including spaces; a strip boundary may split a public word. Each body's frame frontier is OPEN+1+W, after its deepest inherited strip. The two original frame modules remain literal shared objects; whole objects that do not fit are omitted. This join was declared before census. No Eye map, passage, offset, site, clock or lag table enters AS.

The871 structural null repacks complete shared frame phrases and all private word/run atoms, including inherited strip words, across fixed capacities. Runtime checks preserve the atom multiset and require changed inherited suffix positions; it destroys alignment as well as locality. It is a finite random packer, not a uniform-mixing claim.

Every setting has2048 accepted blocks,1024 per language and1024 per half. index%4<2 is selection; each half is balanced. This rotation partly separates Finnish books between halves, as871; it is not an iid within-book split. Select MAPW>=5% settings then smallest chi-square to the exposed28.9/46.7/66.1/172.2/86.4 target, lexical ties. If no setting qualifies, the minimum-chi diagnostic is marked unqualified. Rejection<=50% is eligible; price=-log2(acceptance). All rows retain rejection counts and book names.

|Setting|Selection MAPW/1024|Confirmation MAPW/1024|Rejection|Price bits|Confirmation literal tie means|p vs prose/null|
|---|---:|---:|---:|---:|---|---|
|AS_C1_W16_q5|13|14|16.7480%|0.26444|[46.38, 48.941, 105.383, 100.784, 92.806]|5.83653e-05/5.83653e-05|
|AS_C1_W16_q7|16|26|15.5812%|0.24436|[68.876, 69.228, 141.055, 128.668, 96.584]|1.26891e-08/1.26891e-08|
|AS_C1_W32_q5|0|0|18.4713%|0.29462|[45.024, 47.444, 99.879, 195.026, 149.436]|1/1|
|AS_C1_W32_q7|0|0|52.5816%|1.07648|[68.579, 69.211, 138.846, 252.697, 180.546]|1/1|
|AS_C1_W48_q5|0|0|22.5123%|0.36796|[45.695, 48.812, 99.917, 185.931, 300.365]|1/1|
|AS_C1_W48_q7|0|0|77.7464%|2.16789|[66.967, 67.793, 138.197, 243.467, 380.279]|1/1|
|AS_G3L_W16_q5|17|10|16.9842%|0.26854|[45.851, 49.077, 104.964, 101.15, 92.75]|0.000955241/0.000955241|
|AS_G3L_W16_q7|18|19|16.3740%|0.25798|[67.739, 71.309, 143.636, 130.82, 96.337]|1.75322e-06/1.75322e-06|
|AS_G3L_W32_q5|0|0|16.9505%|0.26796|[45.826, 47.412, 99.219, 193.179, 149.201]|1/1|
|AS_G3L_W32_q7|0|0|55.6518%|1.17305|[68.535, 68.6, 134.973, 248.458, 177.629]|1/1|
|AS_G3L_W48_q5|0|0|21.2308%|0.34430|[47.292, 48.941, 98.614, 184.429, 301.882]|1/1|
|AS_G3L_W48_q7|0|0|77.2747%|2.13763|[67.566, 69.526, 138.355, 244.183, 379.514]|1/1|

Selected settings: **{'C1': {'qualified': False, 'selection_chi': 62.85083571504732, 'setting': 'AS_C1_W16_q5'}, 'G3L': {'qualified': False, 'selection_chi': 64.32275390336368, 'setting': 'AS_G3L_W16_q5'}}**. Confirmation source flags={C1: False, G3L: False}.

## Controls, pilot and power

All nine specified runtime faults reach FAILED_CONTROL through the real final-label consumer; clean source/key/physical encoder/separate decoder/detector/null paths pass. [Controls](../results/aligned_ancestry_20261102/CONTROLS.json). Native plan closure is separately checked against Python union-find. The pilot has128 paired trials per anatomy cell and selected law/machine, with actual759 nulls for both machines.

Reachability=False; gate reason=No MAPW-qualified selection; qualified settings=[]; diagnostic counts={'C1__I_ARC': {'k': 89, 'n': 128, 'rate': 0.6953125}, 'G3L__I_ARC': {'k': 81, 'n': 128, 'rate': 0.6328125}}. Whole-rule plug-in power uses1000 shared trial-index resamples at the actual1024/512 sizes, including machine selection before null comparisons and the ordered anatomy/law rules. The already observed confirmation qualification is fixed, since it is not re-estimated in the main. This is conditional measured-rate power, not power against arbitrarily close alternatives. Anatomy forecast={'counts': {'ANATOMY_NOT_MATCHED': 1000}, 'expected': 'ANATOMY_NOT_MATCHED', 'lower95': 0.9963179161031344, 'n': 1000, 'power': 1.0}; law forecast={'counts': {'CANNOT_REACH': 1000}, 'expected': 'CANNOT_REACH', 'lower95': 0.9963179161031344, 'n': 1000, 'power': 1.0}; gate pass=True.

## Machine and anatomy results

Label: CANNOT_REACH
Anatomy: ANATOMY_NOT_MATCHED

|Cell|n|CMm5|LATE5|S2|bins|JOINT51|gap2|gap4|
|---|---:|---:|---:|---:|---|---:|---:|---:|
|BIN_M__I_ARC|512|13|80|53.0|[3.0, 9.0, 12.0, 25.0, 16.0]|0|18.684|13.959|
|C1__I_ARC|128|0|1|53.0|[4.0, 9.0, 18.5, 17.0, 17.0]|0|17.617|13.742|
|C1__I_ARC_NULL|128|0|0|17.0|[0.0, 1.0, 4.0, 8.0, 14.0]|0|15.039|12.672|
|C1__K0P|128|0|0|67.0|[24.0, 13.5, 15.0, 12.0, 18.0]|0|8.625|10.477|
|C1__K0P_NULL|128|0|0|29.0|[4.0, 3.0, 5.0, 8.0, 18.0]|0|12.898|12.984|
|G3L__I_ARC|128|1|0|51.0|[4.0, 9.0, 21.0, 15.0, 17.0]|0|19.109|13.594|
|G3L__I_ARC_NULL|128|0|0|16.0|[1.0, 1.0, 4.0, 7.0, 15.0]|0|15.477|12.719|
|G3L__K0P|128|1|0|62.0|[22.0, 12.0, 14.0, 11.0, 17.0]|0|9.133|10.414|
|G3L__K0P_NULL|128|0|0|28.0|[3.0, 3.0, 4.0, 8.0, 17.0]|0|13.047|12.891|
|PAIR_M__I_ARC|512|8|23|42.0|[3.0, 5.0, 9.0, 21.0, 16.0]|0|18.695|14.057|
|REAL__I_ARC|1024|40|283|75.0|[5.0, 13.0, 21.0, 33.0, 17.0]|4|18.909|13.950|
|RUN_M__I_ARC|512|15|38|51.0|[3.0, 8.0, 15.0, 21.0, 17.0]|0|18.961|13.803|
|SUM_M__I_ARC|512|2|12|41.0|[3.0, 5.0, 9.0, 19.0, 16.0]|0|19.020|13.854|


Anatomy half-rate tests: `{"REAL_rate":0.2763671875,"label":"ANATOMY_NOT_MATCHED","tests":{"BIN_M":{"S2_band":0.650390625,"losses":74,"matched":false,"n":512,"p":0.9610752966233219,"rate":0.15625,"ratio":0.5653710247349824,"seed":13005473799042663076,"wins":55},"PAIR_M":{"S2_band":0.4296875,"losses":16,"matched":false,"n":512,"p":4.271170476862093e-09,"rate":0.044921875,"ratio":0.1625441696113074,"seed":16908243453023624451,"wins":68},"RUN_M":{"S2_band":0.681640625,"losses":35,"matched":false,"n":512,"p":0.01772479743975955,"rate":0.07421875,"ratio":0.26855123674911663,"seed":2115701199984307379,"wins":56},"SUM_M":{"S2_band":0.392578125,"losses":11,"matched":false,"n":512,"p":1.5542609311973226e-10,"rate":0.0234375,"ratio":0.08480565371024736,"seed":8553269709256186199,"wins":64}}}`.

REAL versus875 two-sided Fisher check: `{"p":{"CMm5":0.8164559535031611,"LATE5":0.3785881267043202},"pass_":true}`. Both CMm5 and LATE5 must exceedp=.002.

|Machine cell|CMm5 own-null p|LATE5 own-null p|CMm5/LATE5 anchor p(two-sided)|
|---|---:|---:|---|
|C1__I_ARC|1.0|0.5|[0.017483022466796026, 1.0396891321294518e-15]|
|C1__K0P|1.0|1.0|[0.6087262726568625, 0.06391457631515815]|
|G3L__I_ARC|0.5|1.0|[0.07700561305866195, 2.6305623818285114e-17]|
|G3L__K0P|0.5|1.0|[1.0, 0.06391457631515815]|

K0P comparisons use871's fenced SB3L reference CMm5=9/1024, LATE5=28/1024, never875's unfenced0/2. The required K0P thresholds remain5/1024 and14/1024. I_ARC compares against this step's REAL. Nulls are selected per law by CMm5, then LATE5, then lexical machine, before null outcomes; an absent main null comparison is NA. All p values printed for descriptive comparisons retain their stated one/two-sided direction.

[FINAL.json](../results/aligned_ancestry_20261102/FINAL.json) gives every cell's pooled and language-split S2/raw bins/E8/Omega with two-sided placement/R/J/M/largest/passages/exact raw and merged closures/gaps2–12/CMm/CMm5/CM5F/LATE4/LATE5/JOINT51. Single-packet inclusive<=Eye and>=Eye shares are included for all reported Eye scalar/bin/gap targets. JOINT51 is gap2 in2..8, gap3 in3..15, gap4 in18..34, S2 in45..95 and LATE5. No closure or gap statistic alone earns a label or weight.

## Validation, limitations and close

Saved rows rebuild the source verdict tables, setting choices and all machine verdict tables once. Sixteen balanced blocks per source/structural-null and machine cell, plus every fresh CMm5 corner, pass the separately written occurrence-distance detector, BFS and oriented cycle recount. Every physical parent decodes with a separately written inverse-location decoder. Validation=PASS. These are independently implemented observers by one author with shared published definitions, not blind human review.

All of the strip law, W, q, tie target, matched-dose definition and this step's framing were designed with Eye facts and875 rows exposed. W32 deliberately echoes the lag32 boundary. ANCESTRY_JOINS, if obtained, would show that a site-free law can reach the exposed card; it would not establish that the eyes were authored this way. The planner alone applies any Heavy repetition/Unknown adjustment; this lane edits no shared weight or ledger.

The first plan pass was replaced before text generation after fixing BIN's shuffled feasibility-addition order; fresh128 planning seeds are used. Native acceleration replaced interrupted owned Python plan builders; neither interruption left a helper running. [REPAIRS](../results/aligned_ancestry_20261102/REPAIRS.json) preserves the distinction between value-affecting corrections and bookkeeping/performance repairs. Later value-affecting fixes, if any, are listed there with their fresh-draw namespaces.

Inputs are allowlisted and pinned in [REUSE](../results/aligned_ancestry_20261102/REUSE.json). No raw Eye input or private fixture/historical plaintext answer was read, hashed or searched. No game/saves/login/download/install/contact/external research post, unrelated-process inspection/intervention, system/power settings or event logs were accessed. Temporary/cache/bulk writes stay in this repository's ignored generated storage; lane1 public sources/vendor are read-only. Only task-owned files and the step878 pending handoff are delivered; shared ledger/map/README/AGENTS stay untouched.

Unbuilt follow-ups; none started:

1. Construct a feasibility-aware run proposal that reaches the declared per-bin dose without target-text or ciphertext selection, then repeat the matched-dose anatomy.
2. Split inherited-strip retention from exact-length public replacements on untouched books, using an independently specified strip-width prior.
3. Test ancestry-generated alignment with a causal machine whose state reconvergence can transmit late literal ties without supplied return sites.
4. Replace the exposed opening frontier with an independently generated document tree and measure transport to the same frozen cards.

[Reproduction](../results/aligned_ancestry_20261102/REPRODUCE.md); ignored bulk is authenticated by GENERATED_MANIFEST.json.

Table convention: S2 and raw bins are medians, gap2/4 are means, and event columns are packet counts. The124-bit and2686-bit plan descriptions both exclude the common supplied SB3L map, openings and lead-ins; they code only the return intervention.
Charged awake at report construction: 3076.893 seconds, within12600. Every completed bounded stage passes [STAGE_BUDGET](../results/aligned_ancestry_20261102/STAGE_BUDGET.json). Exact closure counts use the pinned simple cycles of at most eight edges; this is the published metric definition, not a saturation cap. Detector storage grows until all windows fit.
