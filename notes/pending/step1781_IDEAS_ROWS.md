# Step 1781 · PAIRGAP

Counting repeated ordered glyph pairs outside openings and copy windows failed to separate small moves from free moves on fresh English and Finnish practice decks. The power rule kept the new Eye statistic unmeasured, so the test gives the solver lanes no reason to reweight these move laws.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1781-FRAMING | Replay the nine message lengths, the opening tree and the 18 full copy windows. Check one known key per non-adjacent move law. | CONTROL PASS. Replayed 18/18 windows and 36/36 opening relations, and round-tripped all three known keys. [Framing](../../results/pairgap_1781_20261125/STAGE0.json) |
| 1781-POWER | Count recurring ordered glyph pairs at gaps 1–12 outside the shared opening and copy mask. Compare L1249 and W4 against free moves and per-message exterior relabellings on fresh books. | POWER STOP. Holdout EN/FI L1249 25/25, W4 30/24, free 21/28, each out of 40 against a 32/40 minimum. The score ranges overlap in both languages. The Eye comparison stayed gated. [Report](../PAIRGAP_20261125.md) |
