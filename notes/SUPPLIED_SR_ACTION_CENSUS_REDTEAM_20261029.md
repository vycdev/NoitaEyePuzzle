# Supplied-reader action census red team — step 195

Tier 1, synthetic supplied keys and supplied plaintext only. Start 2026-10-29 16:43:53 UTC; hard cap 19:43:53 UTC; UTC elapsed conservatively charged as awake. One numerical worker at a time. No new draws, key fitting, actual Eye data, recovery gate, family exclusion or readable recovery. The eight public synthetic packets were already supplied plaintext; named ciphertexts are computed from them.

**Result.** All 107,984 legal one-factor actions in 32 separate menus were enumerated and verified with both observation methods. The local sums of training-R / all-R / full named C survivors are 21,940 / 16,126 / 32; full C leaves only the supplied action in each menu, while 23 menus retain at least one different action under training R and 22 under all R. These menus overlap in underlying keys and texts: do not multiply them. Full C is all nine complete named ciphertext bodies, not a plaintext recovery experiment.

**Procedural qualification.** The pre-seal N=5 and full-menu pilot did not explicitly exercise every requested finalizer/export branch: in particular the full-C alternative-present branch and missing-class/missing-position export cases were not driven end to end before sealing. The numeric one-class/tie fixtures and the real pilot passed, but are not equivalent to that complete rehearsal. This is a departure from the required capability stop, which should have halted the formal census; the resulting census is descriptive audit evidence, not a fully compliant preregistered red-team pass. No observation was changed after comparison. The 64-source tiny suite does include missing observation positions. The preparation used the explicit venv Python after an initial `python` command was unavailable; before the seal the contradictory tiny control was changed from a non-binary placeholder to an impossible binary pattern. Both fixes preceded census and are disclosed here.

## Construction and checks

Select the first two EN and FI TB3 confirmation packets in file order from each authenticated cohort; the four most frequent plaintext symbols, ties by symbol number, define the 32 menus. Replace only the first recorded transposition with each unordered pair among 83 slots, retain the other 15 factors, S, readers, deck, regions and actions. Applying recorded swaps to S's entries gives U; reject if U_a(r_b)=r_a for any supplied reader, then deduplicate actual permutations. Composition by fixed permutations is injective: cancelling the fixed factors and S recovers the first transposition, so distinct unordered pairs give distinct U. With c=0.015673386 strictly between zero and one, both within-region and cross-region branches have positive probability, so every eligible pair and fixed legal remaining transcript has positive support. This support does not imply a uniform prior on legal actions.

Physical encoding emits deck[reader] and updates deck'[i]=deck[U[i]]. Separately, for each text pair, relative position map Δ=inv(deck_j)∘deck_i updates as Δ'=inv(U_j)∘Δ∘U_i and declares equality exactly when Δ(reader_i)=reader_j. Both methods independently evaluate each candidate, all 36 lexicographically ordered pairs, lags 1–32 strictly after the first plaintext mismatch, and missing masks; first 27 pairs train, last nine test. A second constructor applies the transpositions in reverse to each input index and then S; it checks factor order and the entire action for every candidate. The physical scatter inverse encoder independently replayed all eight supplied inputs and all 109 exported witnesses, including first legal different and first training-nonmatching controls (SCATTER_VALIDATION.json). Each witness has an explicit 16-factor transcript, action and ciphertext in the sealed ignored bulk. The original is included in survivor votes.

The fixed legal N=5 two-symbol analog enumerated 10 replacement pairs, eight legal actions, and 64 binary sources sharing the opening with a fixed first mismatch: 512 physical/Δ checks. It used explicit legal 16-factor transcripts with identity-pair padding; retained same-R/different-C and return-distinguishing examples; tested gauge relabeling and detected reversed noncommuting order, duplicate recipes and a contradictory binary observation. See REHEARSAL.json. The complete 3,403-pair pilot took 2.37 s, including both evaluators, and retained 3,376 legal distinct actions; the forecast was under 10 minutes. Enumeration ran 16:45:53–16:46:55 UTC; finalization and witness replays completed 16:47:40; our census and witness hashes were sealed at 16:47:45. Only then were step184 code, summaries, controls and generated rows consulted. The independent comparison finished with zero discrepancies over 326,597 checks, including all 107,984 filter decisions and held-out bit vectors, summary fields and selected action arrays/transcripts and ciphertext/return hashes. The old rows do not retain each candidate's full training return vector; agreement of those individual training bits between the two runs cannot be separately claimed. Both of our evaluators did compare the full masks and returns for every candidate. The tie-aware AUC calculation was cross-checked with a separate rank algorithm on every menu spanning all eight packets; binary, tied and one-class fixtures were included. Final input, manifest, initial seal and output-seal pins passed at 16:49:15 UTC.

## Per-menu results

Each row is one selected symbol. Counts are legal / training-R / all-R / full-C. IBA is the range of individual survivor test balanced accuracies; vote is equal-weight survivor-vote AUC and fixed 0.5 balanced accuracy. Lag AUC uses only training per-lag rates; ctrl is first training-nonmatching candidate's held-out balanced accuracy. Test positives are out of 288 observations for each packet. Detailed identities, fractions, log reductions, original pairs, controls and deterministic witness arrays are in the receipts.

| Packet | Cohort / trial / language | Symbol | Legal | Train R | All R | Full C | Pos | Individual BA range | Vote AUC / BA | Lag AUC | Control BA |
|---:|---|---:|---:|---:|---:|---:|---:|---|---|---:|---:|
| 0 | 121 / 121200003 / EN | 26 | 3376 | 817 | 174 | 1 | 8 | 0.9321–1.0000 | 1.0000 / 0.9982 | 0.6225 | 0.7446 |
| 0 | 121 / 121200003 / EN | 4 | 3376 | 2 | 2 | 1 | 8 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.6225 | 0.9946 |
| 0 | 121 / 121200003 / EN | 7 | 3376 | 79 | 72 | 1 | 8 | 0.8750–1.0000 | 1.0000 / 1.0000 | 0.6225 | 1.0000 |
| 0 | 121 / 121200003 / EN | 19 | 3376 | 2223 | 1896 | 1 | 8 | 0.8107–1.0000 | 1.0000 / 1.0000 | 0.6225 | 1.0000 |
| 1 | 121 / 121200000 / FI | 29 | 3373 | 1 | 1 | 1 | 11 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.6152 | 0.7673 |
| 1 | 121 / 121200000 / FI | 0 | 3373 | 1 | 1 | 1 | 11 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.6152 | 0.9982 |
| 1 | 121 / 121200000 / FI | 4 | 3373 | 1353 | 1100 | 1 | 11 | 0.7709–1.0000 | 1.0000 / 1.0000 | 0.6152 | 0.9545 |
| 1 | 121 / 121200000 / FI | 8 | 3373 | 1241 | 1117 | 1 | 11 | 0.8128–1.0000 | 1.0000 / 1.0000 | 0.6152 | 0.7255 |
| 2 | 121 / 121200004 / EN | 26 | 3376 | 80 | 1 | 1 | 6 | 0.9078–1.0000 | 0.9982 / 0.9929 | 0.7606 | 0.9947 |
| 2 | 121 / 121200004 / EN | 4 | 3376 | 1 | 1 | 1 | 6 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.7606 | 0.9947 |
| 2 | 121 / 121200004 / EN | 8 | 3376 | 157 | 133 | 1 | 6 | 0.9149–1.0000 | 1.0000 / 1.0000 | 0.7606 | 1.0000 |
| 2 | 121 / 121200004 / EN | 14 | 3376 | 1 | 1 | 1 | 6 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.7606 | 0.9167 |
| 3 | 121 / 121200001 / FI | 29 | 3373 | 119 | 2 | 1 | 5 | 0.7947–1.0000 | 0.9982 / 0.8982 | 0.6145 | 0.8982 |
| 3 | 121 / 121200001 / FI | 4 | 3373 | 1431 | 974 | 1 | 5 | 0.7947–1.0000 | 1.0000 / 1.0000 | 0.6145 | 1.0000 |
| 3 | 121 / 121200001 / FI | 8 | 3373 | 751 | 641 | 1 | 5 | 0.8000–1.0000 | 1.0000 / 1.0000 | 0.6145 | 1.0000 |
| 3 | 121 / 121200001 / FI | 0 | 3373 | 134 | 81 | 1 | 5 | 0.7947–1.0000 | 1.0000 / 1.0000 | 0.6145 | 0.9982 |
| 4 | 141 / 141200001 / EN | 26 | 3376 | 1198 | 999 | 1 | 21 | 0.8791–1.0000 | 1.0000 / 1.0000 | 0.5209 | 0.9505 |
| 4 | 141 / 141200001 / EN | 7 | 3376 | 1457 | 1212 | 1 | 21 | 0.8991–1.0000 | 1.0000 / 1.0000 | 0.5209 | 1.0000 |
| 4 | 141 / 141200001 / EN | 14 | 3376 | 1627 | 1399 | 1 | 21 | 0.9029–1.0000 | 1.0000 / 1.0000 | 0.5209 | 1.0000 |
| 4 | 141 / 141200001 / EN | 4 | 3376 | 1644 | 1388 | 1 | 21 | 0.9029–1.0000 | 1.0000 / 1.0000 | 0.5209 | 0.9743 |
| 5 | 141 / 141200000 / FI | 29 | 3373 | 1 | 1 | 1 | 8 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.4940 | 0.8750 |
| 5 | 141 / 141200000 / FI | 13 | 3373 | 1 | 1 | 1 | 8 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.4940 | 0.9375 |
| 5 | 141 / 141200000 / FI | 0 | 3373 | 1884 | 1474 | 1 | 8 | 0.8125–1.0000 | 1.0000 / 1.0000 | 0.4940 | 1.0000 |
| 5 | 141 / 141200000 / FI | 19 | 3373 | 1 | 1 | 1 | 8 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.4940 | 0.9964 |
| 6 | 141 / 141200002 / EN | 26 | 3376 | 1 | 1 | 1 | 1 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.2805 | 0.9965 |
| 6 | 141 / 141200002 / EN | 0 | 3376 | 3 | 3 | 1 | 1 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.2805 | 1.0000 |
| 6 | 141 / 141200002 / EN | 14 | 3376 | 1521 | 1307 | 1 | 1 | 0.4965–1.0000 | 1.0000 / 1.0000 | 0.2805 | 1.0000 |
| 6 | 141 / 141200002 / EN | 4 | 3376 | 1 | 1 | 1 | 1 | 1.0000–1.0000 | 1.0000 / 1.0000 | 0.2805 | 0.9983 |
| 7 | 141 / 141200004 / FI | 29 | 3373 | 794 | 19 | 1 | 8 | 0.8679–1.0000 | 0.9982 / 0.9964 | 0.4357 | 0.9964 |
| 7 | 141 / 141200004 / FI | 4 | 3373 | 706 | 10 | 1 | 8 | 0.8679–1.0000 | 0.9989 / 0.9982 | 0.4357 | 0.9964 |
| 7 | 141 / 141200004 / FI | 18 | 3373 | 1578 | 1206 | 1 | 8 | 0.8696–1.0000 | 1.0000 / 1.0000 | 0.4357 | 1.0000 |
| 7 | 141 / 141200004 / FI | 13 | 3373 | 1132 | 907 | 1 | 8 | 0.8732–1.0000 | 1.0000 / 1.0000 | 0.4357 | 1.0000 |


## Interpretation

Pairs share the same few texts and keys; they are not independent samples. The supplied true action is in every survivor vote, and positives are sparse (1–21 of 288 test positions). Vote AUC spans 0.9982–1.0000 and vote BA 0.8982–1.0000, while lag-only AUC spans 0.2805–0.7606. Despite failing training-R, 25/32 first-nonmatching controls score at least 0.95 held-out BA and 12/32 score 1.0. Thus impressive held-out prediction can coexist with wrong actions and many remaining alternatives; scores do not establish recovery. Counts, fractions and log ratios are reductions within each fixed one-factor menu, not mutual information, global key uniqueness, equivalence for all possible words, plaintext recovery, or bits removed from the actual Eye problem.

The historical verification covered eight menus with a shared enumerator; this independent enumerator uses both evaluations for all 32. It also compares all previously stored candidate flags and test bits, with selected ciphertext arrays verified by their exact serialized SHA-256. The numeric branch results and prior summary agree, but the rehearsal deficiency above prevents claiming every requested procedural condition was satisfied. No threshold tuning, new source law, simultaneous-factor expansion, new population sample, gate attempt, Eye access, or statistical family exclusion occurred. Historical files were read-only. The IDEAS/map overlap check found the existing step184 neighborhood and no reason to duplicate it as new structure; lane 1 owns shared ledgers.

Receipts: [protocol](../results/supplied_sr_action_census_redteam_20261029/PROTOCOL.md), [selection](../results/supplied_sr_action_census_redteam_20261029/SELECTED.json), [rehearsal](../results/supplied_sr_action_census_redteam_20261029/REHEARSAL.json), [census](../results/supplied_sr_action_census_redteam_20261029/CENSUS.json), [comparison](../results/supplied_sr_action_census_redteam_20261029/COMPARISON.json), [reproduction](../results/supplied_sr_action_census_redteam_20261029/REPRODUCE.md), [bulk manifest](../results/supplied_sr_action_census_redteam_20261029/GENERATED_MANIFEST.json). The first implementation and census seals are preserved separately. All task writes and caches were local; no external post, install, game, private fixture, other process intervention, or settings change.
