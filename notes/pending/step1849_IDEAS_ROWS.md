# Step 1849 · Tier 1 handoff

Same-glyph returns ruled out all 80 E sites on the shuffled practice deck and zero of the 79 wrong E sites on the unshuffled 840-letter practice deck. The true site survived, the E/T split eliminated no unshuffled pairs, and the reader stage stayed closed for both 720-letter English misses and the Finnish control.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 1849-SOUND | 1 | A shared cover of touched deck positions gives sound constraints on same-glyph returns. | Compare with exhaustive toy keys, full-size legal witnesses and injected site changes. | PASS for soundness. 48/48 feasible toy layouts and 8/8 practice layouts retained. 36/3,671 spacing-legal single-site faults refuted at propagation. 0/48 bounded random faults refuted. |
| 1849-POWER | 1 | Return constraints can certify most wrong reader branches before the reader searches. | Sweep all 80 E sites and 6,162 E/T pairs with 840 given letters, paired with a within-message glyph shuffle. | UNCLEAR / POWER_STOP. 0/79 wrong E branches, true branch survived, 0/6,162 pairs. Shuffle 80/80 and 6,162/6,162. Mean CPU s per E branch 4.795 practice, 0.161 shuffle. |
| 1849-720 | 1 | Pruning can help the frozen reader recover the two opened 720-letter English misses. | Open the English misses and a Finnish control for reader search after the 840 power gate. | GATED. Three decks skipped, zero reader CPU seconds, zero new reads or gate credit. |

[Report](../RETREFUTE_20261126.md) · [Freeze](../../results/retrefute_1849_20261126/PROTOCOL.json) · [Decision](../../results/retrefute_1849_20261126/STAGE2.json)
