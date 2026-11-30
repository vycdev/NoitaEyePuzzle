# Step 2166 · Tier 1 gathering rows

We read public work on how a known dictionary, explicit flags or extra position labels let a reader find symbol boundaries. One untested idea predicts that legal pairs of published glyphs never appear across another pair's boundary under a fixed shared dictionary.

| Tier and ID | Origin | Prediction | Deferred check and rough cost | Status |
| --- | --- | --- | --- | --- |
| Tier 1 · I2166-1 | Golomb, Gordon and Welch's pair dictionary, [F2166-1–2](../gather/GATHER_2166.md#information) | Pair whole glyphs from the first body glyph, the second glyph of each published message. Allow one terminal partial pair. An aligned pair cannot start with an observed aligned tail and finish with an observed aligned head under one shared comma-free dictionary. | Freeze framing. Count newly forbidden pair types when adding held-out body groups in 32 comma-free and 32 ordinary pair-dictionary packets. Match alphabet and dictionary sizes, body lengths, pair and glyph count distributions, no doubles and the opening equality pattern. About 45–60 minutes to set up and under one CPU minute to score. [Report](../gather/GATHER_2166.md#ideas) | Gathered, untested. |
