# Q4 and TS4 fixed-key moments — step 176

**The exact synthetic calculations, expanded capability checks, saved-cohort reconciliation and same-rules deterministic replay are complete.** The original run did not fully rehearse the capability gate before its main calculation; the subsequent replay is necessarily non-blind because its fixed inputs and outputs had already been observed. No readable text appeared or was sought. The analytic results below are finite conditional calculations, not cipher identification, exclusion, a source-family obstruction, or recovery-gate credit.

Start 2026-10-29 15:49:01 UTC; elapsed UTC is charged as awake on the owner-described never-sleep Mac. [Clocks](../results/q4_ts4_fixed_key_moments_20261029/CLOCK.txt), [freeze](../results/q4_ts4_fixed_key_moments_20261029/FREEZE.json), [input pins](../results/q4_ts4_fixed_key_moments_20261029/INPUT_PINS.json), [pilot and complete selected identities](../results/q4_ts4_fixed_key_moments_20261029/PILOT.json). One worker, no random draws, corpus loading, target data or key fitting.

The pre-main pilot authenticated the four saved packet/score files and protocol; replayed the TS4 hand and two selected complete saved packets through both implementations; checked noncommuting composition and all 256 binary words for one Q4 key, and established two different deterministic profiles. It did **not** rehearse every counting, receipt and validation path, nor explicitly test all requested FIFO, orbit and history/guard hand cases before the freeze. Those checks were subsequently performed and sealed before the unchanged main was replayed. They do not retroactively change the original sequencing, and the replay is not a blind fresh test. Codec/hand pins were authenticated after the original main and before replay. No physical discrepancy was observed.

During overlap review a broad TB3 note glob also opened the step 166 note, contrary to the restriction on running 165–171 outputs. Its contents were not used in these calculations. The ledger and map were checked: step 122 already gives the general first moment, step 160 an independent TB3 control, and step 148 the two original cohorts; this is a fixed-key application and finite TS4 extension.

## Continuation: completed deterministic capability and replay

At 15:54 UTC the missing hand and receipt checks were added without changing the original analytic code, selection, source law or data. The [expanded rehearsal](../results/q4_ts4_fixed_key_moments_20261029/REHEARSAL.json) checks every saved TS4 hand trace state; a physical reversed-composition witness; commuting and noncommuting actions; the Q4 FIFO and all closed site components on every selected key; and **26,064 pathwise** Q4 unequal/shared Delta and emission checks over ordered letter pairs. It explicitly triggers the TS4 previous-face guard and checks the two reachable history states above. Two deterministic four-site mechanisms have exact return profiles [0,0,0,0] and [1,1,1,1]; exhaustive suffix sums agree exactly with the matrix recursion. Both implementations check all 256 binary words for two fixed keys per model. Counting, score and receipt paths were rehearsed against all prior outputs and authenticated inputs. Two initial rehearsal attempts stopped on a hand-control assertion and a receipt-variable naming error; these were corrected before the rehearsal completed and sealed.

The [continuation freeze](../results/q4_ts4_fixed_key_moments_20261029/CONTINUATION_FREEZE.json) pins the unchanged original code, selector and source laws, the completed rehearsal and all original output hashes. The main and independent validation were rerun afterward. Both full generated outputs are **byte-identical** to the original receipts, with zero saved-score discrepancies and the same 1.11e-16 maximum error; see [replay receipt](../results/q4_ts4_fixed_key_moments_20261029/CONTINUATION_REPLAY.json). No random draw or new plant was made. Since the fixed inputs and outputs were already known, the replay validates deterministic reproducibility and completes the missing checks but cannot supply a blind or prospectively isolated experiment. The original sequencing and access deviations remain part of the record.

## Law and state

A deck D maps physical sites to labels. Emit D[r(a)] and pull D_next=D∘U_a; Q4’s action moves the emitted card into the FIFO, shifts its four sites and scatters the rest with its fixed per-letter permutation. The bank excludes the four FIFO sites. For paired decks Δ=D⁻¹∘D′, unequal letters a,b give Δ_next=U_a⁻¹∘Δ∘U_b and equality iff Δ(r(b))=r(a). From equal reset decks, the 0 versus A−1 fork gives Δ₁=U₀⁻¹∘U_{A−1}; lag 1 is the next emission. For shared iid q, Δ conjugates by U_q. With v(i)=1{Δ(i)=i}, M[i,j]=Σq πq 1{Uq(i)=j} and w(i)=Σq πq 1{r(q)=i}, p_lag=wᵀM^(lag−1)v. This is an unconditional occupancy first moment, counting every return, not a first-return hazard or a run probability. Each key and complete reader bank are fixed throughout.

The TS4 pair retains each full deck, ordered last-four decoded letters, each last emitted face, and guard count. At each emission, the ordered fast transforms act on every reader; if the previous face occupies that bank the deterministic guard swaps it with the first nonreader, then the selected face emits and the fixed slow action pulls the deck. Each of 256 binary length-eight words is weighted 1/256. The history can be dropped only after its effects on the deck and guarded recent output are retained. The full pair state grows with reachable decks, histories and guard choices; this report does not attempt unbounded expansion.

The [reachable projection witness](../results/q4_ts4_fixed_key_moments_20261029/REHEARSAL.json) uses the historical five-letter hand key: two explicitly supplied pairs of reset decks reach the identical physical decks and relative permutation after one emission, with histories [0]/[0] and [0]/[1]. Their next uniform return means are respectively 1 and 0, with previous faces 34/34 and 34/35. These states use different supplied initial decks and are not claimed reachable from the selected common-reset forks. Thus a projection cannot be a general closed transition law; the 256-word selected-path enumeration uses full states instead.

The full-action site orbits and reader counts for each selected Q4 key are recorded in [supplement](../results/q4_ts4_fixed_key_moments_20261029/SUPPLEMENT.json). The bank lies within one closed action orbit for every selected key, whose size ranges 40–82; other closed components exist. No periodicity or convergence claim is made, and no stationary plateau is quoted: all reported values are finite-lag means.

## Q4 exact laws

For each key, the first vector is uniform full-alphabet bin means (1–4, 5–8, 9–16, 17–32, 33–64), the second is the corresponding two-symbol iid vector. N32 is expected returns per pair over 32 lags; support/readers is the initial relative support and its intersection with the complete reader bank. Exact 64-lag vectors and binary N32 are in the bulk receipt.

| Trial / language | Full alphabet bins | N32 | Binary bins | Binary N32 | Support / readers |
| --- | --- | ---: | --- | ---: | --- |
| 148100004 / en | 0.990741, 0.938866, 0.959631, 0.975807, 0.957119 | 31.008383 | 1.000000, 1.000000, 0.937500, 0.976562, 0.933838 | 31.125000 | 3 / 0 |
| 148100000 / fi | 0.951648, 0.922275, 0.926221, 0.924734, 0.924909 | 29.701214 | 1.000000, 0.750000, 0.828125, 0.822266, 0.823568 | 26.781250 | 3 / 0 |
| 148100005 / en | 0.946477, 0.916484, 0.924564, 0.924086, 0.924916 | 29.633724 | 1.000000, 0.875000, 0.906250, 0.865234, 0.881760 | 28.593750 | 3 / 2 |
| 148100001 / fi | 0.944121, 0.916892, 0.925510, 0.926277, 0.927802 | 29.668560 | 0.765625, 0.782227, 0.913546, 0.942583, 0.918949 | 28.581107 | 3 / 2 |
| 148100006 / en | 0.973238, 0.942353, 0.951520, 0.960719, 0.953003 | 30.646030 | 1.000000, 0.875000, 0.937500, 0.943359, 0.961914 | 30.093750 | 3 / 1 |
| 148100002 / fi | 0.944121, 0.959171, 0.974708, 0.983964, 0.950894 | 31.154261 | 0.875000, 0.937500, 0.976562, 0.996216, 0.941345 | 31.001953 | 3 / 2 |
| 148100013 / en | 0.955063, 0.923242, 0.925388, 0.927402, 0.926082 | 29.754749 | 1.000000, 0.875000, 0.906250, 0.865234, 0.874619 | 28.593750 | 3 / 1 |
| 148100003 / fi | 0.944121, 0.936151, 0.926186, 0.926660, 0.926750 | 29.757138 | 1.000000, 1.000000, 0.906250, 0.941406, 0.925354 | 30.312500 | 3 / 2 |
| 148100014 / en | 0.955063, 0.931810, 0.954136, 0.944160, 0.941821 | 30.287136 | 1.000000, 0.875000, 0.906250, 0.950195, 0.931473 | 29.953125 | 3 / 2 |
| 148100007 / fi | 0.936593, 0.943431, 0.928630, 0.924994, 0.927591 | 29.749030 | 1.000000, 1.000000, 0.812500, 0.851562, 0.868652 | 28.125000 | 3 / 2 |
| 148100015 / en | 0.938209, 0.933115, 0.925343, 0.926903, 0.926437 | 29.718486 | 1.000000, 0.875000, 0.890625, 0.864258, 0.868813 | 28.453125 | 3 / 2 |
| 148100008 / fi | 0.951648, 0.922160, 0.929442, 0.927820, 0.928449 | 29.775882 | 0.875000, 0.937500, 0.914062, 0.865479, 0.872426 | 28.410156 | 3 / 1 |
| 148100022 / en | 0.946795, 0.931479, 0.925492, 0.927102, 0.927054 | 29.750652 | 1.000000, 1.000000, 0.875000, 0.937500, 0.914062 | 30.000000 | 3 / 2 |
| 148100009 / fi | 0.967491, 0.920373, 0.929298, 0.928809, 0.928128 | 29.846781 | 1.000000, 1.000000, 0.906250, 0.910156, 0.909790 | 29.812500 | 3 / 2 |
| 148100023 / en | 0.946795, 0.923521, 0.929244, 0.927382, 0.927655 | 29.753334 | 0.875000, 0.750000, 0.800781, 0.773682, 0.787954 | 25.285156 | 3 / 2 |
| 148100010 / fi | 0.936593, 0.931261, 0.950661, 0.936054, 0.941654 | 30.053565 | 1.000000, 1.000000, 1.000000, 0.906250, 0.945312 | 30.500000 | 3 / 2 |

Across the 16 keys the mean full-alphabet bin vector is 0.951795, 0.930786, 0.936623, 0.937054, 0.933766. This is an unweighted summary of the 16 specified keys, not a key-prior expectation.

## TS4 and paired Q4 binary eight-tick enumeration

Each TS4 row gives lag 1 through 8; guard counts are summed across all 256 words separately for the two fork branches, including the fork, and each has 16 terminal ordered-history pairs. The adjacent Q4 row is the corresponding selection-order Q4 key, not the same key or the same source packet.

| TS4 trial / language | TS4 lag 1–8 | Guards left/right | Q4 trial | Q4 lag 1–8 |
| --- | --- | --- | --- | --- |
| 148200003 / en | 0.000000, 0.000000, 0.000000, 0.000000, 0.281250, 0.343750, 0.242188, 0.378906 | 1152 / 1440 | 148100004 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000 |
| 148200000 / fi | 0.000000, 0.250000, 0.000000, 0.000000, 0.375000, 0.234375, 0.304688, 0.351562 | 1336 / 1672 | 148100000 | 1.000000, 1.000000, 1.000000, 1.000000, 0.500000, 1.000000, 1.000000, 0.500000 |
| 148200004 / en | 0.000000, 0.000000, 0.000000, 0.000000, 0.218750, 0.265625, 0.351562, 0.363281 | 1184 / 1504 | 148100005 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 0.500000, 1.000000 |
| 148200001 / fi | 0.000000, 0.000000, 0.000000, 0.062500, 0.250000, 0.312500, 0.273438, 0.316406 | 1424 / 1744 | 148100001 | 0.500000, 0.750000, 0.875000, 0.937500, 0.718750, 0.734375, 0.804688, 0.871094 |
| 148200005 / en | 0.000000, 0.000000, 0.000000, 0.000000, 0.125000, 0.312500, 0.179688, 0.218750 | 1568 / 1632 | 148100006 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 0.500000, 1.000000 |
| 148200002 / fi | 0.500000, 0.000000, 0.375000, 0.375000, 0.437500, 0.328125, 0.375000, 0.417969 | 1256 / 1592 | 148100002 | 1.000000, 1.000000, 0.500000, 1.000000, 1.000000, 1.000000, 0.750000, 1.000000 |
| 148200012 / en | 0.000000, 0.250000, 0.125000, 0.000000, 0.375000, 0.531250, 0.460938, 0.414062 | 864 / 1376 | 148100013 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 0.500000, 1.000000 |
| 148200006 / fi | 0.000000, 0.000000, 0.000000, 0.125000, 0.250000, 0.406250, 0.359375, 0.296875 | 1392 / 1680 | 148100003 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000 |
| 148200013 / en | 0.000000, 0.000000, 0.000000, 0.000000, 0.437500, 0.390625, 0.398438, 0.460938 | 1200 / 1392 | 148100014 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 0.500000, 1.000000, 1.000000 |
| 148200007 / fi | 0.000000, 0.000000, 0.000000, 0.000000, 0.468750, 0.328125, 0.382812, 0.457031 | 1312 / 1056 | 148100007 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000 |
| 148200014 / en | 0.000000, 0.000000, 0.000000, 0.062500, 0.250000, 0.156250, 0.382812, 0.308594 | 1376 / 1248 | 148100015 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 0.500000, 1.000000, 1.000000 |
| 148200008 / fi | 0.000000, 0.000000, 0.000000, 0.000000, 0.406250, 0.375000, 0.398438, 0.300781 | 1560 / 1832 | 148100008 | 1.000000, 1.000000, 1.000000, 0.500000, 1.000000, 1.000000, 1.000000, 0.750000 |
| 148200021 / en | 0.000000, 0.000000, 0.000000, 0.000000, 0.312500, 0.156250, 0.218750, 0.292969 | 1568 / 1568 | 148100022 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000 |
| 148200009 / fi | 0.000000, 0.000000, 0.000000, 0.000000, 0.281250, 0.328125, 0.367188, 0.328125 | 1496 / 1448 | 148100009 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000 |
| 148200022 / en | 0.000000, 0.000000, 0.000000, 0.000000, 0.531250, 0.296875, 0.398438, 0.351562 | 1472 / 1152 | 148100023 | 1.000000, 1.000000, 0.500000, 1.000000, 1.000000, 0.750000, 0.250000, 1.000000 |
| 148200010 / fi | 0.000000, 0.000000, 0.000000, 0.000000, 0.343750, 0.328125, 0.476562, 0.468750 | 1472 / 960 | 148100010 | 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000, 1.000000 |

All 16 TS4 keys have 16 terminal history classes, each represented by 16 words; this does not imply equal deck or guard states. The ordered pair of histories reflects the two fork letters until they leave the four-letter window. No 64-tick TS4 natural-source expectation follows from this eight-tick binary calculation.

## Saved cohort reconciliation

Pairs are aligned at their first unequal ciphertext position; lag 1 begins after it. All 36 opening-tree pairs supply opportunities in these bins. Counts below pool all pair-position opportunities within each cohort; rows, individual S2 and E8, and equal/unequal plaintext source breakdown are in the bulk receipt. S2 is the sum of the first 32 lag counts; E8 is first-eight returns divided by S2 per packet, not a mean of per-lag ratios.

| Original cohort | Counts | Opportunities | Pooled rates | S2 median |
| --- | --- | --- | --- | ---: |
| Q4 (128) | [4043, 8250, 17394, 21691, 18457] | [18432, 18432, 36864, 73728, 147456] | 0.219347, 0.447591, 0.471842, 0.294203, 0.125170 | 393 |
| TS4 (256) | [665, 909, 1721, 2142, 3628] | [36864, 36864, 73728, 147456, 294912] | 0.018039, 0.024658, 0.023343, 0.014526, 0.012302 | 20 |

All 384 original rows reproduce historical 64-lag counts, opportunities, S2 and E8 exactly; the pooled five bins match SCREEN/CONFIRM exactly. Controls and other stages were not pooled. The breakdown below exposes later differing plaintext ticks; equal/unequal means refer to the plaintext at that particular lag, not a guarantee that every prior tick was shared.

| Cohort | Equal opportunities | Unequal opportunities | Equal returns | Unequal returns |
| --- | --- | --- | --- | --- |
| Q4 | [4606, 10815, 26579, 37834, 48485] | [13826, 7617, 10285, 35894, 98971] | [4014, 8220, 17313, 21285, 16797] | [29, 30, 81, 406, 1660] |
| TS4 | [9896, 21970, 51916, 74212, 101310] | [26968, 14894, 21812, 73244, 193602] | [200, 651, 1407, 1147, 1295] | [465, 258, 314, 995, 2333] |

The Q4 fixed-key control demonstrates that a three-site relative disturbance can retain high shared-continuation occupancy, and the TS4 finite control demonstrates history-dependent early and later returns. These do not predict the saved cohort averages: the manufactured opening tree, BE3 edits, copied motifs, and natural source have dependent and later unequal letters. An empirical saved-path average is not an iid expectation; no expected b/C6, shape-amplitude impossibility, or source-family exclusion follows.

## Independent checks and limits

The independent label-to-site simulator agrees with the pull-deck implementation on all 288 selected saved messages, including every reset and guard count, and all 256 binary words for two selected keys per model. For every Q4 key all full-alphabet suffixes through length three match the matrix with maximum absolute error 1.11e-16; shared conjugation and return rewards were checked pathwise. The unequal-letter Δ formula and FIFO residence were also checked on each selected Q4 key after main. These are exhaustive over the declared finite words and supplied keys, not over all keys or longer TS4 words. Shared dependencies are the saved keys, source packets, mechanics specification, and Python runtime; no historical codec is called for analytic transitions. See [validation](../results/q4_ts4_fixed_key_moments_20261029/VALIDATION.json), [bulk manifest](../results/q4_ts4_fixed_key_moments_20261029/GENERATED_MANIFEST.json), and [reproduction](../results/q4_ts4_fixed_key_moments_20261029/REPRODUCE.md).

No Eye array, cache, private fixture, historical answer, game, login, network fetch or external post was used. Historical inputs remain unchanged. The owner’s 98% plus certified-equivalence gate is unchanged; this deterministic synthetic work earns no gate credit.

NEXT: Derive an exact finite-state source-with-memory Q4 return law on these fixed keys, retaining source state and later unequal-letter transitions.
