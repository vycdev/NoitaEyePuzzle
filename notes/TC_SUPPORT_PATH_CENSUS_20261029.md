# Relative support through saved TC source paths — step 183

**Completed synthetic census; no readable text appeared or was sought.** Both transient reader coupling and later unequal-letter updates matter to the first-fork plateau comparison, as demonstrated by separate exact calculations below. This is a description of saved source/key paths and a conditional shared-iid law, not an Eye fit, a run-probability law, a source-family obstruction, or recovery credit.

Owner/orchestrator Tier 1, conservative start 2026-10-29 16:17:09 UTC, three-hour measured-awake cap. On the owner-described never-sleeping Mac, UTC elapsed is conservatively charged as awake; monotonic timestamps and stage checks are in [CLOCK](../results/tc_support_path_census_20261029/CLOCK.jsonl). The revised pilot and complete selector/code were sealed at 16:20:40, full census completed 16:23:56, independent replay 16:24:12 UTC. One worker and numerical pools 1; no new source or cipher draws. Read-only overlap checks found the step164 first-fork analysis and step174 reachability census, neither of which this regrades. Historical results and the 98%-plus-equivalence recovery gate remain unchanged.

## Definition and proof

A physical deck D maps **site to physical label**. Emit D[r(a)], then pull D' = D∘U_a. These labels are not the site coordinates on which support is measured. For two decks, let Δ = D_left⁻¹∘D_right. Before an emission, equality D_left[r(a)] = D_right[r(b)] is exactly Δ(r(b)) = r(a). After that emission, Δ' = U_a⁻¹∘Δ∘U_b. If a=b, this is conjugation: support size and cycle type are unchanged. Unequal updates need not preserve either.

The first ciphertext mismatch has index d. Before it, the source prefixes agree and Δ is identity in these packets; source letters differ and output equality is false at d. **After** that update, the first-fork Δ is recorded; **before** each emission at lag ℓ=1…64, the position receipt records k, cycle type, the number of readers fixed by Δ across the whole alphabet, actual source equality and actual output return. It then records the support change caused by that emission's update. All 18,432 pairs have all 64 opportunities. The per-position and fork receipts are in ignored generated storage and enumerated in the [manifest](../results/tc_support_path_census_20261029/GENERATED_MANIFEST.json). The 121 cohort matches all 9,216 step164 fork rows exactly, including mismatch index, k and k restricted to F; no convention adjustment was needed.

For a fixed first-fork Δ, a uniformly iid shared source has M[i,j] = mean_a 1{U_a(i)=j}, v(i) = 1{Δ(i)=i}, w(i) = mean_a 1{r(a)=i}. At tick ℓ, the relative permutation is conjugated by the preceding shared actions, so p_ℓ = wᵀM^(ℓ−1)v. Each U is a permutation, hence M is doubly stochastic. Its finite action-orbit components are closed and irreducible: inverses of finite permutations are positive powers, so undirected action components are also directed communicating classes. The Cesàro mean on component C converges to its uniform stationary distribution, giving exactly Σ_C w(C)|Fix(Δ)∩C|/|C|. This proof needs no aperiodicity; it asserts a **Cesàro** limit, not an ordinary limit. Readers starting in F do not imply closure in F.

## Authentication and capability

Full packet and score files in the explicitly named lane2 and lane4 directories match every size, SHA256 and source manifest SHA256 in step174's [INPUTS](../results/tc_reader_reachability_census_20261029/INPUTS.json). The selection is exactly 256 TB3 confirmation originals per cohort, 128 English and 128 Finnish; every packet/score identity and each selected key and source digest are checked, with unique trials within cohort. Actions are reconstructed from the common S and all 16 ordered transpositions, verified as permutations and checked against universal no-double on all readers. No controls, TB6, duplicated stages, Eye arrays/table/cache, private fixture or historical answers were used.

The [capability receipt](../results/tc_support_path_census_20261029/CAPABILITY.json) covers 800 tiny Δ/action triples (all triples for N=2,3 and, for N=4, all Δ and second actions with the first action fixed), 564 direction-sensitive cases and 530 unequal support-changing cases, with shared conjugation checked in all 800. A four-site fixture with reader mass entirely in a three-site component has k=2, first-tick return probability 0, naive 1−k/4=.5, and exact Cesàro plateau 1/3; its shared-iid probabilities through tick five are 0, 0, .5, .25, .375. Sixty-two exhaustive short binary words match the matrix calculation, and separate physical-deck enumeration checks those same 62 words. Full and closed orbit fixtures pass. The first 16 manifest-order packets each exercised all 36 fixed-law curves and full trajectories in 11.23 seconds; the conservative full forecast was 359 seconds, comfortably within the cap. All pilot checks passed.

During implementation, an incorrect message-name order and an inverse-scatter check were caught and corrected, and a completed pilot initially failed while serializing a NumPy integer. A subsequent pilot passed. The first full pass was stopped before writing any census results because its implementation did not retain individual position records. The export was added, the pilot repeated, and the revised complete code, selector, verifier and aggregation branches sealed before the final full pass. The [preliminary seal](../results/tc_support_path_census_20261029/SEAL_PRELIMINARY.json) is retained; the controlling [seal](../results/tc_support_path_census_20261029/SEAL.json) reflects the revised run.

## Saved-path census

Across 512 packets and 18,432 pairs there are 1,179,648 available lag positions and 28,521 returns. Of 514,452 equal-source positions, 18,287 return; all equal updates preserve k and cycle type. Among 665,196 unequal-source updates, k increases 260,216 times, decreases 173,380 times, and stays the same 231,600 times; changes range from −7 to +31 sites. Equality at differing readers is evaluated with the full Δ(r(b))=r(a) test, not fixed-reader avoidance. First-fork support ranges 34–55, whereas mean support over the subsequent paths is about 79.9; k is a coordinate support count, not recovered key bits.

The table reports pooled pair-position counts. The last two columns are the **mean before-emission k** and the fixed-reader fraction across the entire alphabet; they are not return probabilities. Each bin has 18,432, 18,432, 36,864, 73,728 and 147,456 positions per cohort/language, respectively.

| Cohort/language | Lag | Returns | Unequal positions | Unequal support changes | Mean k | Fixed-reader fraction |
|---|---:|---:|---:|---:|---:|---:|
|121 EN|1–4|1,357|13,527|13,219|62.159|.2435|
|121 EN|5–8|848|7,453|6,014|77.124|.0691|
|121 EN|9–16|1,348|10,771|7,751|79.652|.0398|
|121 EN|17–32|1,423|35,921|22,690|81.283|.0205|
|121 EN|33–64|2,164|96,239|57,202|81.786|.0146|
|121 FI|1–4|1,416|13,620|13,248|62.245|.2400|
|121 FI|5–8|907|7,751|6,376|77.309|.0640|
|121 FI|9–16|1,272|10,901|7,659|79.780|.0367|
|121 FI|17–32|1,397|36,852|23,514|81.292|.0201|
|121 FI|33–64|2,155|97,709|58,333|81.802|.0144|
|141 EN|1–4|1,417|13,603|13,222|62.464|.2441|
|141 EN|5–8|1,035|7,850|6,140|77.288|.0669|
|141 EN|9–16|1,289|10,844|7,763|79.783|.0388|
|141 EN|17–32|1,379|37,241|23,625|81.288|.0207|
|141 EN|33–64|2,069|97,154|57,743|81.793|.0144|
|141 FI|1–4|1,303|13,703|13,366|62.377|.2399|
|141 FI|5–8|1,012|7,590|6,040|77.464|.0620|
|141 FI|9–16|1,208|10,365|7,401|79.906|.0355|
|141 FI|17–32|1,385|36,952|23,256|81.342|.0197|
|141 FI|33–64|2,137|99,150|59,034|81.789|.0145|

The full histograms of support, 119,406 distinct observed nontrivial cycle types, fixed readers, and equal/unequal support changes by stratum and bin are in generated/aggregates.json. Packet-weighted mean return fractions are .024211, .024234, .024377 and .023888 for 121 EN/FI and 141 EN/FI, respectively; corresponding packet means of k are 79.8754, 79.9185, 79.9259 and 79.9586. Each stratum has 128 packets with the same 2,304 positions, so these packet means equal pooled rates here. They are distinct summaries in the receipts, not independent observations: pair positions share keys and source texts.

## Fixed-key shared-iid comparison

The first four packets in file order of each cohort/language supply 16 predetermined packets, 576 first-fork states. Every selected key's action graph is one closed 83-site orbit, checked directly against every action. Therefore its exact Cesàro plateau happens to be 1−k/83; this equality follows from closure and uniform stationarity, not from an instantaneous reader-uniform assumption. Their mean plateau is .471051. A 41-site denominator is invalid because F is not closed.

| Lag | Mean exact iid p | Mean Cesàro plateau | Mean absolute finite-tick error | Maximum absolute error | Actual return fraction | Deterministic shared-path return fraction |
|---:|---:|---:|---:|---:|---:|---:|
|1|.472389|.471051|.078758|.220884|.111111|.376736|
|4|.455916|.471051|.063234|.183773|.083333|.489583|
|8|.460833|.471051|.051063|.144052|.039931|.458333|
|16|.462669|.471051|.037792|.127227|.031250|.454861|
|32|.464939|.471051|.022802|.095849|.013889|.437500|
|64|.467756|.471051|.011136|.074407|.013889|.465278|

Each row pools 576 pair states; the full 64-tick curves, component certificates and per-pair values are in generated/laws.json. The mean signed difference can hide coupling: at lag1 the mean absolute deviation from the plateau is .078758 and reaches .220884. Even at lag64 the mean absolute error is .011136 and the maximum .074407, so tick64 is not treated as stationary. These are exact finite matrix calculations, not estimates from repeated draws.

The deterministic shared-path counterfactual starts at each same first fork and applies the observed left letters to both decks; it is not the iid law. On the 36,864 selected positions it differs from the actual return indicator 16,989 times, while the actual source letters are unequal at 21,019 positions. This is exact accounting of two specified paths, including both the current differing reader and earlier differing actions; it is not an allocation of those discrepancies between causes. Separately, the actual unequal updates change support 433,596 times across the full census, while the conditional shared law preserves the initial support. Thus both transient reader coupling and subsequent differing inputs invalidate using the initial-state plateau as the actual-path return rate. The actual texts have memory and later edits; the iid curve does not model them.

## Independent checks and limits

A separately coded label-to-site simulation replays and decodes all **512 packets / 525,824 characters** and reconstructs all **1,179,648** lag equalities, including all **28,521** returns and all saved per-lag counts/opportunities. The selected 16 full trajectories independently check **36,864** relative updates by inverse scatter against the physical decks. The 9,216 step164 first-fork records match. See [VALIDATION](../results/tc_support_path_census_20261029/VALIDATION.json), [SUMMARY](../results/tc_support_path_census_20261029/SUMMARY.json), [tables](../results/tc_support_path_census_20261029/TABLES.json), [protocol](../results/tc_support_path_census_20261029/PROTOCOL.md) and [reproduction](../results/tc_support_path_census_20261029/REPRODUCE.md).

A zero return count in a finite subset would not establish uniqueness. Full reader reachability likewise does not establish uniqueness of a key, plaintext or source. No killed-support or joint-run probability is derived; no Eye support estimate, significance menu, unknown-key fit, cipher SIGNAL, recovery gate credit, external post, download, game access or system-setting change is claimed. All writes are local to this task's own paths; lane 1 owns the shared ledger.
