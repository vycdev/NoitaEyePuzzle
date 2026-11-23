# STAGEDMESSAGES31 · November 23, 2026 · Step 1645

**Readable synthetic Finnish appeared in the eager arm.** It selected the R2 ending, recovered 1,027 of 1,027 letters, and independently re-encrypted and decrypted every message. The staged arm capped before its first candidate. The comparison stopped at 29 cards.

## Opened 29-card comparison

Both arms used the pinned FRESHGATE960 FI1 practice plant with width-four rows, supplied floor readers, and 899 known letters of 1,027. Body order was E1, W1, E2, W2, E3, W3, E4, W4, E5. Their known-letter counts were **86, 89, 103, 88, 119, 108, 103, 104, 99**. Each arm had 300 inclusive awake seconds for build, search, replay, and the pinned ending solver and C1 selector. [Freeze](../results/stagedmessages31_1645_20261123/FREEZE.json)

| Arm | Initial clauses | Build s | Time to verified prefix s | Inclusive awake s | Worker CPU s | Complete reading |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Eager | 6,801,543 | 29.040 | 215.413 | 218.659 | 214.637 | 1,027/1,027, 9/9 exact, zero residuals |
| Staged | 2,828,205 | 11.976 | Unresolved | 300 cap, reaped at 300.233 | 296.768 | Zero candidates |

The staged arm loaded 58.4% fewer initial clauses. It started with E3, W3, and W4, totaling 331 known letters, and added no crops because the initial solve never returned a candidate. The last snapshot counted 272,282 conflicts. The failed speed trigger required the staged arm to reach an all-nine verified prefix by 161.560 seconds and both selected readings to qualify. [Eager](../results/stagedmessages31_1645_20261123/EAGER.json) · [Staged](../results/stagedmessages31_1645_20261123/STAGED.json) · [Seal](../results/stagedmessages31_1645_20261123/PAIR_SEAL.json) · [Grades](../results/stagedmessages31_1645_20261123/PAIRED.json)

| Arm and completed SAT solve | Active crops | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
| --- | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Eager, first candidate | 9 | Agree | Agree | Agree | Agree | Agree | Agree | Agree | Agree | Agree |
| Staged, zero candidates at cap | 3 | Omitted | Omitted | Omitted | Omitted | Active | Active | Omitted | Active | Omitted |

Each eager crop agreed in the independent physical replay. The staged cap left agreement unobserved for every crop, including all six omitted bodies. The 29-card denominators were one opened plant and two attempted arms, with one qualifying reading. The 31-card English plant and 180-second shuffle both had zero attempts. The 480-second pilot stayed unopened and no packet was drawn. This development result supplies zero owner recovery-gate credit. [Stop checkpoint](../results/stagedmessages31_1645_20261123/DECISION.json)

## Exactness and method

The initial formula uses the stock whole-deck transport, one bijective reset, and a legal permutation for each W4 move row. A move reads first, advances one site, and then displaces at most four slots. The staged worker extends that same formula with the first inactive crop that fails an independent replay in original message order. It reuses existing route variables for shared histories and adds observations and transport for the new prefix. Every SAT candidate projects a complete assigned reset and move table.

The projected key sets matched the eager formula and independent literal enumeration on four small packets covering 36,984 keys. The four full-crop sets contained 4, 0, 30, and 2 keys. In the shared-opening test, the three active crops allowed 144 keys. A legal wrong key first disagreed at the third letter of the omitted fourth message. Adding that crop ruled out the wrong key and preserved the supplied key. The worker activated the same crop in an unconstrained solve and then found a key that replayed all four messages. The incompatible crop refutation passed an independent MiniSAT propagation check on the eager active-subset formula. The supplied-key encryption and decryption replayed four messages. [Exactness receipt](../results/stagedmessages31_1645_20261123/EXACTNESS.json)

Every installed route is the deterministic physical path for its plaintext history under the shared key. The active clauses constrain only the installed crops and legal key, so any full-crop witness satisfies them. A refutation must pass the independent active-subset check to reject the full crop. A proposed key counts only after all nine supplied crops agree in physical replay. [Protocol](../results/stagedmessages31_1645_20261123/PLAN.md) · [Frozen pins](../results/stagedmessages31_1645_20261123/FREEZE.json)

## Closeout

The run started at 00:01:38 UTC. The timed arms used 518.891 measured awake seconds, including watchdog reaping, and 511.406 worker CPU seconds. The exactness control used 3.141 CPU seconds. The largest worker peaked at 3.17 GiB. All four launched children were reaped. Step 1609 and gp1581 sealed data stayed closed, and the run used synthetic ciphertext only.

Kept the two named FI1 worker inputs and two eager certificates (105,363 bytes) for replay and a later starting-crop comparison. Removed 247,249,143 bytes of task-local scratch, including the copied scoring assets. The timed formula lived in RAM and generated no 1 GiB disk artifact. [Retention and clocks](../results/stagedmessages31_1645_20261123/CLOSEOUT.json)

NEXT: Choose three starting crops that cover both opening branches and maximize distinct adjacent letter pairs, then repeat the pinned 899-letter FI1 comparison.
