# Step 1836, glyph errors in the sites-withheld deck reader

A single changed direction makes the original key and text fail exact replay at that glyph, and five of every six possible one-direction changes stay inside the 83-label deck. With all 1,027 letters supplied, bounded erasure restored 34 of 40 clean ciphertexts with legal equivalent keys, recovered zero planted keys and admitted zero of 80 matched nulls, with two null verdicts unresolved.

| Tier | Idea and expected observation | Test | Result |
|---|---|---|---|
| 1 | An in-deck glyph substitution defeats exact replay, and a terminal outside the deck violates framing. | Tabulate all 996 one-direction changes, replay four known keys, then compare clean and altered L1249 packets. | **UNCLEAR** for rejection of all alternate keys. There were 830 in-deck changes. The exact reader read all eight clean controls, proved 9 of 24 ordinary corruptions keyless and refused all eight terminals by framing. The other 15 ordinary trials were unresolved. |
| 1 | Conflict-directed erasure can replay the original bodies while keeping their letters and deck moves. | Four opened decks and two seeded draws per cell, 1,027 supplied letters, 3× clean CPU and at most 900 s, up to three body erasures. | **UNCLEAR** for the strict target. Original-ciphertext replays for zero through three misreads and the terminal were 6/6/8/8/6 out of eight each. Exact planted keys were 0/40. Nulls were 0 accepted, 78 proved keyless and 2 capped. There were zero clean erasures. |
| 1 | Glyph tolerance persists at 840 supplied letters when the reader also has to recover the suffixes. | Repeat one and two misreads on the two Finnish decks for at most 30 awake minutes. | **UNCLEAR** across both decks. One-misread trials restored 2/4 originals, both on the same deck. Two-misread trials restored 0/2 completed originals, with two paired trials unfinished. |

[Report](../ERRTOL_20261126.md) · [Tracked number](../../results/errtol_1836_20261126/TRACKED_ROW.json)
