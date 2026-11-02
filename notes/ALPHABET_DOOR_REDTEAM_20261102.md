# Alphabet door red team — step 886, lane 3

No readable unknown text appeared or was sought. **Part A: REBUILD_AGREES. Part B: K_ENTERS.** The smaller-alphabet W escape survives the independent rebuild, and the K tape enters the same short-range door at its own cheaper legality price. Both AW delays and both AK delays pass on both texts. This is a synthetic generator result, not an Eye plaintext, key, cipher-origin claim or recovery-gate credit.

**The door trades much of the gap 2 and gap 4 mismatch for a gap 9 mismatch.** W means gap 9=8.39–8.66 and K=8.32–8.73 against the committed Eye count 18; REF is 11.39–11.51. The full 11-gap mean-distance sum improves from 26.84/27.17 in REF to 19.95–21.52 in the smaller-alphabet cells, but gap 9 alone contributes 9.83–11.25 of that sum. Short-gap statistics alone move no score.

Start **2026-11-02T07:14:48.441538+00:00**; deadline 10:44:48.441538 UTC. Main wall **407.928s**, sum of the two worker elapsed times **784.275s**, both <45 min. At most two numerical workers, each single-threaded. No startup stalls, installation or downloads. [CLOCK](../results/alphabet_door_redteam_20261102/CLOCK.jsonl) records checks before/after stages; all UTC is charged awake.

Protocol and the prose codec were written before opening the named 882 implementation files. One author subsequently read those files and keys, so this is **not blind independent authorship**. The initial prose assumed a different symbol serialization order; source inspection resolved it to EN `ABCDEFGHIJKLMNOPQRSTUVWXYZ ` and FI `ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ` before the comparison. No 882 defect was found, and no 882 number needs correction. [Protocol](../results/alphabet_door_redteam_20261102/PROTOCOL.md), [access disclosure](../results/alphabet_door_redteam_20261102/READ_ACCESS.md), [read log](../results/alphabet_door_redteam_20261102/READS.jsonl), [repairs](../results/alphabet_door_redteam_20261102/REPAIRS.json).

The saved check covers 128 keys per cell/text, including REF: **768 packets/788,736 characters**, byte-identical in the prose and native encoders. Fold comparison covers 128 parent draws per text, balanced by language (256 packets). The action sampler independently matches every action and rejection count on 128 saved keys; observer881 matches all requested saved scalar/event values on 1536 parent/null packets. The only observer-helper extension is uncapped all-nine-body closures, as 882's final path already uses; a nine-body-ring final-path fault catches an eight-body cutoff. [Byte check](../results/alphabet_door_redteam_20261102/BYTE_COMPARISON.json), [sampler replay](../results/alphabet_door_redteam_20261102/ACTION_SAMPLER_REPLAY.json), [observer replay](../results/alphabet_door_redteam_20261102/OBSERVER_SAVED_REPLAY.json).

## Fixed law, controls and pilot

English folds J→I,Q→K,X→S,Z→S (A23); Finnish folds B→P,C→K,F→V,Q→K,W→V,X→S,Z→S,Å→O (A22). Fold after source construction and before encryption, identically for every packet. No folded no 24 rejection is rerun. The frozen cyclic gap laws are A22:1×2,6×3,12×4,3×5; A23:2×2,5×3,16×4. Each sums 83; order and phase are uniform. Mode 0, original K0P eight-swap proposal/support, +1 frame. G03/G33 use delays 0/3 and SUM of the last 3 earlier letters+1, with zero missing history. REF is natural W A27/A30 at G33.

W requires S[R] and every U[a][R] disjoint R. K requires U[a][R] to omit R[a]; its guard is live and redirects a selected collision to the first nonbank site without changing the action tape. AW03/AW33 share each W tape, and AK03/AK33 share each K tape. The independent natural-bank DP samples a uniform independent subset of the labeled 83-cycle then a uniform cyclic name. Deck naming is uniformly shuffled and all measured events are face-relabeling invariant.

The separately written inverse-position decoder passes 128 full-size keys per cell, alphabet and text: **2,629,120 characters**, zero doubles. Every clean saved path and all eleven operational faults reach the production final-label wrapper. Faults cover fold timing/choice, omitted gap/circumference, K legality in W, counted-unapplied guard, text-reading sampler, missing grid, capped closure, S2-less JOINT51, one-sample shared REF and NOT_BUILT-as-zero. Saved fixtures exercise every branch of both verdicts. [Controls](../results/alphabet_door_redteam_20261102/CONTROLS.json), [final-path replay](../results/alphabet_door_redteam_20261102/CONTROL_REPLAY.json).

Pilot 128/cell/text, balanced languages, books rotated through the unchanged 759 source path; no pilot rows enter the main. Whole-rule power at measured complete-tuple donor rates is **0.841 for REBUILD_AGREES and 1.000 for K_ENTERS**, 2000 replicates. Source indices, both texts, all arms and shared sampled REF stay paired; own-null indices use an independent channel. These are plug-in power estimates, not a near-boundary guarantee. Negative labels contradicted by the pilot did not stop any main cell. [Power](../results/alphabet_door_redteam_20261102/POWER.json).

|Pilot cell/text|LATE5/CMm5/JOINT51 /128|S2 median|G2/G4/G9 means|active/selected guards mean|
|---|---:|---:|---:|---:|
|REF_SB3L|36/6/0|81.00|17.80/12.95/12.05|0.00/0.00|
|REF_FSL|21/2/0|71.00|18.02/13.92/11.20|0.00/0.00|
|AW03_SB3L|40/4/9|86.00|5.52/21.40/8.63|0.00/0.00|
|AW03_FSL|22/1/11|77.00|5.87/22.70/9.05|0.00/0.00|
|AW33_SB3L|28/3/12|87.50|5.73/21.66/8.54|0.00/0.00|
|AW33_FSL|22/1/8|79.00|5.09/23.41/9.23|0.00/0.00|
|AK03_SB3L|38/7/13|83.50|5.64/21.48/8.30|28.93/1.30|
|AK03_FSL|27/1/9|76.50|5.37/23.22/9.15|27.83/1.30|
|AK33_SB3L|23/1/8|87.50|5.19/22.02/8.89|26.62/1.26|
|AK33_FSL|23/1/9|79.00|4.95/23.08/8.88|26.38/1.32|

Pilot S2/raw-bin summaries, gaps2–12, CMm5, box shares, JOINT51, first-failing-clause counts and language splits are fully enumerated in [PILOT_TABLES.json](../results/alphabet_door_redteam_20261102/PILOT_TABLES.json). No AK cell was NOT_BUILT.

## Proposal prices and actual guards

Price is the conditional action rejection sum Σletters log2(proposed/accepted), plus log2(1280)=10.321928 grid bits for both AW and AK. Each price sample has 128 fresh accepted actions per letter across 128 key-law draws; no text is available to the sampler. These are prior prices conditional on the bank/support law, not full key entropy or recovered bits.

|Route/A|Action bits|Grid bits|Total bits|
|---|---:|---:|---:|
|W/22|26.166737|10.321928|36.488665|
|W/23|30.114146|10.321928|40.436074|
|K/22|1.044262|10.321928|11.366190|
|K/23|1.467150|10.321928|11.789078|

The original 882 W price estimates 34.445/36.947 bits are preserved. This independent 128-key prior sample estimates 36.489/40.436; it does not replace or regrade those finite estimates. AK totals are below 43 in both alphabets. [Per-letter proposed/accepted counts](../results/alphabet_door_redteam_20261102/PRICES.json).

|K cell/text|Active/selected mean per 1027|Active/selected per 1018 eligible clocks|Selected/active|
|---|---:|---:|---:|
|AK03_SB3L|29.425/1.435|2.890%/0.141%|4.875%|
|AK03_FSL|28.864/1.316|2.835%/0.129%|4.561%|
|AK33_SB3L|28.389/1.379|2.789%/0.135%|4.857%|
|AK33_FSL|28.420/1.185|2.792%/0.116%|4.168%|

Every W active/selected guard count is zero. The separately written decoder recounts every guard in every generated parent packet, including both K delays.

## Fresh main

1024 packets/cell/text,512 own nulls/cell/text, balanced EN/FI. REF uses the same parent draws as all four other cells. REF also has 512 extra own nulls for descriptive comparison. Own nulls use the 759 channel: parent ancestry, protected isomorph blocks/openings, body histograms and no-doubles are retained. Missing cells are never filled with zero. Main 10240 parents plus 5120 nulls; no source draw was dropped and no Eye input was read.

|Cell/text|LATE5|CMm/CMm5|JOINT51|S2 median|Raw-bin medians1–5|E8 median|Omega median / placement|R/J/M medians|largest/passages|raw/merged closures|
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|
|REF_SB3L|257|109/43|6|85.00|4.00/14.00/24.00/40.00/19.00|0.233|0.403/0.687|374.00/114.00/11.00|5.00/15.00|23.00/7.00|
|REF_FSL|152|22/10|1|74.00|3.00/8.00/23.00/36.00/19.00|0.170|0.407/0.701|320.00/108.00/9.00|4.00/12.00|19.00/7.00|
|AW03_SB3L|250|75/30|80|85.00|5.00/14.00/24.00/39.00/19.00|0.235|0.414/0.667|370.00/114.00/11.00|5.00/15.00|22.50/7.00|
|AW03_FSL|162|17/10|58|77.00|3.00/9.00/24.00/37.00/19.00|0.179|0.411/0.692|317.00/107.00/8.00|4.00/12.00|15.00/7.00|
|AW33_SB3L|194|77/30|72|88.00|5.00/14.00/25.00/40.00/21.00|0.241|0.415/0.661|369.00/114.00/11.00|5.00/14.00|23.00/7.00|
|AW33_FSL|143|17/5|53|79.00|4.00/9.00/25.00/38.00/20.00|0.189|0.417/0.667|314.00/107.00/8.00|4.00/12.00|15.00/7.00|
|AK03_SB3L|260|94/33|99|85.00|5.00/14.00/24.00/39.00/19.00|0.234|0.417/0.669|368.00/114.00/11.00|5.00/15.00|23.00/7.00|
|AK03_FSL|167|20/13|62|76.00|3.00/8.50/24.00/36.00/19.00|0.175|0.416/0.681|314.50/107.00/8.00|4.00/12.00|16.50/7.00|
|AK33_SB3L|204|88/35|66|87.00|5.00/14.00/25.00/40.00/20.00|0.236|0.418/0.656|366.50/114.00/11.00|5.00/14.00|21.00/7.00|
|AK33_FSL|149|18/4|55|79.00|4.00/9.00/25.00/37.00/20.00|0.190|0.417/0.664|310.00/107.00/8.00|4.00/12.00|15.00/7.00|

Omega placement is the fraction of own packets below the committed Eye Omega, with half ties. Exact raw/merged closure distributions, full scalar means/medians, five raw-bin means/medians, gaps2–12 and language splits are retained in [MAIN_TABLES.json](../results/alphabet_door_redteam_20261102/MAIN_TABLES.json).

|Cell/text|Mean gaps2–12|G2≤5 / G4≥26 / box / JOINT51 counts|JOINT51 p REF / own null|LATE5 share / REF share|
|---|---|---:|---:|---:|
|REF_SB3L|19.12/8.92/13.79/10.79/12.27/11.18/11.80/11.51/11.31/11.11/11.42|12/40/10/6|—/0.08736|0.25098/0.25098|
|REF_FSL|18.93/8.66/13.61/10.59/12.31/11.23/11.67/11.39/11.57/11.07/11.14|5/45/7/1|—/0.6667|0.14844/0.14844|
|AW03_SB3L|5.76/11.53/22.27/6.84/8.23/12.84/15.66/8.46/9.64/12.55/12.83|540/318/361/80|1.65e-18/2.791e-15|0.24414/0.25098|
|AW03_FSL|5.75/10.90/22.15/6.67/8.12/13.25/15.63/8.39/9.74/12.30/12.82|564/299/358/58|4.664e-17/3.511e-11|0.15820/0.14844|
|AW33_SB3L|5.70/11.51/22.26/6.72/8.25/12.89/15.61/8.66/9.87/12.47/12.78|562/329/342/72|3.104e-16/8.819e-14|0.18945/0.25098|
|AW33_FSL|5.73/11.22/22.48/6.64/7.97/13.20/15.73/8.49/9.76/12.53/12.53|576/312/398/53|1.57e-15/2.928e-10|0.13965/0.14844|
|AK03_SB3L|5.22/11.17/22.21/6.98/7.95/13.16/15.67/8.73/9.70/12.33/12.69|628/307/366/99|4.651e-24/6.952e-19|0.25391/0.25098|
|AK03_FSL|5.25/10.99/22.55/6.94/7.86/13.05/15.66/8.56/9.58/12.50/12.62|610/317/363/62|2.759e-18/6.393e-12|0.16309/0.14844|
|AK33_SB3L|5.13/11.37/22.36/6.82/8.02/12.92/15.75/8.54/9.61/12.49/12.68|625/305/365/66|1.477e-14/1.157e-12|0.19922/0.25098|
|AK33_FSL|5.20/11.01/22.40/6.87/8.01/13.02/15.59/8.32/9.77/12.40/12.54|627/317/362/55|3.855e-16/1.255e-10|0.14551/0.14844|

All eight non-REF corners pass: JOINT51≥2%, ≥4×sampled REF on that text, one-sided two-sample Fisher p<.002 against REF and own null, LATE5≥half REF. The source pairing is retained for power; the fixed label uses the requested two-sample count tables. [Exact counts/p values](../results/alphabet_door_redteam_20261102/MAIN_COMPARISONS.json), [ESCAPE corners](../results/alphabet_door_redteam_20261102/VERDICTS.json).

|Cell/text|Own-null LATE5/CMm5/JOINT51 /512|Own-null mean G2/G4/G9|p REF (LATE5/CMm5/JOINT51)|p null (LATE5/CMm5/JOINT51)|
|---|---:|---:|---:|---:|
|REF_SB3L|1/0/0|15.84/13.04/11.26|—|2.183e-49/1.983e-08/0.08736|
|REF_FSL|0/0/0|15.71/13.23/11.72|—|2.914e-29/0.01709/0.6667|
|AW03_SB3L|0/0/0|9.39/16.60/10.29|0.6589/0.9527/1.65e-18|7.427e-50/4.516e-06/2.791e-15|
|AW03_FSL|1/0/0|9.78/16.82/10.44|0.2905/0.5885/4.664e-17|1.729e-29/0.01709/3.511e-11|
|AW33_SB3L|2/0/0|9.41/16.33/10.32|0.9997/0.9527/3.104e-16|2.121e-34/4.516e-06/8.819e-14|
|AW33_FSL|1/0/0|9.50/17.22/10.45|0.7354/0.9414/1.57e-15|9.787e-26/0.1313/2.928e-10|
|AK03_SB3L|2/0/0|9.11/16.52/10.18|0.4595/0.9009/4.651e-24|2.517e-48/1.297e-06/6.952e-19|
|AK03_FSL|1/0/0|9.48/16.79/10.34|0.1968/0.3379/2.759e-18|1.73e-30/0.005009/6.393e-12|
|AK33_SB3L|2/0/0|8.81/16.77/10.08|0.9979/0.8506/1.477e-14|1.906e-36/5.637e-07/1.157e-12|
|AK33_FSL|0/0/0|9.70/16.87/10.32|0.5985/0.9717/3.855e-16|1.162e-28/0.1971/1.255e-10|

These three-event comparison p values are one-sided greater; only JOINT51 uses the p threshold in ESCAPE. LATE5 needs the observed retention ratio, and CMm5 is descriptive. Full two-sided comparisons are also retained. FSL median M is 8 in AW/AK versus 9 in REF, below the card target 12; FSL CMm5 is only 4–13/1024. The short-range ESCAPE rule does not require a full map-card fit.

|AW versus 882|Two-sided Fisher p LATE5|Two-sided Fisher p JOINT51|
|---|---:|---:|
|AW03_SB3L|0.5334|0.8703|
|AW03_FSL|0.7638|1|
|AW33_SB3L|0.2492|0.006964|
|AW33_FSL|0.4753|1|

AW33 SB3L rises 72 versus 43 JOINT51; p=.0069635 remains above the fixed .002 agreement cutoff. Both AW cells agree on both texts at that cutoff.

|Cell/text/language|LATE5/CMm5/JOINT51 /512|S2 median|G2/G4/G9 mean|R/J/M medians|
|---|---:|---:|---:|---:|
|REF_SB3L/en|120/18/3|86.00|17.93/13.47/11.72|376.50/114.00/11.00|
|REF_SB3L/fi|137/25/3|84.00|20.32/14.11/11.30|373.50/114.00/11.00|
|REF_FSL/en|75/8/1|74.00|18.10/13.35/11.79|320.00/108.00/9.00|
|REF_FSL/fi|77/2/0|73.00|19.76/13.88/10.98|320.00/108.00/9.00|
|AW03_SB3L/en|120/19/39|84.00|6.51/23.89/7.00|371.00/114.00/11.00|
|AW03_SB3L/fi|130/11/41|86.00|5.01/20.65/9.93|368.00/114.00/11.00|
|AW03_FSL/en|79/7/28|76.00|6.49/23.92/6.77|312.00/107.00/8.00|
|AW03_FSL/fi|83/3/30|77.00|5.01/20.38/10.01|320.50/107.00/8.00|
|AW33_SB3L/en|98/11/35|87.00|6.35/23.78/7.07|367.50/114.00/11.00|
|AW33_SB3L/fi|96/19/37|89.00|5.05/20.74/10.25|370.00/114.00/11.00|
|AW33_FSL/en|70/2/29|79.00|6.28/24.30/6.84|316.50/107.00/8.00|
|AW33_FSL/fi|73/3/24|80.00|5.18/20.66/10.13|310.50/107.00/8.00|
|AK03_SB3L/en|141/18/57|83.00|5.93/23.58/7.22|368.00/114.00/11.00|
|AK03_SB3L/fi|119/15/42|86.00|4.51/20.84/10.25|371.50/114.00/11.00|
|AK03_FSL/en|74/5/27|76.00|5.97/24.43/6.85|315.00/107.50/8.00|
|AK03_FSL/fi|93/8/35|76.00|4.53/20.68/10.27|313.50/107.00/8.00|
|AK33_SB3L/en|99/20/37|86.00|5.66/23.81/6.97|367.00/114.00/11.00|
|AK33_SB3L/fi|105/15/29|89.00|4.61/20.91/10.10|366.00/114.00/11.00|
|AK33_FSL/en|77/1/28|78.00|5.80/23.90/6.59|306.00/106.00/8.00|
|AK33_FSL/fi|72/3/27|80.00|4.59/20.91/10.06|314.50/107.00/8.00|

First-failing-clause order is S2<45, S2>95, bin0>6, bin1<8, bin2>24, bin3<28, bin4>24; PASS otherwise.

|Cell/text|First failing clause counts|
|---|---|
|REF_SB3L|PASS: 257; S2<45: 1; S2>95: 271; bin0>6: 167; bin1<8: 29; bin2>24: 219; bin3<28: 30; bin4>24: 50|
|REF_FSL|PASS: 152; S2<45: 5; S2>95: 83; bin0>6: 190; bin1<8: 353; bin2>24: 169; bin3<28: 43; bin4>24: 29|
|AW03_SB3L|PASS: 250; S2>95: 268; bin0>6: 167; bin1<8: 36; bin2>24: 232; bin3<28: 22; bin4>24: 49|
|AW03_FSL|PASS: 162; S2<45: 8; S2>95: 140; bin0>6: 175; bin1<8: 291; bin2>24: 188; bin3<28: 28; bin4>24: 32|
|AW33_SB3L|PASS: 194; S2<45: 1; S2>95: 328; bin0>6: 185; bin1<8: 27; bin2>24: 211; bin3<28: 26; bin4>24: 52|
|AW33_FSL|PASS: 143; S2<45: 5; S2>95: 176; bin0>6: 213; bin1<8: 246; bin2>24: 173; bin3<28: 23; bin4>24: 45|
|AK03_SB3L|PASS: 260; S2<45: 3; S2>95: 253; bin0>6: 166; bin1<8: 30; bin2>24: 247; bin3<28: 21; bin4>24: 44|
|AK03_FSL|PASS: 167; S2<45: 9; S2>95: 138; bin0>6: 157; bin1<8: 295; bin2>24: 191; bin3<28: 33; bin4>24: 34|
|AK33_SB3L|PASS: 204; S2<45: 1; S2>95: 287; bin0>6: 199; bin1<8: 36; bin2>24: 230; bin3<28: 17; bin4>24: 50|
|AK33_FSL|PASS: 149; S2<45: 7; S2>95: 158; bin0>6: 217; bin1<8: 251; bin2>24: 181; bin3<28: 25; bin4>24: 36|

## Whole spectrum — report only, no label or weight

|Cell/text|G9≥18 / G8≤11 / G12≤7 / JOINT51∧G9≥18 counts /1024|Σ(Eye−mean)²/mean|Gap9 term|Held-out Eye lower-tail placements (two directions)|
|---|---:|---:|---:|---:|
|REF_SB3L|139/531/246/2|26.8440|3.6541|0.4863/0.5176|
|REF_FSL|141/549/241/0|27.1671|3.8424|0.5801/0.5625|
|AW03_SB3L|58/286/210/6|21.0907|10.7442|0.2949/0.2734|
|AW03_FSL|52/292/190/8|21.5200|11.0192|0.3516/0.3008|
|AW33_SB3L|72/284/201/7|20.4163|10.0761|0.2559/0.2734|
|AW33_FSL|58/284/198/3|21.2764|10.6620|0.3105/0.3438|
|AK03_SB3L|60/282/203/7|19.9537|9.8324|0.2637/0.2656|
|AK03_FSL|52/287/212/7|20.5609|10.4119|0.2852/0.2949|
|AK33_SB3L|63/283/224/4|20.8528|10.4823|0.2852/0.2676|
|AK33_FSL|53/275/195/5|21.1612|11.2504|0.2988/0.2910|

|Cell/text|Each term for gaps2–12|
|---|---|
|REF_SB3L|10.4313/0.0007/10.8010/0.0042/0.0060/0.0605/0.0549/3.6541/0.0084/0.1117/1.7113|
|REF_FSL|10.2495/0.0133/11.2784/0.0161/0.0078/0.0527/0.0390/3.8424/0.0280/0.1038/1.5360|
|AW03_SB3L|0.1009/0.5568/0.6235/2.5350/1.7297/0.0549/1.3868/10.7442/0.1905/0.5198/2.6485|
|AW03_FSL|0.0974/0.3307/0.6709/2.8144/1.8573/0.1188/1.3729/11.0192/0.1629/0.4310/2.6444|
|AW33_SB3L|0.0853/0.5473/0.6285/2.7182/1.7067/0.0611/1.3621/10.0761/0.1305/0.4881/2.6123|
|AW33_FSL|0.0920/0.4388/0.5497/2.8550/2.0431/0.1086/1.4201/10.6620/0.1576/0.5095/2.4401|
|AK03_SB3L|0.0092/0.4222/0.6475/2.3145/2.0680/0.1019/1.3902/9.8324/0.1747/0.4420/2.5509|
|AK03_FSL|0.0118/0.3617/0.5266/2.3804/2.1827/0.0848/1.3878/10.4119/0.2120/0.5011/2.5001|
|AK33_SB3L|0.0035/0.4941/0.5911/2.5693/1.9696/0.0658/1.4330/10.4823/0.2022/0.4965/2.5455|
|AK33_FSL|0.0073/0.3678/0.5771/2.4780/1.9842/0.0803/1.3498/11.2504/0.1537/0.4636/2.4489|

[SPECTRUM.json](../results/alphabet_door_redteam_20261102/SPECTRUM.json) includes these packet shares and terms for every own null too. For each cell, the first 512 balanced packets are calibration and the second 512 a held-out reference, then directions are reversed. At equal packet opportunities, the two-sample statistic is Σ(x−mean(reference))²/[pooled_mean×(1+1/m)], with pooled_mean=(x+sum(reference))/(m+1). The Eye and calibration packets use the same sampled held-out group. No packet contributes to its own reference. The full-mean sum requested in the task is separately retained. These placements are empirical and descriptive; overlapping gap columns do not justify a chi-square reference distribution. The Eye vector lies inside these broad packet distributions, so the mean gap 9 miss is not a universal family refutation.

|A|Largest in-box frozen-screen exact-kernel gap 9 mean (16 keys)|Largest saved confirmation mean (128 keys)|
|---|---:|---:|
|21|11.80|11.18|
|22|11.30|10.83|
|23|11.93|9.89|
|24|9.67|10.09|
|25|no in-box spec|no in-box spec|
|26|no in-box spec|no in-box spec|
|27|13.65|14.37|
|30|13.82|no in-box spec|

The 366 saved screen rows only held gaps1–4;72 in-box specs were deterministically replayed with their original seeds to 12. First 4 means, every proposal count and all construction counts match. No new spec, seed search or selection was introduced. A22/A23 maximum in-box grid prior means 11.30/11.93 remain below 18; this is a finite frozen-menu result, not a theorem about every possible bank law. The full winning specs are in [GRID_GAP9.json](../results/alphabet_door_redteam_20261102/GRID_GAP9.json).

## Recount, verdicts and interpretation

The separate previous-occurrence/BFS/dictionary-map/all-nine-cycle recount checks **1054 main packets** and **410 pilot packets**: 16 balanced packets per parent and null cell (eight/language), plus every fresh CMm5 or JOINT51 corner. All fields agree. Every generated parent already passed the separate inverse decoder. Both verdicts were rebuilt once directly from saved rows with separate grouping and Fisher logic: **REBUILD_AGREES / K_ENTERS**. [Main recount](../results/alphabet_door_redteam_20261102/RECOUNT_MAIN.json), [pilot recount](../results/alphabet_door_redteam_20261102/RECOUNT_PILOT.json), [verdict rebuild](../results/alphabet_door_redteam_20261102/VERDICT_REBUILD.json), [code/input integrity](../results/alphabet_door_redteam_20261102/MAIN_INTEGRITY.json).

**Exposed/post hoc:** the box,2% floor,43-bit limit and both doors were written with the Eye exposed. The bank law was selected on the box. K cells and the spectrum tally were added after 882. This task freezes those choices before fresh pilot/main, but does not turn them into unexposed discoveries. Both text sources still carry Eye-derived sites. The new source/seed draws and two-sample comparisons do not remove that limitation.

**K_ENTERS means** the letter-dependent family gets the same short-range pattern at its own legality price. The smaller alphabet removes 30.11 nominal action bits per letter (EN27→23:120.44; FI30→22:240.88); none is recovered information. Folding loses distinctions and adds equalities. There is no evidence here that the eyes used either alphabet, and the gap 9 trade remains. The planner rule would give Letter-dependent +1 and Context −1; REBUILD_AGREES does not undo 882. The shared ledger, scores, research map and AGENTS are untouched; lane 1 reviews the pending handoff.

No raw Eye read/hash/fit, private fixture or historical answer access, game/saves/login, global install, external contact/post, other-process intervention, power/system setting or event-log access occurred. The 98% plus proven-equivalence recovery gate is unchanged and unused. All task writes/temp/cache/bulk are repository-local; historical sources and other clones are read-only. No readable unknown text or cipher SIGNAL appeared.

Unbuilt follow-ups, none started:

1. Replicate the frozen A22/A23 W/K law on untouched public books with source relations chosen without Eye-derived sites.
2. Derive and exhaustively validate a physical guard-aware finite-reset gap kernel, including spare-site redirection.
3. Give bank/support/fold selection a complete description code beyond conditional action rejection and the charged grid.
4. Predict R/J/M changes from folding before encryption and validate on a fresh source-only cohort.

NEXT: Replicate the frozen A22/A23 W/K law on untouched public sources without Eye-derived equality sites.
