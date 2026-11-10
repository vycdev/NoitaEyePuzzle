# AFFINEREP — step1282, lane3

**Both selected repaired branches are jointly non-affine under every 83-glyph naming.** If either full branch is literal copies under the shared-reset model and G is transitive, **G contains A83**, by step 511's prime-degree classification. No copy is authenticated; no readable Eye text, cipher key, decoder or naming proposal appeared.

For `D=N P`, emission before `D←D U_a` gives `R=N P_j P_i^-1 N^-1` along an identical copied word: its common updates cancel. Every run map therefore lies in `N G N^-1`. Affine nonidentity maps fix at most one point; agreement twice implies equality; nonfixed cycles share a length in {2,41,82,83}. All-fixed runs may use identity. Two-point 0/1 normalization loses no solution.

Stage 0 independently rebuilds **26/44 explicit runs**, 69/217 closure runs, matching EXPLICIT_S3/U.csv and the full contract exactly. Cheap checks find 22 S3 and 41 U obstructions. Inputs are [SHA-pinned](../results/affinerep_1282_20261110/PINS.json); branches stay separate.

The frozen Eye test gives these **deletion-minimal fixed-map cores** (zero-based IDs):

- **S3: runs 6, 7, both parent window 6.** They agree 64→63 and 65→5, but send 22→19 versus22→29. Each single run has a verified affine completion.
- **U: run 38, parent window 24.** It fixes 34 and 62 while moving 0→40. Removing it leaves the empty, SAT set.

These are minimal *map* cores, **not minimal source-window hypotheses**: closure-enriched arrows depend on the full branch. Translation, dihedral and index-2 multiplier restrictions are also UNSAT. [Certificates and minimality witnesses](../results/affinerep_1282_20261110/STAGE3.json).

|Selected branch|Maximum compatible runs|Maximum compatible windows|
|---|---|---|
|S3|4–17 (CAPPED) /26|2–10 (CAPPED) /18|
|U|4–30 (CAPPED) /44|1–15 (CAPPED) /29|

Bounds have verified SAT lower witnesses and proved cut uppers. **CAPPED is neither an exact maximum nor UNSAT.** Windows retain all their repaired runs; deletion here does not rebuild a source hypothesis. Whole-branch witness enumeration is inapplicable.

The finite-field branching/CP-SAT decider has **0 disagreements across 1,530 exhaustive naming checks**, 510 each at p=7/11/13. All 20 eye-sized 83-card plants have verified SAT certificates; search finds 10/20 within 5 s, 13/20 after a 40 s extension; remaining certificates use supplied names, **not search successes**. Matched random maps give **13/20 UNSAT**, 7 CAPPED. Sixty core-minimality/normalization checks and 20 affine word-scan positives pass. [Checks](../results/affinerep_1282_20261110/STAGE1.json), [search extension](../results/affinerep_1282_20261110/SEARCH_EXTENSION.json), [minimal-core interface](../results/affinerep_1282_20261110/DECISION_INTERFACE.json).

Stage 2 has 10 EN + 10 FI per AFF/L1249/C0nd arm, four fresh alias-audited works, unused seeds and frozen 1279 T(q3/4) geometry/detection. All 60 physical roundtrips pass; **AFF true-copy oracle 20/20 SAT**. Optimization receives detected windows only. Original outputs remain preserved; an equivalence-only row-merging pass, checked on 1,020 sets, uses each packet's remaining 35 s budget. It changes no plant, statistic or threshold. **1/60 maxima finish exactly**. The 8/10-both-languages power rule is **EN: INCOMPLETE_CAPPED; FI: INCOMPLETE_CAPPED**. No power credit follows. Triples below are 5%/median/95% of certified fraction endpoints, **not exact-statistic spreads**.

|Arm|Exact maxima|Lower endpoints|Upper endpoints|
|---|---|---|---|
|EN AFF|0/10|0.060/0.087/0.273|0.532/0.802/1.000|
|EN L1249|0/10|0.062/0.077/0.167|0.405/0.603/0.765|
|EN C0nd|0/10|0.071/0.118/0.227|0.493/0.655/1.000|
|FI AFF|0/10|0.064/0.104/0.197|0.482/0.646/0.765|
|FI L1249|0/10|0.057/0.086/0.125|0.441/0.515/0.727|
|FI C0nd|1/10|0.055/0.092/0.431|0.479/0.613/0.740|

Search time ceilings leave the comparable statistic unresolved; Eye placements are descriptive bounds only. Synthetic raw windows also differ from repaired, closure-enriched Eye maps. The refutations remain exact. [Protocol](../results/affinerep_1282_20261110/PROTOCOL.json), [equivalence freeze](../results/affinerep_1282_20261110/EQUIVALENCE_FREEZE.json), [pilot](../results/affinerep_1282_20261110/STAGE2_REFINED.json), [replay](../results/affinerep_1282_20261110/REPLAY.json).

Start **2026-11-10T21:32:49Z**; [clock](../results/affinerep_1282_20261110/CLOCK.jsonl) charges every UTC second. At most two workers; all bulk/cache/temp repository-local. An undersized-source precheck caused replacement/re-freezing **before plants** ([preserved receipt](../results/affinerep_1282_20261110/PREPLANT_CORRECTION.json)). Frozen1279/shared lane files stay intact. No private fixture, game/account, other-process intervention, settings, external post or long job. Recovery gate unchanged and uninvoked.

NEXT: Check affine obstructions across all 940 repaired S3 branches while tracing each certificate's source-equality provenance into sound guarded solver clauses.
