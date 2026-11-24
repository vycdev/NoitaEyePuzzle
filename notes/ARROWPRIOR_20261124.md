# ARROWPRIOR1745 · Copy arrows and reset positions

**The copy-arrow features did not improve average reset-slot ranking on standard practice decks.** They cleared the required 0.30-nat gain on 0/10 held-out decks and made the average rank worse. The physical reader-biased control also cleared the margin on 0/10, so this screen is inconclusive about naming signals from other physical move biases. The gate stopped Eye scoring and the EN0 archive comparison. No ranked Eye prior or readable Eye text appeared. [Pilot](../results/arrowprior_1745_20261124/PILOT.json) · [Gate](../results/arrowprior_1745_20261124/STAGE3.json)

| Held-out practice arm | Baseline beats uniform | Arrows beat baseline | Shuffled truth passes | Baseline → arrow mean log rank | Baseline → arrow top 10 |
|---|---:|---:|---:|---:|---:|
| Standard L1249 | 10/10 | 0/10 | 0/10 | 2.628 → 2.700 | 36.3% → 33.5% |
| Reader-biased L1249 | 10/10 | 0/10 | 0/10 | 2.241 → 2.265 | 48.1% → 46.9% |

A pass required a gain of at least 0.30 nats on 8/10 decks and at most one pass after a consistent within-deck permutation of the reset slots. On the standard decks the augmented model cleared the margin in neither language, and average gains were −0.060 nats in English and −0.085 in Finnish. For the secondary target of starting exactly on a reader site, standard held-out AUC shifted from 0.741 to 0.738 and Brier score from 0.1854 to 0.1845. Distance less than one slot gave 27 positives per deck. Reader occupancy, proposed in step 1743, is already the ciphertext glyph count. [Frozen protocol](../results/arrowprior_1745_20261124/PROTOCOL.json)

## Controls and replay

In the physical positive, the four extra moved positions in each of the 26 nonidentity rules were reader sites before the advance. This concentrates 100% of moved positions on reader sites versus 31.5% in standard practice, with the same source and reset order for each pair. The intervention affects a card at its current site. A card can move away from its starting site before the copy windows, so a movement bias alone need not create a visible reset-position signature. [Draws](../results/arrowprior_1745_20261124/DRAWS.json)

The smallest detectable **tested** effect in the separate synthetic timing diagnostic was the 50% marking level. The realized 383/830 marked cards each received a signal identifying their reset band and whether they started on a reader, giving eight possible signals. This lifted mean log rank by 0.514 nats on average, with 10/10 passes and 0/10 shuffled passes. The 12.5% and 25% levels passed 0/10 and 3/10. This measures sensitivity to a planted feature, and the threshold for a physical movement-induced signature remains undetermined. [Marker ladder](../results/arrowprior_1745_20261124/PILOT.json)

The ledger and map check found no exact predecessor. Both step 1740 receipts and all 26 step 1741 repaired run records replayed byte for byte. The raw replay covered 1,036 trigrams and the 18/12/26 input branches. A fresh known key enciphered, deciphered and reversed all nine practice messages, totaling 1,027 characters. All 515 observed copy-arrow cells matched independently pushed card positions and the constant copy-window entrance mappings. [Replay](../results/arrowprior_1745_20261124/STAGE0.json)

## Frozen comparison and files

The pushed rule `d99d64976` used the step 1716 generator imported by the 1737/1739 solver line, with the two pre-edit values restored to plant all 18 literal S3 copies. Each arm trained on 120 decks and tested on 10 fresh decks, balanced by language and separated by book. The baseline used total count and first appearances. The augmented model added directed degrees, self arrows, path and cycle membership, components, and arrow timing. All score matrices were sealed before grading. A separate recount verified 70 deck comparisons and all 260 generated packet hashes. [Seal](../results/arrowprior_1745_20261124/SCORES_SEAL.json) · [Audit](../results/arrowprior_1745_20261124/AUDIT.json)

The UTC start was 2026-11-24 20:59:44. The pilot took 222.1 awake seconds and the audit ended at 788.2 awake seconds. Before freezing, the geometry comparison was corrected to account for a redundant offset field. The 9.08 MiB of ignored practice inputs, labels, weights and score matrices were retained for replay and audit. [Clock](../results/arrowprior_1745_20261124/CLOCK.jsonl) · [Retention](../results/arrowprior_1745_20261124/RETENTION.json) · [Reproduction](../results/arrowprior_1745_20261124/REPRODUCE.md)
