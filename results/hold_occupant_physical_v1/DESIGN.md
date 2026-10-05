# Fixed-hold occupant physical calibration

## Declared model

Each event selects a nonheld plaintext position, emits the card currently at that position, swaps that card with the fixed held position, and then applies one fixed position permutation `B` with `B[hold]=hold`. Each message independently resets to the same shuffled initial deck. Plaintext positions across all messages come from one arbitrary shared support of exactly 27 nonheld positions. No plaintext motifs or cross-message equality assumptions are used.

Two full-size synthetic plants are frozen: seed 202610061 with cycle lengths `2+3+5+7+11+13+17+24`, and seed 202610062 with `2+3+77`. Both use hold 0 and eight independent plaintext sequences of lengths `115,115,114,114,114,114,114,114`. Each support is generated to include at least one position from every true cycle and to have total size 27.

## Checks

The generator writes the complete initial deck, base permutation, gauged base, support, plaintext and ciphertext streams, frame labels, local frame-time sets, and event traces. A separate replay routine checks every literal emission/swap/base-move. A separate frame extraction then verifies at every event that applying `B` exactly `t` times to the frame label gives the plaintext address. For each true cycle, the union of translated frame-time residues is compared with the actually emitted cycle addresses and must fit within the planted shared 27-position support.

The two plants are physical known-key positive controls only. They demonstrate that this implementation of the fixed-hold recurrence can produce and verify 27-support data under both partitions; they are not Eye evidence, do not run the pair bound, and do not recover an unknown key.
