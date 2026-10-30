# Support–lateness trade-off — step397, October30,2026

**FRONTIER_ADMITS under the requested eight-arm rule; no readable unknown text appeared or was sought.** Support loss is not an unavoidable price of late equality returns. An explicit plain-K0 construction with a common shuffle and exactly eight swaps per letter has no early returns and maximal closing-triangle support. The empirical density formula passes 8/8 saved arm medians, but an occupancy-only ablation also passes 8/8. Thus this is an admitted region and a design specification, **not an established necessary trade-off law**, a nine-body cipher model, a cipher SIGNAL or recovery credit.

The predeclared Stage1 power check fails: 6/8 negative LF4 density differences, below 7/8. All decomposition below is exploratory; neither the reader-density hypothesis nor its proposed causal attribution is accepted.

## Saved-packet census and decomposition

The protocol was written before opening packet records. There are 816 original/own-null scalar rows from 88 source groups: step370 pilot8/main32, step381 pilot8/main32, and step386 pilot8. Step386 has no main; none is invented. Step370 contributes K0/LF4/TC4, step381 K0/LF4/TC4–7, and step386 both baselines plus all four autokeys. Engineering rehearsals are excluded. All ten packet/score streams authenticate against their committed manifests. E8/S2 are independently recounted; the unchanged step380 triangle-counter AST is checked.

[GROUPS.csv](../results/support_lateness_tradeoff_20261030/GROUPS.csv) records every E8, S2, support, selected overlap L, density and rho1–16; [ARM_SUMMARY.csv](../results/support_lateness_tradeoff_20261030/ARM_SUMMARY.csv) includes every own-null median. Rho_k means the probability a noninitial within-body position repeats a face among its previous at-most-k positions. It is a union event, not the mean of k pairwise lag probabilities. The best-support triangle is selected, ties by longest overlap then original iteration order, as preregistered.

|Cohort/arm|n|No triangle|Median support|Median L|Median positive-triangle density|Whole-body rho8|
|---|---:|---:|---:|---:|---:|---:|
|370/main/K0|32|1|25|32|0.7879|0.1346|
|370/main/LF4|32|3|22.5|28|0.8000|0.1434|
|370/main/K0_NULL|32|1|25.5|33|0.7879|0.1292|
|370/main/LF4_NULL|32|3|24.5|30|0.8125|0.1341|
|381/main/K0|32|0|24|32|0.7703|0.1434|
|381/main/LF4|32|3|22.5|28.5|0.7931|0.1405|
|381/main/TC4|32|2|22|28.5|0.7899|0.1390|
|381/main/TC5|32|3|22|28.5|0.7931|0.1375|
|381/main/TC6|32|2|22|28.5|0.8038|0.1410|
|381/main/TC7|32|1|23|28.5|0.8000|0.1370|
|386/pilot/K0|8|0|25|32|0.7823|0.1405|
|386/pilot/LF4|8|0|24|28.5|0.8596|0.1370|
|386/pilot/AS8|8|4|10|12|0.8413|0.0909|
|386/pilot/LC8|8|2|22.5|26.5|0.8868|0.1081|
|386/pilot/EQ8|8|1|22|27|0.8214|0.1169|
|386/pilot/CW8|8|2|22|27|0.8360|0.1051|

For positive-support matched pairs the exact identity is `log(S_arm/S_K0)=log(L_arm/L_K0)+log(delta_arm/delta_K0)`. Shares divide the mean signed component by the mean signed support gap. A share above100% means the other component compensates; it is not an unsigned attribution probability. Zero-support cases have no invented log or density and remain in all support medians/no-triangle counts. These are separately selected best triangles, not the same positional witness under a causal intervention.

|Exploratory comparison|Positive pairs / all|Mean log support|Mean log length|Mean log density|Length share|Density share|
|---|---:|---:|---:|---:|---:|---:|
|LF4_step370_main|29/32|-0.083975|-0.103281|+0.019306|123.0%|-23.0%|
|autokey_step386_pilot|23/32|-0.092888|-0.155578|+0.062690|167.5%|-67.5%|

LF4 therefore has a descriptive 123.0% length contribution with a 23.0% density offset in step370 main, conditional on29 positive pairs; 3 pairs have zero support. The four autokeys pooled have167.5% length and a67.5% density offset across23/32 positive arm/group pairs, with9 zero-support pairs. Those four arm rows reuse the same eight source groups and are not32 independent plants. Per-arm shares and all null decompositions are retained in the CSV/JSON, without inferential claims after the power failure.

## Exact toy theory and controls

[THEORY.md](../results/support_lateness_tradeoff_20261030/THEORY.md) derives the full visited-set recurrence for K0, LF4 with an ordered k-swap core, and AS lag2/3. K0 support is occupancy of the **quenched-key read-face walk**, not automatically iid uniform occupancy. State includes the accumulated permutation and visited mask; LF4 additionally needs input history/previous face, and AS needs its register. Pair-state recurrence gives the pooled early2/total8 return analogue. The full exact support PMFs, conditional equality-kernel alignment statistics and independent simulation errors are retained.

All N6–9 × A2–4 combinations are crossed with six arms in two explicit finite uniform named-key families: **144 cells, 355,558,830 exact key/word cases and 14,400,000 independent simulation draws**. Every A^8 common word and every declared legal key is enumerated. Each cell has100,000 inverse-site simulation draws; support mean, local-repeat mean and pooled-return ratio each lie within3 estimated standard errors. Maximum z is2.796174; zero numerical FAILED_CONTROL cells. The entire primary72-cell output reproduces byte-for-byte from a fresh compilation, and the complete packet census reproduces byte-for-byte.

The primary toy family uses a rotation plus binary tape selectors and deterministic full-core ejection. Review identified that completion may add one transposition. A separately sealed **raw-eight-swap legal-key companion** therefore uses four selectors per letter, rejects exactly all raw full-core illegal banks, and averages uniformly over all17–170 remaining keys per size cell. It passes all72 controls too. AS alone retains its specified context ejection. This companion was not used to refit the sealed frontier. Neither finite prior is uniform on every possible legal S_N action bank; the general recurrence is exact for those banks, but no full-bank numerical census is claimed.

The first constructive N9 assertion used full-window E8 where the toy metric is early2/total8; that engineering assertion was corrected with the physical witness unchanged. Its full-window E8 is1 and its toy early fraction is0. The N83 controls use the correct full-size32-tick denominator. [CONSTRUCTIVE_CORRECTION.json](../results/support_lateness_tradeoff_20261030/CONSTRUCTIVE_CORRECTION.json) preserves the distinction.

## Frozen predictor and saved-arm transfer

Before Stage3 read saved-arm rows, the36 exact K0/core8, LF4/core1 and LF4/TC8 primary toy cells froze this one formula, all constants, and relative tolerance±15%: `delta_hat = B(N,L) * (1.026708926 + 0.059450249 E - 0.330419440 rho)`, where `B(N,L)=[N-(N-1)((N-2)/(N-1))^(L-1)]/L`. B is the independent no-adjacent-repeat occupancy reference, not an assumed K0 transition law. No clipping, full-size fitting or tolerance adjustment occurred. Training normalized RMSE is0.010730. Historical full-size LF4 is the TC8 reader dose; the low-core LF4/core1 training cell is explicitly a toy dose, not a relabelled historical baseline.

Toy E is early2/total8 and rho is suffix-local rho2; transfer uses E8 and whole-body rho8. This scale/window transfer and selection of best detected triangles are assumptions tested empirically, not exact consequences of the recurrence. For each held-out original arm, median observed positive-triangle density is compared with median group prediction at that group’s L. Zeros are counted separately. Stage1 necessarily exposed these saved data as requested, so this is a sealed toy-only transfer test, **not blind fresh validation**.

|Held-out arm|Positive triangles / groups|Observed median density|Predicted median|Relative error|Hit|
|---|---:|---:|---:|---:|---|
|TC4|30/32|0.789916|0.849674|7.03%|True|
|TC5|29/32|0.793103|0.854344|7.17%|True|
|TC6|30/32|0.803846|0.850391|5.47%|True|
|TC7|31/32|0.800000|0.854741|6.40%|True|
|AS8|4/8|0.841346|0.878218|4.20%|True|
|LC8|6/8|0.886752|0.888856|0.24%|True|
|EQ8|7/8|0.821429|0.878446|6.49%|True|
|CW8|6/8|0.835979|0.878654|4.86%|True|

**PASS:8/8**, exceeding the required6/8. All8 own-null diagnostic medians also hit. This predicts density conditional on triangle existence and L; it predicts neither existence nor L. Post-test ablations, with no regrading, give8/8 for B alone and8/8 after dropping E without refitting. The ±15% test therefore does not identify a necessary lateness term, and cannot establish universal exclusion.

## Stage4: the admitted corner and a concrete stream requirement

Only here are the authorized published scalars used: E8≤.227, S2=66, and the six floors18/13/4/69/119/25. No Eye arrays, files, hashes, maps or fitted key were accessed. **The numerical Eye overlap lengths are not among the allowed scalar inputs**; the exact length-specific placement cannot be supplied under that input rule. Placement is therefore explicit in L, with synthetic design examples below. These table lengths are not asserted Eye measurements.

|Overlap L|Density needed for support25|Exact allowed overlap rho_(L−1)|Nominal fitted whole-body rho8 ceiling at E=.227|
|---|---:|---:|---:|
|25|1.000000|0.000000|-0.304080|
|28|0.892857|0.111111|0.011830|
|30|0.833333|0.172414|0.187014|
|32|0.781250|0.225806|0.340062|
|34|0.735294|0.272727|0.474882|
|40|0.625000|0.384615|0.797326|

The exact single-stream criterion is `support = L - (L-1) rho_(L-1) >=25`, with repeat rates measured **inside the actual aligned overlap**. At L=32 this means density≥25/32=.78125 and rho31≤7/31=.225806. Overlap rho8≤.225806 is necessary but not sufficient. A period-nine control has rho8=0 and only9 distinct faces in32 ticks. A concrete next-arm specification is a guaranteed aligned window of at least32 ticks, at least25 visited read-face origins within it, and control of long-lag revisits through the whole window, combined with post-fork relative fixed faces absent from the early read orbit. A low whole-body rho8 alone is inadequate.

The fitted nominal L32 rho8 ceiling is.340062, but the −15% density tolerance gives a negative ceiling there: the predictor supplies no robust sufficient guarantee for L32. That does not exclude the corner; direct visited-set guarantees and the explicit construction do. At L34 the fitted lower15% edge barely admits rho8≤.003131. These are operational predictor placements, not confidence bounds or universal constraints.

For a physical counterexample, Q is an83-cycle; all readers are even sites. T0 is identity, T1/T2 rotate the first10 origins by2/4. Each T1/T2 takes exactly8 swaps; identity tapes are padded with cancelling pairs. Every action sends read origins to odd sites, giving universal no-double legality. Three synthetic streams fork then repeat token0. Their common32-tick words have support32, density1, zero conflicts and zero local repeats at every lag; every pair has E8=0. Independent deck and inverse-site engines agree. The three-body return count happens to be66; it is **not** the nine-body S2 experiment. No claim is made that this witness supplies the other five structure floors or the frozen natural-source prior.

**Source-side heavy repetition with plain K0 escapes a mandatory trade-off:** repeated input traverses a long read orbit rather than repeating a face, while the relative permutation has no fixed face along the early segment and does have fixed faces later. The construction proves possibility and also lies just outside the frozen predictor’s15% band (15.67% relative error at rho8=0); it escapes the fitted empirical law as well as any mandatory trade-off. How often a natural repeated source and the historical random-key prior enter this region remains unmeasured.

## Delivery and boundaries

Start UTC2026-10-30T00:37:50Z. CLOCK.jsonl records before-stage/checkpoint times under the14,400-second cap, conservatively charging UTC elapsed on the owner-described nonsleeping Mac. The primary Stage2 enumeration checkpoint precedes the toy-only frontier seal; the separate constructive-control correction and raw-eight-swap companion finished later without changing that seal or the saved-arm grade. One serial worker and numerical thread were used; all helpers have exited. PRIORITY.json records inherited initial priority and the own-verifier nice attempt. The unqualified python executable was absent, so all scientific commands use the provided venv interpreter explicitly. Delivery review found that initial clang calls inherited system TMPDIR, so compiler intermediates may have used automatic temporary files outside the requested generated area; exact paths were not inspected. common397 and reproduction instructions now pin temporary/cache locations inside the task, and final verification repeats under those settings. TEMP_SCOPE_CORRECTION.json records this execution-scope deviation.

All packet/score/source inputs and historical receipts remain unchanged. Only this new task directory, this note and the step397 pending handoff are written. Shared ledgers/maps/README/AGENTS are untouched; lane1 owns integration. No live output of349/373/377/384/388/389/390/391, private fixture/historical answer, game/save/login, package install, source download, external research post/contact, other-process intervention, persistent setting change, or power/event log was accessed. No unknown-key recovery or actual-input run was attempted; the98% plus certified-equivalence owner gate is unchanged and untested.

[Protocol](../results/support_lateness_tradeoff_20261030/PROTOCOL.json), [exact recurrences](../results/support_lateness_tradeoff_20261030/THEORY.md), [sealed law](../results/support_lateness_tradeoff_20261030/FRONTIER_SEALED.json), [held-out receipts](../results/support_lateness_tradeoff_20261030/HELDOUT.json), [placement](../results/support_lateness_tradeoff_20261030/PLACEMENT.json), [physical witnesses](../results/support_lateness_tradeoff_20261030/CONSTRUCTIVE.json), [fresh reproduction](../results/support_lateness_tradeoff_20261030/REPLAY.json), and [commands](../results/support_lateness_tradeoff_20261030/REPRODUCE.md).

NEXT: Test a frozen long-read-orbit K0 source arm on fresh nine-body synthetic plants, targeting all six floors while preserving late equality returns.
