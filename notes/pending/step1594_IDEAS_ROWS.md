## Step 1594 · FREEROT29

Fixing one reader removed the ring rotation symmetry, but the short-return checks left every remaining site possible. Both FI0 searches reached their time limits without a key or new readable text, so the other three practice cases stayed unrun.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1594-ROTATION | Fix the most frequent letter to site zero and compare the rotation-expanded key sets with brute force. | PASS. The fixed sets had 10, 12 and 15 keys and expanded to exactly 50, 72 and 105. The contradictory toy stayed empty. |
| 1594-OFFSETS | Test reader differences using W4 moves and complete glyph observations within same-glyph return windows up to gap 12. | NOTHING for narrowing. 271 windows, 9,828/9,828 offsets retained, 729/729 anchored reader sites retained. The supplied FI0 key replayed all nine messages. |
| 1594-FREEROT29 | Search unrestricted 29-card W4 readers with rotation fixed, using the offset domains in the second arm if triggered. | UNCLEAR / ROT-CAPS. FI0 capped twice at 1,800 awake seconds with 6,992,599 and 6,861,665 conflicts. Zero candidates and 0/4 certificates, with three unrun under the pilot rule. [Report](../FREEROT29_20261122.md) |

<!-- End step 1594 ledger rows -->
