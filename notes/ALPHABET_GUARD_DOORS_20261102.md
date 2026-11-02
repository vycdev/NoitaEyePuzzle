# Alphabet and guard doors — step 882, lane 3

No readable unknown text appeared or was sought. **Part A: K_SUFFICES. Theory: BOUND_EXTENDS. Part B: ESCAPE_A.** Synthetic-only generator comparison, using the existing 879/K0 implementation, not the concurrent 881 rebuild. No raw Eye read/hash, Eye key fit, recovered plaintext/key, cipher SIGNAL or recovery-gate credit. The owner’s 98% plus proven-equivalence gate remains unchanged and unused.

Start **2026-11-02T05:37:11Z**; all UTC elapsed is charged awake on the never-sleeping Mac. At most two numerical workers, one thread per numerical library. Main A 891.04s plus delay-zero report 518.32s; main B 550.06s; conservative combined mains including that report **1959.42s <2700s**. Stages and checkpoints: [CLOCK.jsonl](../results/alphabet_guard_doors_20261102/CLOCK.jsonl); [TIMING.json](../results/alphabet_guard_doors_20261102/TIMING.json).

## Part A: rotating names on byte-identical tapes

The 879 pilot is not pooled. Replaying its language-stratified whole-tuple K_SUFFICES alternative gives power **1.00 (2000/2000)**. Its K/W LATE5 counts were F0 SB3L15/18, F0 FSL7/6, F1 SB3L28/31, F1 FSL25/18, each n128. W_NEEDED stays live without its former power gate; first-match rules are FAILED_CONTROL, INCOMPLETE, TAPE_ONLY, K_SUFFICES, W_NEEDED, TAPE_MIXED. F0 is historical TC109, F1 is +1; B1, FIFO3, both texts and the core-8 prior are unchanged. Fresh1024 paired draws/cell, own K-N1 nulls512. [A_POWER.json](../results/alphabet_guard_doors_20261102/A_POWER.json); [VERDICT_A.json](../results/alphabet_guard_doors_20261102/VERDICT_A.json).

|Frame/text|K-N1 LATE5/CMm5/S2 median|W-N1 LATE5/CMm5/S2 median|K vs K-N0 paired p|K vs own null paired p|
|---|---:|---:|---:|---:|
|F0 SB3L|96/28/87.00|92/32/87.00|1.262e-29|1.137e-13|
|F0 FSL|77/6/77.00|75/3/77.00|6.617e-24|7.276e-12|
|F1 SB3L|271/48/82.00|259/43/83.00|2.636e-82|5.094e-41|
|F1 FSL|159/12/73.00|158/12/74.00|4.462e-45|1.034e-25|

S2 entries above are medians, event counts are out of1024. K and W were built once per draw/frame; N0/N1 tape identity is asserted in generation and independently audited in8192 main groups. Full N0/N1, null and EN/FI metrics are in [MAINA_COMPACT.json](../results/alphabet_guard_doors_20261102/MAINA_COMPACT.json) and the full-table receipt. The label is a conditional naming/tape contrast, not identification of K0 as the Eye cipher.

### K at its own delay, G(0,3), report only

|Frame/text|n|LATE5|CMm5|S2 median|G2/G4 mean|active/selected guards mean|own-null LATE5/n|
|---|---:|---:|---:|---:|---:|---:|---:|
|F0 SB3L|512|56|18|87.00|18.64/14.70|27.287/1.061|2/256|
|F0 FSL|512|41|2|76.00|19.50/14.26|27.721/1.062|0/256|
|F1 SB3L|512|145|22|81.00|17.76/13.18|26.490/0.861|0/256|
|F1 FSL|512|98|6|71.00|18.22/12.96|26.121/0.959|0/256|

Every requested cell was built. No zero is substituted for NOT_BUILT. These rows have no separate generator label. [DELAY0_COMPACT.json](../results/alphabet_guard_doors_20261102/DELAY0_COMPACT.json).

## Theory and the guard distinction

With iid letters, transport at lag g uses letters t−d through t+g−1−d. The late reader has fresh a[t+g]; when g≤d or w>d the stationary early reader has an independent uniform letter outside that transport. Thus p[g]=h[g]/A², including gaps2 and3 for all three selected low-delay cells. At reset the earlier slots are unset; the first d+1 clocks cannot simply be declared stationary. The residue/site DP counts every such clock separately, as does the million-draw G(0,3) native kernel.

Tiny direct-word checks: 2016, maximum error 5.55e-17. Exhausting **46656 legal N5/A2 keys**, all256 length8 words and all five settings finds zero finite-bound failures for w>d. G(1,1) legitimately leaves it (6624 failures); G(2,2) has no failure in this finite census, without a universal claim.32 full-size keys per alphabet/route/setting,64 iid packets/key, pass the real encoder comparison; W maximum aggregate Monte Carlo |z|=1.893. Native/Python finite-kernel maximum error 2.49e-14. [THEORY.json](../results/alphabet_guard_doors_20261102/THEORY.json); [TINY_BOUND_EXHAUSTIVE.json](../results/alphabet_guard_doors_20261102/TINY_BOUND_EXHAUSTIVE.json).

The complete1000(4A−83)/A² inequality passes every requested w>d check. The stationary independence identity is proved; that full finite coefficient is checked rather than claimed as a new universal theorem here. A rigorous conservative reset bound follows by summing four-clock bank-set windows beginning at t=d+1: **2E[G2]+E[G3] ≥ (1000−9(d+1))(4A−83)/A²**. At A27 it is33.99/33.68/33.37 for d0/1/2, and at A30 it is40.74/40.37/40.00, all still above the box maximum31. This removes the claimed low-delay loophole without silently dropping startup.

Bonferroni gives **3h1+2h2+h3≥4A−83** for the raw bank chain (all16 binary-window patterns checked), and the corresponding finite raw-return checks pass. **Selected guards are not G1**:27/32 tiny keys have different exact expectations; one has raw G1=1 but selected redirects=.859375 over five clocks. The stronger direct guarded census covers **186624 keys**, all256 words and five settings; replacing G1 by selected redirects also has no tested w>d violation, but equality with raw G1 is false and no general guard-aware kernel proof follows. The guard changes the read site to spare; the unchanged action then transports that different emitted face. It does not change the saved action tape. Active guards, selected redirects and raw bank returns are reported separately. [GUARD_RECHECK.json](../results/alphabet_guard_doors_20261102/GUARD_RECHECK.json); [TINY_GUARD_BOUND_EXHAUSTIVE.json](../results/alphabet_guard_doors_20261102/TINY_GUARD_BOUND_EXHAUSTIVE.json).

## Text-free kernel search and frozen laws

Every setting uses one million independent natural bank/action draws and exact finite-reset G(0,3) raw-bank expectations. W never redirects, so its kernel is the physical output kernel. GUARD uses the unredirected candidate-bank kernel for screening; its physical guarded-output mass is not inferred from that raw mass. All search inputs are the fixed box and frozen grid, never text, ciphertext or an Eye map. Screens use16 keys/law;12 leaders/A are checked on128 fresh keys with spectra2–12. [KERNEL_GRID.json](../results/alphabet_guard_doors_20261102/KERNEL_GRID.json); [KERNEL_SELECTION.json](../results/alphabet_guard_doors_20261102/KERNEL_SELECTION.json).

|A / arm|natural hits /1,000,000|95% upper mass|95% lower cost bits|best/closest sampler bits|mean gaps2/3/4|in box|G4 cap at G2=8|
|---|---:|---:|---:|---:|---:|---|---:|
|21 ALPHA|282|0.000316903|11.624|24.757|3.235/6.936/31.701|True|60.658|
|22 ALPHA|86|0.000106208|13.201|34.445|4.935/12.642/20.648|True|50.522|
|23 ALPHA|21|3.21006e-05|14.927|36.947|6.314/10.546/24.410|True|41.941|
|24 ALPHA|2|7.22467e-06|17.079|37.342|7.544/13.466/18.326|True|34.640|
|25 ALPHA|0|3.68887e-06|18.048|95.188|8.336/13.714/17.642|False|28.399|
|26 ALPHA|0|3.68887e-06|18.048|42.111|8.130/17.448/13.092|False|23.044|
|27 GUARD|0|3.68887e-06|18.048|52.285|5.908/10.832/18.400|True|18.433|
|30 GUARD|0|3.68887e-06|18.048|141.259|6.251/6.258/17.652|False|8.007|

Zero hits give a sampling upper bound, not infinite cost. The second cap is869’s stationary/finite-opportunity guide; actual low-delay selection uses the startup-corrected kernel. [MASS_SUMMARY.json](../results/alphabet_guard_doors_20261102/MASS_SUMMARY.json); [BOUND_ARITHMETIC.json](../results/alphabet_guard_doors_20261102/BOUND_ARITHMETIC.json).

Banks have uniformly shuffled cyclic gap multisets and a uniform phase. ALPHA parameters are counts n2,n5 (n3 fixed by total83), plus an action-support mode; GUARD parameters are n1,n2,n3, plus that mode, with a final residual gap. The original K0P eight-swap proposal and support are retained. Mode1 additionally rejects every cross-bank transposition. On a K bank with an adjacent bank edge, that mode has empty legal support: preserving the bank leaves S[R] containing some fixed reader, contradicting that letter’s K legality. Capped construction failures are NOT_BUILT, excluded from candidate means and never counted as zero kernels.

Price is log2 of the product of both alphabet menus plus Σletters log2(proposed/accepted), with128 accepted actions/letter in confirmations. It is a proposal-prior price conditional on the declared bank/support law, not full key entropy or recovered bits. Both language alphabets must qualify for a bilingual arm. ALPHA freezes A22 gap counts (n2=1,n3=6,n5=3), A23 (n2=2,n3=5,n5=0), both mode0, at34.445/36.947 bits. GUARD A27 has a52.285-bit box law; A30’s closest point costs141.259 bits and misses G4. The GUARD arm therefore stops NO_KERNEL and is never text-graded. The best≤64-bit guard frontier and all spectra2–12 are in [KERNEL_COST_FRONTIER.json](../results/alphabet_guard_doors_20261102/KERNEL_COST_FRONTIER.json) and [KERNEL_BEST.json](../results/alphabet_guard_doors_20261102/KERNEL_BEST.json).

## Folding alone, controls and pilot

English: J→I,Q→K,X→S,Z→S, yielding A23 including space. Finnish: B→P,C→K,F→V,Q→K,W→V,X→S,Z→S,Å→O, yielding A22 including space. The fold is applied after source construction, before encryption, on the same parent draw/book index as A27/A30. It preserves every old equality and adds ties; no per-packet choice. No24 rejection is rerun: **0/128 joint pilot draws rejected**. Added equal-position pairs per packet average SB3L EN/FI484.36/199.22 and FSL451.36/236.83. [FOLD_REPORT.json](../results/alphabet_guard_doors_20261102/FOLD_REPORT.json).

The unchanged passage detector excludes identity maps, so its direct-plaintext R/J/M are all zero for parents and folds and do not measure map preservation. The meaningful cipher comparison is below. Folding alone lowers the short gaps but does not create the target gap4 concentration; NAT’s selected-window JOINT51 forecast is at most1/128 (<2%), so it receives no main. R/M can fail the map: at G33, NAT SB3L median M falls from REF12 to11; FSL median M9 already fails both. Full per-packet map-failure counts are recorded, not hidden by JOINT51.

|Pilot cell/text|n|LATE5/CMm5/JOINT51|S2 median|R/J/M medians|largest/passages medians|G2/G4 mean|
|---|---:|---:|---:|---:|---:|---:|
|REF SB3L|128|43/5/1|83.00|385.00/115.00/12.00|5.00/15.00|18.39/13.82|
|REF FSL|128|15/1/0|74.00|327.00/110.00/9.00|4.00/12.00|19.17/13.82|
|NAT_G0W3 SB3L|128|34/5/0|84.00|368.00/114.00/11.00|5.00/15.00|16.77/12.13|
|NAT_G0W3 FSL|128|19/1/1|75.00|325.50/108.00/9.00|4.00/11.50|16.92/12.62|
|NAT_G3W3 SB3L|128|25/4/0|85.00|375.00/114.00/11.00|5.00/15.00|16.30/12.05|
|NAT_G3W3 FSL|128|15/0/0|79.00|333.00/109.00/9.00|4.00/13.00|17.11/12.30|
|ALPHA_G0W3 SB3L|128|33/4/12|83.00|364.50/112.50/11.00|5.00/15.50|5.74/22.15|
|ALPHA_G0W3 FSL|128|16/0/5|81.50|305.50/106.00/8.00|4.00/11.00|6.00/21.53|
|ALPHA_G3W3 SB3L|128|24/8/8|86.00|381.00/114.00/12.00|5.00/16.00|5.58/21.91|
|ALPHA_G3W3 FSL|128|12/0/6|81.00|315.00/108.00/8.00|4.00/12.00|5.85/21.98|

All w2/3/4 SB3L pilot rows, first failing clauses, raw bins and language splits: [PILOT_COMPACT.json](../results/alphabet_guard_doors_20261102/PILOT_COMPACT.json). Selection is by LATE5, then CMm5, then smaller w, never by JOINT51: ALPHA chooses w3; NAT chooses w4. Only ALPHA G03 and G33 reach the2% main forecast floor. Whole-tuple language-stratified power is1.00 under measured pilot rates. The corrected two-worker time forecast is675.236s; its initial serial/two-worker bookkeeping error and unchanged power are retained in [REPAIRS.json](../results/alphabet_guard_doors_20261102/REPAIRS.json).

The A22/A23 codec and separate inverse-location decoder pass128 full-size keys for each alphabet, law and G02/G03/G04/G33 cell:2048 key/cells,2,103,296 characters, zero adjacent doubles.72 real source→key→codec→decoder→observer→recount/null→final-label controls pass. All eleven faults reach FAILED_CONTROL: fold after encryption; per-packet fold; omitted startup value; sampler text access; counted-but-unapplied guard; omitted grid price; capped closure; W bank edge; dropped S2 in JOINT51; one-sample shared-reference test; grading after NO_KERNEL. All nine Part B labels, including empty selection, are exercised on saved count fixtures. [B_CONTROLS.json](../results/alphabet_guard_doors_20261102/B_CONTROLS.json).

## Fresh main

**ESCAPE_A**. Fresh1024 per selected cell/text and REF, own759-channel nulls512; books rotate exactly as759. The own null keeps its carrier’s ancestry, protected blocks/openings, histograms and no-doubles channel. No pilot row is pooled. First-match labels and rules were fixed before main. [VERDICT_B.json](../results/alphabet_guard_doors_20261102/VERDICT_B.json).

|Cell/text|LATE5|CMm/CMm5|JOINT51|S2 median|raw bins1–5 medians|E8 median|Omega median / placement|R/J/M medians|largest/passages|raw/merged closures|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|ALPHA_G0W3 SB3L|237|78/24|83|87.00|5.00/13.50/25.00/40.50/19.00|0.226|0.409 / 0.637|372.00/114.00/11.00|5.00/15.00|23.00/7.00|
|ALPHA_G0W3 FSL|168|19/7|59|77.00|3.50/8.00/25.00/37.00/19.00|0.170|0.414 / 0.646|314.50/107.00/8.00|4.00/12.00|15.00/7.00|
|ALPHA_G3W3 SB3L|173|58/28|43|90.00|5.00/14.00/25.00/41.00/20.00|0.234|0.411 / 0.666|372.00/114.00/11.00|5.00/15.00|26.50/7.00|
|ALPHA_G3W3 FSL|131|20/10|53|79.00|4.00/9.00/25.00/38.00/20.00|0.184|0.415 / 0.670|315.00/107.00/8.00|4.00/12.00|18.00/7.00|
|REF SB3L|283|101/41|6|82.00|4.00/14.00/23.00/39.00/19.00|0.234|0.403 / 0.600|375.00/113.00/11.00|5.00/15.00|24.00/7.00|
|REF FSL|167|13/5|2|74.00|3.00/8.00/23.00/36.00/19.00|0.171|0.411 / 0.645|320.50/108.00/9.00|4.00/12.00|18.00/7.00|

|Cell/text|mean gaps2–12|G2≤5 / G4≥26 / box / JOINT51 counts|p vs REF|p vs own null|LATE5 / REF LATE5|
|---|---|---:|---:|---:|---:|
|ALPHA_G0W3_SB3L|5.65/11.42/22.50/6.97/8.34/12.87/15.51/8.40/10.06/12.20/12.56|583/329/351/83|2.2618e-19|7.597e-16|0.23145/0.27637|
|ALPHA_G0W3_FSL|5.69/11.54/22.25/6.85/8.25/12.51/15.62/8.30/10.12/12.22/12.56|577/318/356/59|3.672e-16|2.2949e-11|0.16406/0.16309|
|ALPHA_G3W3_SB3L|5.63/11.40/22.66/6.85/8.32/12.90/15.48/8.59/9.93/12.32/12.63|578/349/340/43|2.0472e-08|1.9833e-08|0.16895/0.27637|
|ALPHA_G3W3_FSL|5.54/11.55/22.34/6.84/8.26/12.87/15.58/8.10/9.99/12.18/12.38|585/328/351/53|2.2541e-14|2.9283e-10|0.12793/0.16309|

Shares above are single-packet counts/1024, not products of marginal shares. p values are one-sided Fisher exact tests of two2×2 count tables; REF is a sampled group, never a fixed known probability. A source draw is paired across arms; this is the declared two-sample count comparison, not a universal cipher-origin probability. The label needs JOINT51≥2%,≥4×REF, both p<.002 and LATE5≥half REF. Full raw-bin means/distributions, exact closure distributions, nulls, first failing clause and EN/FI splits are preserved in [MAINB_COMPACT.json](../results/alphabet_guard_doors_20261102/MAINB_COMPACT.json) and [FULL_TABLES.json](../results/alphabet_guard_doors_20261102/FULL_TABLES.json).

|Cell/text/language|n|LATE5/CMm5/JOINT51|S2 median|G2/G4 mean|R/J/M medians|
|---|---:|---:|---:|---:|---:|
|ALPHA_G0W3 SB3L en|512|130/6/55|86.00|6.26/24.32|372.50/114.00/11.00|
|ALPHA_G0W3 SB3L fi|512|107/18/28|88.00|5.04/20.68|372.00/114.00/11.00|
|ALPHA_G0W3 FSL en|512|81/5/31|76.00|6.33/24.07|317.00/108.00/8.00|
|ALPHA_G0W3 FSL fi|512|87/2/28|77.00|5.04/20.42|311.00/106.00/8.00|
|ALPHA_G3W3 SB3L en|512|97/13/29|89.00|6.16/24.29|370.00/114.00/11.00|
|ALPHA_G3W3 SB3L fi|512|76/15/14|90.50|5.11/21.03|373.00/114.00/11.00|
|ALPHA_G3W3 FSL en|512|55/4/27|79.00|6.02/24.30|315.50/108.00/8.00|
|ALPHA_G3W3 FSL fi|512|76/6/26|79.00|5.06/20.38|315.00/107.00/8.00|
|REF SB3L en|512|136/23/3|83.00|17.83/13.06|374.50/114.50/11.00|
|REF SB3L fi|512|147/18/3|82.00|19.75/14.24|376.00/113.00/11.00|
|REF FSL en|512|81/3/1|75.00|16.85/12.94|318.50/107.00/9.00|
|REF FSL fi|512|86/2/1|73.00|20.30/14.08|321.00/108.00/9.00|

## Recount, interpretation and exposed choices

Sixteen balanced blocks per cell (eight/language) and every fresh CMm5 and JOINT51 corner are separately recounted with previous-occurrence windows, BFS components and oriented all-nine-body cycles. Every physical parent already passes the separately written inverse decoder. All packet graphs are additionally audited for nine-body cycles. Tables and verdicts are rebuilt once from saved rows. This is one author with separate implementations and shared pinned definitions, not blind independent authorship. [RECOUNT_ALL.json](../results/alphabet_guard_doors_20261102/RECOUNT_ALL.json); [FROZEN_CODE_RECHECK.json](../results/alphabet_guard_doors_20261102/FROZEN_CODE_RECHECK.json).

**Post hoc/exposed:** the gap box,2% floor and43-bit limit were chosen with the Eye exposed; the alphabet and guard doors came from reading the bound with the Eye’s19 in hand. Repeating Part A was decided after seeing879’s pilot, which is why only fresh draws count. Pilot-only window selection precedes the fresh main. Books and Eye-derived source sites are reused; a generator escape does not identify a cipher, plaintext, actual language alphabet or a full Eye-map fit. FSL R/M failures and other card failures remain material.

Dropping a letter removes **30.11 nominal action bits/letter**: EN27→23 removes120.44 nominal bits; FI30→22 removes240.88. None is recovered information. Folding loses distinctions and adds equalities; these experiments do not determine whether the original messages used either alphabet.

The targeted IDEAS/map check finds the nearest prior size result in [HOMOPHONES.md](HOMOPHONES.md#complete-partition-eligibility-and-a-24-class-bound), map node `recency-depth-one`: at most24 **observed classes** under a different fixed-pool recency model, not a bound on a language’s full alphabet and not proof of24-class attainability. The October12 [small-alphabet plan](SMALL_ALPHABET_DECK_PLAN_20261012.md) explicitly selected EN27/FI30. [DICE24 step586](DICE24_LANGUAGE_SPLIT_20261030.md) also used A27/A30 despite its name. This scoped ledger/map check found no prior A23/A22 fold study.

The planner applies family-score changes after review; no shared ledger/map/AGENTS file is edited here. All retained task artifacts, study temp/cache and bulk are repository-local; historical dependencies and other clones are read-only. Initial shell compiler TMPDIR was inherited rather than explicitly pinned, so strict transient-write compliance is qualified in REPAIRS. No private fixture, historical answer artifact, game/saves, login, install, contact, external research post, other-process intervention, power/system setting or event-log access occurred. The requested Git push publishes only task-owned code, compact receipts and the pending handoff.

Unbuilt follow-ups; none started:

1. Derive an exact physical guard-aware finite-reset return kernel including spare-site redirection and validate it exhaustively.
2. Replicate the frozen alphabet law and identical-tape contrast on sources without Eye-derived equality sites and untouched books.
3. Predict folding’s effect on R/J/M and lost isomorph passages before encryption, with a fresh source-only validation set.
4. Give the bank-and-support law a complete description code, separating its bank-law cost from conditional action rejection cost.

NEXT: Derive and exhaustively validate the physical guard-aware finite-reset return kernel, including spare-site redirection.
