# Independent LF4 layout replication

**PILOT_STOP:** depth −0.10 conditional power was 0.736659, below the frozen 0.80 gate. Eight fresh matched groups (4 EN, 4 FI; 128 records) were drawn, with **0/32 main groups**. No readable text appeared or was sought. These results are synthetic and source-conditional; the previous results were exposed, and this is not a blind replication.

## Crop invariant

For a pair with first mismatch at zero-based position d and retained lengths L_i,L_j, all lag-1 through lag-32 comparisons exist exactly when min(L_i,L_j) ≥ d+33. If each message's uncropped plaintext through d+32, causal key, reset and previous-output history are identical between length cells, the ciphertext comparisons, per-lag opportunities, S2 and the E8 numerator and denominator are identical. A zero denominator remains undefined in both. This is a sufficient guarantee across arbitrary carriers; if a needed position is removed, equality can still happen by coincidence, but is not guaranteed. The carrier fixture demonstrates a lost return when shortened.

All 36 pair-node depths were enumerated for each of four assignments; every one of 9! permutations has minimum length 98, and every depth is at most 24, so all 52,254,720 pair-assignment inequalities follow from 98 ≥ 24+33. Both alphabets and every legal depth assignment were exercised using common 160-character node-tagged carriers, cropped only afterward. Independent scoring also asserts the identity for every original pair of length cells. This guarantee does **not** apply to separately generated nulls, full-body floors, runs or lags beyond the retained window, or source laws conditioned on geometry before cropping. Longer runs may be invariant when their own required positions happen to be retained, but are not covered by this bound.

## Pilot

The frozen primary contrasts are the baseline changes in g=E8(K0)−E8(LF4). Length had 0 positive, 0 negative, 8 ties and 0 missing; depth had 3 positive, 5 negative, 0 ties and 0 missing. Two-sided descriptive p values are 1.000000 and 0.726562 (Holm both 1). Mean gaps baseline/length/depth/both are 0.084150/0.084150/0.187621/0.187621. No sign test establishes layout equivalence.

| Contrast | +0.10 power | −0.10 power |
|---|---:|---:|
| length | 1.000000 | 1.000000 |
| depth | 1.000000 | 0.736659 |

Finite pilot differences were median-centered before each injected shift; empirical sign, tie and missing categories were propagated to n=32 using the exact two-sided sign test at conservative alpha .025. Depth +0.10 has +/−/other probabilities 1/0/0; depth −0.10 has .25/.75/0. Length has 1/0/0 and 0/1/0 respectively. These are conditional sensitivity calculations under an empirical eight-group distribution, not estimated effects or population power. The failed gate does not establish absence of a depth effect. Step 348 also stopped at .736659 for depth −0.10, while its depth signs were 4/4; this agreement is exposed and conditional on the same two books and source law, not evidence of universal invariance.

The six historical floors P/X/O/C/N/T use thresholds 18/13/4/69/119/25, with no triangle failures for T. They are geometry-dependent diagnostics, not Eye-match claims. Each row aggregates eight records. All joints and doubles are zero; every row has 9,216 first-32 opportunities. Exact per-group E8 rational counts, layout assignments and all floors are in [PILOT_ROWS.csv](../results/lf4_layout_independent_replication_20261030/PILOT_ROWS.csv).

| Layout | Reader | S2 / opportunities | P / X / O / C / N / T | Joint |
|---|---|---:|---|---:|
| baseline | LF4 | 550 / 9216 | 1 / 2 / 0 / 1 / 2 / 1 | 0 |
| baseline | K0 | 796 / 9216 | 1 / 2 / 0 / 0 / 1 / 1 | 0 |
| baseline | LF4_null | 250 / 9216 | 2 / 2 / 0 / 1 / 2 / 1 | 0 |
| baseline | K0_null | 247 / 9216 | 2 / 2 / 0 / 0 / 2 / 1 | 0 |
| length | LF4 | 550 / 9216 | 1 / 2 / 0 / 1 / 2 / 1 | 0 |
| length | K0 | 796 / 9216 | 1 / 2 / 0 / 0 / 1 / 1 | 0 |
| length | LF4_null | 219 / 9216 | 1 / 2 / 0 / 1 / 2 / 1 | 0 |
| length | K0_null | 282 / 9216 | 1 / 2 / 0 / 0 / 2 / 1 | 0 |
| depth | LF4 | 579 / 9216 | 1 / 2 / 0 / 1 / 1 / 1 | 0 |
| depth | K0 | 883 / 9216 | 2 / 2 / 0 / 1 / 1 / 1 | 0 |
| depth | LF4_null | 221 / 9216 | 1 / 2 / 0 / 1 / 2 / 1 | 0 |
| depth | K0_null | 286 / 9216 | 2 / 2 / 0 / 1 / 1 / 2 | 0 |
| both | LF4 | 579 / 9216 | 0 / 1 / 0 / 1 / 1 / 1 | 0 |
| both | K0 | 883 / 9216 | 1 / 2 / 0 / 1 / 1 / 1 | 0 |
| both | LF4_null | 228 / 9216 | 0 / 2 / 0 / 1 / 1 / 1 | 0 |
| both | K0_null | 264 / 9216 | 2 / 2 / 0 / 1 / 2 / 1 | 0 |

A–E coordinates were all absent in baseline/depth (160 per layout across 32 records); length/both had 152 absent and 8 out of range. No replacements were invented. The interaction is descriptive: the both-versus-baseline gap signs equal the depth signs in this pilot.

## Controls and reproduction

The copied step 348 source/key/detector/null factories and the step 338 closure share generation with the earlier experiment; LCP/topology checks, return/opportunity counts, contrasts, power and report calculations were separately implemented. Public book bytes match the frozen pg1400 and pg11940 hashes. The serialized production validator independently decodes and re-encrypts each original using the inverse-location physical formulation and checks reset, previous-output guard, paired source/key, all 36 LCPs and null protected openings, detected blocks, histograms, no doubles and deterministic null replay. All 64 originals (65,728 characters) and 64 nulls passed, and all seeds regenerated exactly. Null mixing is not certified.

Fixtures include no returns, clipping, mixed 2/13/17 run lengths, deliberately short crops, ties, missing values, nonzero rational shifts and both sign directions. The rational shift fixtures are artificial score inputs, not physical draws. The real serialized validator rejected missing/duplicate rows, rehashed physical and key/history changes, wrong layout, and isolated histogram-only and block-only faults; an independently recounted wrong E8 denominator was rejected. The invalid, pilot stop, runtime stop, pass and both main report outcomes were exercised through the report renderer. Fixture streams, tables and reports and the full pilot stream, scores, summary and report rebuilt byte-identically in empty owned destinations. The scientific code and report renderer were frozen before pilot; this human-readable delivery wrapper was written after the sealed pilot, and is reproduced separately.

The two four-group generation/scoring/rebuild trials took 32.149 and 30.153 seconds; the conservative doubled 32-group forecast was 514.376 seconds plus the 1,200-second delivery reserve. Start was 2026-10-29 23:10:03 UTC; the stop and regeneration were within the 10,800-second cap. One computational worker and numerical pools of one were used. No Eye arrays, private fixture, historical answers, unknown-key fit, recovery credit, external post, game or system settings were involved. [Protocol and frozen pins](../results/lf4_layout_independent_replication_20261030/FREEZE.json), [pilot seal](../results/lf4_layout_independent_replication_20261030/PILOT_STOP.json), [controls](../results/lf4_layout_independent_replication_20261030/FAULTS.json), and [reproduction instructions](../results/lf4_layout_independent_replication_20261030/REPRODUCE.md) give the compact receipts.
