# K0 short-arc bridge — step870, lane1

No readable unknown Eye text appeared or was sought. The first-match label is **BRIDGE_MIXED**. This is a synthetic conditional model study; no unknown-key recovery or Eye fit was run. Family weights remain for planner review.

The small unbroken support helps, but does not reach the reference rate. K0Q F1L/FSL have LATE5 **47/58 of1024**, versus K0P **9/26** (paired p=3.4869e-8 /0.000313974). Their CMm5 counts are **18/9**, versus K0P **6/12** (above-parent p=0.0113279 /0.808345). I_ARC has **306 LATE5 and52 CMm5**. Selection chooses F1L by CMm5. It reaches only15.36% of I_ARC's LATE5 rate and34.62% of its CMm5 rate, below both requested halves. Its own-null LATE5 comparison passes (matched512:24 primary events versus3 null events; p=2.46167e-5).

K0_CANNOT also fails its frozen rule: the conservative quarter-rate p values are0.00958258 and0.122652, above0.002. The bridge witness does exist: K0Q+FIFO3+IRREG on FSL has182 LATE5, above half of I_ARC's306. TEXT_ONLY fails because fixed-reader/no-delay K0Q SB3L has only7. Thus **BRIDGE_MIXED** moves no family weight. All24 bridge cells and the anchor are built; no cell is NOT_BUILT or imputed as zero.

Most late matches come from the **FIFO3 × IRREG combination**. With IRREG and FIFO3, F1L/FSL/SB3L give124/182/276 LATE5 (CMm5=10/10/45). Without FIFO3 the same IRREG cells give38/7/0; FIFO3 with K0Q's fixed reader gives13/17/0. The averaged delay×reader interaction is+19.12 percentage points on LATE5. SB3L helps within that combined machine, but SB3L alone does not explain the result. The SUPPORT main effect is only+0.724 percentage points, with no CMm5 main-effect gain. These are descriptions of the frozen factors; the reader factor combines bank, frame and naming.

Gap2 increases by3.211 for SUPPORT and5.584 for FIFO3; the pooled reader main effect is+0.398 (descriptive p=0.115). Gap4 increases by2.541 for SUPPORT and4.818 for FIFO3, and drops5.377 for IRREG. Delay×reader interactions are−12.045 on gap2 and−6.296 on gap4, so main effects alone hide substantial dependence. Text main effects on these two gaps are small. No cell's pooled mean gap2/3/4 lies inside the requested region. Individual region-plus-LATE5 trials occur: one each in K0Q F1L/FSL and two in I_ARC; every cell's full joint fractions and exact binomial intervals are retained below.

Start **2026-11-02T01:15:49+00:00**; four-hour awake cap, UTC elapsed charged as awake. Two numerical slots, each serial with one-thread libraries; key children run while their controller waits. Final stage=main; all main event counts below are labelled by that stage.

## Conditional frame and law check

K0Q follows the single S-cycle from literal site0 through its14th F site and conditions only on P lying in those14 F sites. Cycles closing early are rejected; the sampler does not restart on a different cycle. WN is the first13 N sites in canonical cycle order. This root convention was fixed before bridge outcomes. The integer-count sampler, exact normalizer and proof are in [THEORY.md](../results/k0_arc_bridge_20261102/THEORY.md).

English A27: condition probability=6.55839053364e-10, price=30.505939136 bits. Finnish A30: probability=1.15494310604e-15, price=49.621099639 bits. Prices are exact for the stated uniform-shuffle prior, not the finite deterministic PRNG seed image and not recovered key bits. Language balance is imposed separately after within-language conditioning.

All128/128 full-size keys built; cap hits=0; proposal acceptance=0.02163342. Separate decoder: 131456 characters, exact round trips, zero adjacent doubles and zero guard firings. WF14/WN13; physical prefix span min/median/max=13/13/44 edges. No missing or capped key is converted to zero.

Main K0Q geometry:1024 unique frames, WF14/WN13 throughout, physical prefix span13/13/52 edges (min/median/max), proposal acceptance0.02051464, maximum1061 attempts for one letter, and zero100000-cap hits. On every Q-admitted frame, K0P's earliest-site padding also yields exactly the same14-site support. K0Q is therefore K0P conditioned on the frame event; this SUPPORT comparison includes a frame-prior change, rather than a support-shape intervention holding the frame fixed.

The sampler agrees with exhaustive permutation counts at N5 and N7. Scaled direct rejection checks at N23 and N41 compare acceptance and five frame marginals against independent constructive draws; SAMPLER_VALIDATION.json preserves all rates and p values. Rejection at N41 is time-bounded; its beta interval is a descriptive fixed-sample approximation after that bounded run, not a claim of exact sequential coverage.

## Dose from historical866 rows

Descriptive only; no dose result gates or selects this study. DOSE.json reports every realized WF cardinality, canonical circular span and physical cycle count with Clopper-Pearson95% intervals. The following display buckets are post hoc, chosen only to compress that full table. Counts are LATE5/CMm5.

|Axis|stratum|text|n|LATE5|CMm5|
|---|---|---|---:|---:|---:|
|WF|14–17|K0P_F1L|1018|16|13|
|WF|14–17|K0P_FSL|1018|23|16|
|WF|18–21|K0P_F1L|2043|24|9|
|WF|18–21|K0P_FSL|2043|57|6|
|WF|22–26|K0P_F1L|1035|14|4|
|WF|22–26|K0P_FSL|1035|15|3|
|cycles|1–2|K0P_F1L|980|10|6|
|cycles|1–2|K0P_FSL|980|15|9|
|cycles|3|K0P_F1L|1113|9|9|
|cycles|3|K0P_FSL|1113|27|4|
|cycles|≥4|K0P_F1L|2003|35|11|
|cycles|≥4|K0P_FSL|2003|53|12|
|span|40–49|K0P_F1L|1464|14|9|
|span|40–49|K0P_FSL|1464|28|7|
|span|≤39|K0P_F1L|810|8|6|
|span|≤39|K0P_FSL|810|22|7|
|span|≥50|K0P_F1L|1822|32|11|
|span|≥50|K0P_FSL|1822|45|11|

## Cells, controls and power

Twenty-four cells cross SUPPORT(K0P/K0Q), DELAY(0/FIFO3), READER(fixed/IRREG) and TEXT(F1L/FSL/SB3L), plus I_ARC. K0P_D0_FIXED_F1L and K0P_D0_FIXED_FSL are the866 anchors. Fixed readers retain the original per-letter rejection. IRREG uses the actual740 independent no-neighbour bank, +1 frame and pending-queue naming, and rejects unless the whole reader bank maps outside itself. Its independent F superset is sampled before text/outcomes. K0P and K0Q supports then coincide. FIFO3 keeps the existing K0 virtual bank guard, which may fire; no extra guard is added. Reader-factor effects therefore combine bank, frame and naming changes; they do not isolate naming alone.

Eight balanced packets per cell and matched null traversed source, key, encoder, separate decoder, detector, merged reducer, row, actual finalizer and report. All requested faulty consumers reach FAILED_CONTROL for their intended cause. The new native uncapped closure counter agrees with independent784 detection plus uncapped Python DFS. All eight label branches were exercised. New sampler/decoder/orchestration share an author; no blind-author claim is made.

Pilot128 per cell and anchor,64 per K0-side own null, balanced by language. Whole-rule conditional power: {"K0_CANNOT":{"exact95":[0.997217360165341,0.9999873411761314],"labels":{"BRIDGE_MIXED":1,"K0_CANNOT":1999},"passes":true,"power":0.9995,"replicates":2000},"K0_JOINS":{"exact95":[0.998157260206594,1.0],"labels":{"K0_JOINS":2000},"passes":true,"power":1.0,"replicates":2000}}. Planned main1024, selected own-null512 each. Forecast=2801.3s; cuts=[]. Alternative definitions and pilot uncertainty are explicit in POWER.json; these are plug-in powers, not guarantees at arbitrary effect sizes or threshold boundaries.

Both own-text candidates are selected by CMm5, then LATE5, tie F1L. Selection comparisons use paired one-sided exact p<.002. Quarter-rate claims use a conservative simultaneous Clopper-Pearson test at alpha.002, valid regardless of pairing; half-rate requirements are the requested raw-rate conditions. The complete first-match label order is in decision870.py. Best-other selection excludes the two own-text K0-side candidates, includes the anchor, and uses the same count ordering with fixed listed-order ties.

## Main results

|Cell|n|S2|raw bins1–5|E8|Omega|placement|R|J|M|largest|passages|raw closures|merged closures|CMm|CMm5|CM5F|LATE4|LATE5|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|K0P_D0_FIXED_F1L|1024|45|6.0,9.0,11.0,15.0,18.0|0.377568|0.458716|0.969727|383|112|11|10|16|27|7|29|6|2|54|9|
|K0P_D0_FIXED_FSL|1024|51|6.0,11.0,13.0,17.0,18.0|0.376836|0.446106|0.942383|383.5|112.5|11|8|16|27|7|36|12|1|94|26|
|K0P_D0_FIXED_SB3L|1024|70|14.0,15.0,17.0,20.0,17.0|0.442948|0.45283|0.980469|413|114|12|11|18|38|7|0|0|0|131|1|
|K0P_D0_IRREG_F1L|1024|125|8.0,22.0,32.0,58.0,23.0|0.258171|0.397205|0.650391|385|112|11|10|16|27|7|9|0|0|228|38|
|K0P_D0_IRREG_FSL|1024|146|9.0,27.0,36.0,69.0,22.0|0.261905|0.396474|0.670898|381|112|11|10|16|29|7|0|0|0|93|7|
|K0P_D0_IRREG_SB3L|1024|173|19.0,30.0,40.0,80.0,22.0|0.29298|0.403274|0.683594|414|113|13|13|19|38|7|0|0|0|74|0|
|K0P_D3_FIXED_F1L|1024|54|10.0,12.0,12.0,16.0,18.0|0.45|0.448204|0.920898|366|112|11|5|15|20|7|20|12|0|60|4|
|K0P_D3_FIXED_FSL|1024|61|11.0,15.0,14.0,17.0,18.0|0.47196|0.446755|0.884766|369.5|112|12|5|15|20|7|22|12|2|88|13|
|K0P_D3_FIXED_SB3L|1024|84|21.0,19.0,18.0,21.0,18.0|0.5|0.448718|0.90332|395|115|12|6|17|27|7|0|0|0|138|0|
|K0P_D3_IRREG_F1L|1024|57|3.0,7.0,16.0,28.0,19.0|0.2|0.405601|0.573242|314.5|107|8|4|12|16|7|23|10|7|489|124|
|K0P_D3_IRREG_FSL|1024|73.5|3.0,8.0,24.0,36.0,18.0|0.171053|0.403226|0.5625|314.5|107|8|4|12|19|7|21|10|2|448|182|
|K0P_D3_IRREG_SB3L|1024|83|4.0,13.0,24.0,39.0,19.0|0.227498|0.401575|0.538086|378|114|11|5|15|23|7|115|45|10|510|276|
|K0Q_D0_FIXED_F1L|1024|92|8.0,16.0,23.0,41.0,28.0|0.282051|0.338464|0.376953|386|113|12|7|16|24|7|54|18|1|385|47|
|K0Q_D0_FIXED_FSL|1024|109|8.0,20.0,27.0,49.0,27.0|0.273891|0.343339|0.367188|390|113|12|8|16|25.5|7|27|9|0|300|58|
|K0Q_D0_FIXED_SB3L|1024|129|16.0,23.0,31.0,56.0,27.0|0.318383|0.341625|0.365234|414|114|13|12|19|32|8|0|0|0|262|7|
|K0Q_D0_IRREG_F1L|1024|125|8.0,22.0,32.0,58.0,23.0|0.258171|0.397205|0.650391|385|112|11|10|16|27|7|9|0|0|228|38|
|K0Q_D0_IRREG_FSL|1024|146|9.0,27.0,36.0,69.0,22.0|0.261905|0.396474|0.670898|381|112|11|10|16|29|7|0|0|0|93|7|
|K0Q_D0_IRREG_SB3L|1024|173|19.0,30.0,40.0,80.0,22.0|0.29298|0.403274|0.683594|414|113|13|13|19|38|7|0|0|0|74|0|
|K0Q_D3_FIXED_F1L|1024|101|11.0,18.0,24.0,43.0,28.0|0.309091|0.369223|0.365234|368|112|11|5|14|19|7|16|8|1|365|13|
|K0Q_D3_FIXED_FSL|1024|117|12.0,22.0,28.0,50.0,28.0|0.311185|0.368862|0.371094|369.5|112|11|5|15|20|7|11|6|1|296|17|
|K0Q_D3_FIXED_SB3L|1024|143|22.0,25.0,32.0,58.0,27.0|0.357694|0.37053|0.367188|398|115|12|7|17|26|7|0|0|0|211|0|
|K0Q_D3_IRREG_F1L|1024|57|3.0,7.0,16.0,28.0,19.0|0.2|0.405601|0.573242|314.5|107|8|4|12|16|7|23|10|7|489|124|
|K0Q_D3_IRREG_FSL|1024|73.5|3.0,8.0,24.0,36.0,18.0|0.171053|0.403226|0.5625|314.5|107|8|4|12|19|7|21|10|2|448|182|
|K0Q_D3_IRREG_SB3L|1024|83|4.0,13.0,24.0,39.0,19.0|0.227498|0.401575|0.538086|378|114|11|5|15|23|7|115|45|10|510|276|
|I_ARC|1024|74|4.0,13.0,21.0,33.0,16.0|0.248457|0.400758|0.546875|373|114|11|5|15|22|7|125|52|8|498|306|
|K0Q_D0_FIXED_F1L_NULL|512|29|2.0,3.0,6.0,15.0,21.0|0.207547|0.407275|0.587891|400|116|12|10|19|41.5|7|0|0|0|42|3|
|I_ARC_NULL|512|21|1.0,1.0,4.0,10.0,15.0|0.166667|0.425285|0.681641|393.5|118|11|7|18|43|7|0|0|0|3|0|

Counts, exact95% event intervals, English/Finnish splits, full corner histograms and Eye midranks, every gap2–12 distribution, all scalar summaries, gap-region fractions alone and jointly with LATE5, are preserved in the full generated table with its committed hash pointer. M is merged windows; raw closures are uncapped. Largest≤5 is separate from the number of size5 components. The reported Omega placement is two-sided with half-weight ties.

K0-side comparisons (first above second; quarter test is first below quarter of I_ARC):

|Comparison|CMm5 p above / reverse|LATE5 p above / reverse|
|---|---:|---:|
|K0Q_D0_FIXED_F1L:K0P_D0_FIXED_F1L|0.0113279 / 0.996695|3.48691e-08 / 1|
|K0Q_D0_FIXED_F1L:I_ARC|0.99999 / 2.92477e-05|1 / 3.16e-51|
|K0Q_D0_FIXED_F1L:K0Q_D0_FIXED_F1L_NULL|0.0625 / 1|2.46167e-05 / 0.999997|
|K0Q_D0_FIXED_F1L:quarter_I_ARC|—|0.00958258|
|K0Q_D0_FIXED_FSL:K0P_D0_FIXED_FSL|0.808345 / 0.331812|0.000313974 / 0.999867|
|K0Q_D0_FIXED_FSL:I_ARC|1 / 4.5262e-09|1 / 1.0899e-46|
|K0Q_D0_FIXED_FSL:quarter_I_ARC|—|0.122652|
|I_ARC:I_ARC_NULL|2.98023e-08 / 1|1.79366e-43 / 1|

Anchor agreement with866: `{"I_ARC":{"CMm5":{"current":[52,1024],"historical":[195,4096],"two_sided_fisher_p":0.6835113537551475},"LATE5":{"current":[306,1024],"historical":[1192,4096],"two_sided_fisher_p":0.6179027836743112}},"K0P_D0_FIXED_F1L":{"CMm5":{"current":[6,1024],"historical":[26,4096],"two_sided_fisher_p":1.0},"LATE5":{"current":[9,1024],"historical":[54,4096],"two_sided_fisher_p":0.3404759756748216}},"K0P_D0_FIXED_FSL":{"CMm5":{"current":[12,1024],"historical":[25,4096],"two_sided_fisher_p":0.06431377056248841},"LATE5":{"current":[26,1024],"historical":[95,4096],"two_sided_fisher_p":0.6468281638850877}}}`. These are two-sided Fisher comparisons of fresh versus historical rates, not paired tests.

## English and Finnish splits

|Cell|EN n / CMm5 / LATE5|FI n / CMm5 / LATE5|Omega placement EN / FI|
|---|---:|---:|---:|
|I_ARC|512 / 22 / 150|512 / 30 / 156|0.646484 / 0.447266|
|I_ARC_NULL|256 / 0 / 0|256 / 0 / 0|0.8125 / 0.550781|
|K0P_D0_FIXED_F1L|512 / 3 / 7|512 / 3 / 2|0.947266 / 0.992188|
|K0P_D0_FIXED_FSL|512 / 10 / 15|512 / 2 / 11|0.939453 / 0.945312|
|K0P_D0_FIXED_SB3L|512 / 0 / 0|512 / 0 / 1|0.980469 / 0.980469|
|K0P_D0_IRREG_F1L|512 / 0 / 19|512 / 0 / 19|0.681641 / 0.619141|
|K0P_D0_IRREG_FSL|512 / 0 / 5|512 / 0 / 2|0.724609 / 0.617188|
|K0P_D0_IRREG_SB3L|512 / 0 / 0|512 / 0 / 0|0.679688 / 0.6875|
|K0P_D3_FIXED_F1L|512 / 7 / 3|512 / 5 / 1|0.917969 / 0.923828|
|K0P_D3_FIXED_FSL|512 / 7 / 7|512 / 5 / 6|0.875 / 0.894531|
|K0P_D3_FIXED_SB3L|512 / 0 / 0|512 / 0 / 0|0.904297 / 0.902344|
|K0P_D3_IRREG_F1L|512 / 5 / 68|512 / 5 / 56|0.648438 / 0.498047|
|K0P_D3_IRREG_FSL|512 / 3 / 88|512 / 7 / 94|0.613281 / 0.511719|
|K0P_D3_IRREG_SB3L|512 / 20 / 141|512 / 25 / 135|0.607422 / 0.46875|
|K0Q_D0_FIXED_F1L|512 / 14 / 21|512 / 4 / 26|0.371094 / 0.382812|
|K0Q_D0_FIXED_F1L_NULL|256 / 0 / 3|256 / 0 / 0|0.589844 / 0.585938|
|K0Q_D0_FIXED_FSL|512 / 6 / 32|512 / 3 / 26|0.345703 / 0.388672|
|K0Q_D0_FIXED_SB3L|512 / 0 / 5|512 / 0 / 2|0.378906 / 0.351562|
|K0Q_D0_IRREG_F1L|512 / 0 / 19|512 / 0 / 19|0.681641 / 0.619141|
|K0Q_D0_IRREG_FSL|512 / 0 / 5|512 / 0 / 2|0.724609 / 0.617188|
|K0Q_D0_IRREG_SB3L|512 / 0 / 0|512 / 0 / 0|0.679688 / 0.6875|
|K0Q_D3_FIXED_F1L|512 / 6 / 5|512 / 2 / 8|0.392578 / 0.337891|
|K0Q_D3_FIXED_FSL|512 / 4 / 11|512 / 2 / 6|0.380859 / 0.361328|
|K0Q_D3_FIXED_SB3L|512 / 0 / 0|512 / 0 / 0|0.400391 / 0.333984|
|K0Q_D3_IRREG_F1L|512 / 5 / 68|512 / 5 / 56|0.648438 / 0.498047|
|K0Q_D3_IRREG_FSL|512 / 3 / 88|512 / 7 / 94|0.613281 / 0.511719|
|K0Q_D3_IRREG_SB3L|512 / 20 / 141|512 / 25 / 135|0.607422 / 0.46875|

All scalar, raw-bin, event-interval, gap and region summaries for each language are in [MAIN_COMPACT.json](../results/k0_arc_bridge_20261102/MAIN_COMPACT.json). The full table pointer and exact comparisons are in [MAIN_TABLES.json](../results/k0_arc_bridge_20261102/MAIN_TABLES.json).

The ten critical scientific code files match the before-main freeze exactly; [FREEZE_AUDIT.json](../results/k0_arc_bridge_20261102/FREEZE_AUDIT.json) records that check. Later changes are report, receipt and administrative work.

## Factor contrasts and gap region

Main effects and all two-way interactions are paired trial-level averages across the other factors. Binary effects are rate differences; gap effects are count differences. Their t intervals/p values are descriptive, with no multiplicity-based discovery claim. SUPPORT includes the specified frame-prior conditioning, and READER includes the specified frame replacement.

|Contrast|Endpoint|Effect|95% interval|descriptive p|
|---|---|---:|---|---:|
|main 0: K0Q minus K0P|LATE5|0.00724284|0.00483427, 0.00965141|4.91331e-09|
|main 0: K0Q minus K0P|CMm5|-8.13802e-05|-0.0015716, 0.00140884|0.914683|
|main 0: K0Q minus K0P|gap2|3.2111|2.84998, 3.57222|6.94014e-60|
|main 0: K0Q minus K0P|gap4|2.54134|2.22971, 2.85297|1.31073e-51|
|main 1: 3 minus 0|LATE5|0.0791829|0.0717122, 0.0866537|2.08364e-80|
|main 1: 3 minus 0|CMm5|0.0100098|0.00715072, 0.0128688|1.1124e-11|
|main 1: 3 minus 0|gap2|5.58447|5.23906, 5.92989|2.35823e-154|
|main 1: 3 minus 0|gap4|4.81787|4.56194, 5.07381|1.77858e-190|
|main 2: IRREG minus FIXED|LATE5|0.0861816|0.0787154, 0.0936478|2.18878e-92|
|main 2: IRREG minus FIXED|CMm5|0.00382487|0.000823747, 0.00682599|0.0125435|
|main 2: IRREG minus FIXED|gap2|0.398275|-0.0970194, 0.893569|0.114896|
|main 2: IRREG minus FIXED|gap4|-5.37728|-5.78426, -4.9703|2.51704e-114|
|main 3: FSL minus F1L|LATE5|0.0115967|0.00254618, 0.0206472|0.0120782|
|main 3: FSL minus F1L|CMm5|-0.000610352|-0.00366982, 0.00244912|0.695533|
|main 3: FSL minus F1L|gap2|0.151611|-0.14729, 0.450512|0.319812|
|main 3: FSL minus F1L|gap4|-0.126221|-0.35951, 0.107068|0.288626|
|main 3: SB3L minus F1L|LATE5|0.0198975|0.0105508, 0.0292441|3.20056e-05|
|main 3: SB3L minus F1L|CMm5|0.00317383|-0.000685565, 0.00703322|0.106898|
|main 3: SB3L minus F1L|gap2|-0.0065918|-0.30385, 0.290667|0.9653|
|main 3: SB3L minus F1L|gap4|0.0413818|-0.207904, 0.290668|0.744686|
|interaction 0,1: K0Q x 3|LATE5|-0.0102539|-0.0143848, -0.00612303|1.28653e-06|
|interaction 0,1: K0Q x 3|CMm5|-0.00309245|-0.00599739, -0.000187503|0.0369595|
|interaction 0,1: K0Q x 3|gap2|-1.78939|-2.15932, -1.41945|1.54591e-20|
|interaction 0,1: K0Q x 3|gap4|-2.20736|-2.51169, -1.90302|4.50445e-42|
|interaction 0,2: K0Q x IRREG|LATE5|-0.0144857|-0.0193028, -0.00966854|4.91331e-09|
|interaction 0,2: K0Q x IRREG|CMm5|0.00016276|-0.00281768, 0.0031432|0.914683|
|interaction 0,2: K0Q x IRREG|gap2|-6.4222|-7.14444, -5.69996|6.94014e-60|
|interaction 0,2: K0Q x IRREG|gap4|-5.08268|-5.70594, -4.45943|1.31073e-51|
|interaction 0,3: K0Q x FSL|LATE5|-0.00268555|-0.00944501, 0.00407391|0.435795|
|interaction 0,3: K0Q x FSL|CMm5|-0.00415039|-0.00861382, 0.000313037|0.0683434|
|interaction 0,3: K0Q x FSL|gap2|-0.154297|-0.558913, 0.250319|0.454451|
|interaction 0,3: K0Q x FSL|gap4|-0.128418|-0.474966, 0.21813|0.467299|
|interaction 0,3: K0Q x SB3L|LATE5|-0.0100098|-0.0143331, -0.00568646|6.19809e-06|
|interaction 0,3: K0Q x SB3L|CMm5|-0.00195312|-0.0052717, 0.00136545|0.248406|
|interaction 0,3: K0Q x SB3L|gap2|-0.183594|-0.574561, 0.207374|0.357024|
|interaction 0,3: K0Q x SB3L|gap4|-0.27124|-0.632589, 0.0901081|0.14107|
|interaction 1,2: 3 x IRREG|LATE5|0.191243|0.176301, 0.206186|8.12648e-109|
|interaction 1,2: 3 x IRREG|CMm5|0.0222982|0.0165405, 0.0280558|6.70045e-14|
|interaction 1,2: 3 x IRREG|gap2|-12.0446|-12.7428, -11.3464|3.88353e-169|
|interaction 1,2: 3 x IRREG|gap4|-6.2959|-6.8106, -5.7812|2.40413e-101|
|interaction 1,3: 3 x FSL|LATE5|0.0397949|0.0223212, 0.0572687|8.73749e-06|
|interaction 1,3: 3 x FSL|CMm5|0.000244141|-0.00579968, 0.00628796|0.936836|
|interaction 1,3: 3 x FSL|gap2|0.0131836|-0.461186, 0.487553|0.956519|
|interaction 1,3: 3 x FSL|gap4|-0.143066|-0.529117, 0.242985|0.467268|
|interaction 1,3: 3 x SB3L|LATE5|0.100342|0.0822164, 0.118467|4.30719e-26|
|interaction 1,3: 3 x SB3L|CMm5|0.0180664|0.0104177, 0.0257151|4.03111e-06|
|interaction 1,3: 3 x SB3L|gap2|0.0527344|-0.432288, 0.537757|0.831096|
|interaction 1,3: 3 x SB3L|gap4|0.189209|-0.197133, 0.575551|0.336769|
|interaction 2,3: IRREG x FSL|LATE5|0.00317383|-0.0147271, 0.0210748|0.727978|
|interaction 2,3: IRREG x FSL|CMm5|0.0012207|-0.00489823, 0.00733964|0.695533|
|interaction 2,3: IRREG x FSL|gap2|-0.293457|-0.896411, 0.309497|0.339782|
|interaction 2,3: IRREG x FSL|gap4|0.249512|-0.237507, 0.736531|0.314977|
|interaction 2,3: IRREG x SB3L|LATE5|0.0715332|0.0529996, 0.0900668|8.08832e-14|
|interaction 2,3: IRREG x SB3L|CMm5|0.027832|0.0200544, 0.0356097|3.9818e-12|
|interaction 2,3: IRREG x SB3L|gap2|-0.265137|-0.861663, 0.33139|0.383319|
|interaction 2,3: IRREG x SB3L|gap4|0.0900879|-0.411027, 0.591203|0.724334|

Gap region means per trial: gap2 in2..8, gap3 in3..15 and gap4 in18..34; all three must hold jointly.

|Cell|region / n|region and LATE5|
|---|---:|---:|
|K0P_D0_FIXED_F1L|39/1024|0|
|K0P_D0_FIXED_FSL|42/1024|0|
|K0P_D0_FIXED_SB3L|40/1024|0|
|K0P_D0_IRREG_F1L|23/1024|2|
|K0P_D0_IRREG_FSL|19/1024|0|
|K0P_D0_IRREG_SB3L|17/1024|0|
|K0P_D3_FIXED_F1L|6/1024|0|
|K0P_D3_FIXED_FSL|6/1024|1|
|K0P_D3_FIXED_SB3L|10/1024|0|
|K0P_D3_IRREG_F1L|5/1024|0|
|K0P_D3_IRREG_FSL|7/1024|1|
|K0P_D3_IRREG_SB3L|7/1024|1|
|K0Q_D0_FIXED_F1L|33/1024|1|
|K0Q_D0_FIXED_FSL|25/1024|1|
|K0Q_D0_FIXED_SB3L|38/1024|0|
|K0Q_D0_IRREG_F1L|23/1024|2|
|K0Q_D0_IRREG_FSL|19/1024|0|
|K0Q_D0_IRREG_SB3L|17/1024|0|
|K0Q_D3_FIXED_F1L|8/1024|0|
|K0Q_D3_FIXED_FSL|7/1024|0|
|K0Q_D3_FIXED_SB3L|5/1024|0|
|K0Q_D3_IRREG_F1L|5/1024|0|
|K0Q_D3_IRREG_FSL|7/1024|1|
|K0Q_D3_IRREG_SB3L|7/1024|1|
|I_ARC|12/1024|2|
|K0Q_D0_FIXED_F1L_NULL|15/512|0|
|I_ARC_NULL|14/512|0|

## Scope, repairs and closeout

The bridge was designed after seeing866. The map/sites, sources,14/13 support sizes, target bins, gap region and detector floors were already exposed. Root convention, toy scaling, reader adaptation, ratio test, selection/ties, seeds, sample sizes, power alternatives and labels were fixed before the credited main run. Dose display buckets, the guard census, the conditional-K0P identity observation and narrative factor interpretation are post hoc; factor contrasts were specified before main. No main outcome changes a rule or allocation.

Initial inherited imports opened committed eye_map_source/INPUT.json for prefix lengths, outside this task’s four-receipt list. No raw Eye data was read or hashed. That input-scope deviation is retained in REPAIRS.json. The corrected adapter reconstructs the exact frozen prefix law from an allowed866 historical synthetic source, supplies it in memory, and blocks the inherited receipt lookup before research imports. Initial rehearsal and pilot are uncredited; fresh rehearsal870030000 and pilot870110000 precede the main run. Separate bookkeeping repairs restored pickle transport and source-provenance fields, moved atomic receipt staging into generated/tmp, and corrected a final checkpoint keyword after all outputs had been written. A raw closure value cap was corrected before fresh draws; every capped rehearsal is preserved and uncredited.

The answer stays conditional on the published map and sites being plaintext equalities. There is no Eye cipher identification, recovery-gate credit, automatic weight edit, recovered key-bit claim or actual-input authorization. AGENTS.md and historical scientific bytes are unchanged. Task/temp/cache/bulk writes are repository-local. No game/login/install/contact/external research post, other-process intervention, power/settings change or power/event-log audit occurred.

Separately recounted16 balanced blocks per cell and every fresh K0Q CMm5 corner, including selected nulls; rows rebuild the verdict tables identically. Both main validation receipts pass: independently recounted257 English and248 Finnish packets; all selected null checks also pass. REBUILD.json records canonical equality after rebuilding every verdict table from serialized rows.

Housekeeping is complete: pending867,869 and the concurrent872 handoff were folded administratively without regrading their science. The five-sentence daily summary is updated; the research-map build and all11 tests pass. The staged artifact check passes. [DELIVERY_CHECKS.json](../results/k0_arc_bridge_20261102/DELIVERY_CHECKS.json) records closeout, and [REPAIRS.json](../results/k0_arc_bridge_20261102/REPAIRS.json) retains the initial scope deviation, fresh-draw corrections and delivery-only fixes. All owned numerical workers have exited.

Unbuilt follow-ups; none started:

1. Isolate the independent bank, +1 frame and rotating naming into separate factors, using fresh synthetic sources and the same detector.

2. Derive source-conditioned return predictions from accepted eight-swap tapes, including the original guard’s active FIFO3 cases.

3. Replicate the frozen bridge on untouched public books and opening roots.

4. Quantify the finite TC109 seed-image conditional prior separately from the uniform-shuffle frame law.

NEXT: Isolate the independent bank, +1 frame and rotating naming on fresh synthetic plants under the frozen bridge detector.
