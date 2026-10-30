# B2 likelihood and P0 independent reconstruction — step 457

**Result: numerical agreement within the declared 10⁻⁹-bit tolerance, with procedural and certification limits below.** No readable text appeared; all inputs are synthetic three-class data. This is not a recovery gate or permission for an Eye run.

The independent calculation scored all 4,540 saved candidate classes and replayed all ten source-only inputs, byte-for-byte matching the 448 P0 and 436 pilot input seals. The ten-case mean gain is undefined: 448000005 has an empty catalogue and therefore absent truth and 0/0, not a zero gain. Six gains are positive; the nine finite gains average **+0.0152901370 bits**, and the seven finite fresh gains average **−0.0317918368 bits**. The original P0 **PRIOR_MISSPECIFIED** stop and subsequent **NOT RUN** stages stand. Absence is a discovery limitation, not evidence of a prior error; these finite catalogues are not full posteriors, and a small surrogate gain says nothing general about all language priors.

## Independent source law and numerical checks

The common background and motif each carry one reset order-5 Markov probability; each BE token carries an independent reset unigram probability. Per column, enumerate uniform distinct fork assignments and independent 12% substitutions, retaining hard opening equalities; then sum the background through the last four latent symbols, at most 81 suffix states. Overwritten or otherwise missing background positions are still integrated. The outer sum covers valid motif starts and length, five accepted BE children, and six global namings. The key-class mass is unchanged. This exactly marginalizes the stated Markov surrogate, not empirical book-window sampling.

The accepted child sets are derived by checking the construction's next forced fork: a BE overwrite of two distinct children makes them equal, while a partial overwrite violates a forced child equality. At clocks 2/3/4/5/6 they are respectively {0,1,2}, {3 or 5}, {4}, {6 or 7 or 8}, and {0 or 1 or 2}. Their independent choice fractions are 1/2, 2/3, 1/2, 1, 1, giving acceptance **1/6**. The implementation rejects token-dependent geometries outside this fixed construction instead of assuming the same formula applies more broadly.

The nonuniform forward sum matched explicit enumeration on 35 length-1–7/missing-emission tests to **5.56×10⁻¹⁷** absolute error. A finite fork/edit/motif/BE law with six namings normalized exactly to 1 over 162 outputs. A full-size synthetic uniform-source calculation matched an independently enumerated rational version of the frozen 349 construction for all namings within **1.14×10⁻¹³ bits**. Empty and zero weights, impossible input, exact ties and undefined 0/0 were exercised. An informative tiny prior changed the selected class and its posterior from 1/3 to 9/11; the saved control prose states that outcome. Supplemental post-pilot tests separately mutated and rehashed a candidate, mass, model, rank and report against an external digest and checked missing and duplicate cases. These integrity tests do not constitute a proof against an attacker able to replace the external digest.

## Pilot, seal and all-case comparison

The two-class 436100001 catalogue and empty 448000005 formed the pilot. Two pilot rebuilds took 0.218 and 0.089 seconds and had identical hashes. Two full source-regeneration trials of 448000005 took 1.436 and 1.434 seconds and reproduced its input; no regenerated plaintext was stored or used in classification at that stage. A twice-scaled per-class forecast for the 4,540 classes plus a 1,200-second delivery reserve was **2,191 seconds**. The actual all-case score pass took **163.7 seconds**. Its named scores, anonymous likelihoods, normalized posteriors, ranks and MAP choices were sealed before producer-table comparison; the semantic score seal is `167500163e8608d8926c7b3ee8ff9d9f066007d114f375bd640630fec52be62e`.

All fresh A/B2 class rows and both historical B2 log-score tables agree within tolerance. Largest absolute log₂ difference is **7.142×10⁻¹⁰ bits**, and largest fresh posterior absolute difference is **3.17×10⁻¹⁴**; selections, exact A weights, P0 gains and planted ranks agree. The historical comparison checks B2 unnormalized class scores, not a separate historical A/B2 output-table posterior comparison. The producer represents empty-selection accuracy as 0.0; this reconstruction records no alignment, while both agree that the gain is undefined and the miss is DISCOVERY.

| Tag | A rank | B2 rank | Gain bits | A/B2 aligned ≥98%, uncertified |
|---:|---:|---:|---:|---|
| 448000000 | 3 | 4 | +0.217723 | no / no |
| 448000001 | 2 | 5 | −0.152425 | yes / no |
| 448000002 | 4 | 3 | +0.302678 | no / yes |
| 448000003 | 2 | 2 | +0.404530 | yes / yes |
| 448000004 | 2 | 1 | +0.428222 | yes / yes |
| 448000005 | — | — | undefined | no selection / no selection |
| 448000006 | 1 | 3 | −1.163110 | yes / yes |
| 448000007 | 1 | 2 | −0.260161 | yes / yes |
| 436100000 | 4 | 4 | +0.223081 | yes / yes |
| 436100001 | 2 | 2 | +0.137073 | yes / yes |

Based on regenerated truth and selected-text alignment, each fresh arm has one DISCOVERY and two provisional POSTERIOR misses. The producer reports A and B2 class-MAP 98% success **5/8 each**, and A original-ball **6/8**. These are **shared producer metadata**, not independent certified successes: this reconstruction did not independently verify selected legal keys and residual same-ciphertext equivalence. Alignment alone does not establish that certification.

## Sequence, rebuild and limits

This is an informed audit; published summaries were exposed. The first exploratory pilot was run before the complete implementation and report were frozen, and the first all-case attempt was interrupted before a case finished because its forecast omitted measured regeneration and its driver was not in the preliminary seal. After correcting that, the implementation was sealed, the pilot was repeated, and the saved all-case scoring pass was sealed. A NumPy scalar serialization error required a further code correction and reseal before the repeated pilot. The grading and comparison drivers and supplemental integrity tests were written after the pilot, so the requested complete pre-pilot pipeline freeze was **not achieved**. These ordering deviations limit the strength of the procedural audit even though the numerical results are reproducible; they are not concealed as a clean pre-exposure test.

An initially empty task-local directory re-exported the pinned inputs and rebuilt every likelihood and posterior in **167.9 seconds**, reproducing the score seal exactly. Independent source replay in that directory reproduced the grade receipt byte for byte. Commands and source locations are in [REPRODUCE.md](../results/b2_p0_independent_reconstruction_20261030/REPRODUCE.md); compact seals and the ignored-bulk size/SHA-256 manifest are in the same results directory. The source replay uses the copied unchanged key generator solely for RNG consumption and input verification. No historical answer, origin map, book evaluator cache, native solver, raw Eye input or hash, sibling campaign output, or new P0 case was used.

Start was recorded at **2026-10-30 03:36:56 UTC**; checkpoints and per-case monotonic durations are recorded. The initial monotonic reading was not captured, so UTC elapsed under the supplied no-sleep assumption is a proxy rather than an independently measured awake clock. One computational worker and one numerical thread were used. All task writes are repository-local; no game, account, external post, process intervention, power or system setting change occurred.

NEXT: Independently verify the saved selected witnesses and residual ciphertext-equivalence certificates for the ten replayed synthetic cases, retaining the existing P0 seal and no-Eye scope.
