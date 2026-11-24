# Step 1745 · ARROWPRIOR1745 · Lane 3

The copy-arrow graph did not improve starting-position guesses over glyph counts and first appearances on the practice decks. The physically biased control also failed, so the frozen gate stopped Eye scoring even though the ranker detected a strong synthetic timing signal.

| ID | Hypothesis and test | Tier 1 result |
|---|---|---|
| 1745-REPLAY | Replay the pinned 18-window primary, 12-window backbone and 26 repaired runs. Compare every practice arrow to the true independent card histories. | PASS. Two 1740 receipts and 26 repaired rows were byte-exact, with 1,036 physical trigrams verified. A fresh practice key decoded 1,027/1,027 characters and certified 515/515 arrows. [Replay](../../results/arrowprior_1745_20261124/STAGE0.json) |
| 1745-RANK | Compare a label-free copy-graph ranker against count and first-appearance features on 120 training decks and 10 held-out floor-reader L1249 decks, with separate public books. | UNCLEAR for broader naming information. The count-and-first baseline beat uniform on 10/10; arrows improved by ≥0.30 nats on 0/10 and averaged −0.072 nats of gain. Matched shuffled truth passed 0/10. [Pilot](../../results/arrowprior_1745_20261124/PILOT.json) |
| 1745-POWER | Concentrate legal extra moves at readers, plus a separate graded timing-feature intervention. | Physical positive 0/10, matched sham 0/10. The first passing marker level was 50% nominal (383/830), +0.514 nats, 10/10 and 0/10 shuffled. The physical power rule stopped Eye and EN0 scoring. [Report](../ARROWPRIOR_20261124.md) |

NEXT: Construct a physical practice control whose copy-arrow cycles encode known reset-slot groups, then test it against the frozen count-and-first-appearance baseline.
