# Post-fork glyph agreement · step 1847

**The test did not establish how fast the Eye messages drift apart.** The 24-position count detected L1249 and W4 in both practice languages, but two Finnish free-move decks also flagged. The frozen gate allowed at most one per language. The Eye score stayed closed, so this step supplies no width likelihood or candidate letter equalities. No readable text appeared.

| Practice law | English flags | Finnish flags | Mean matches out of 765, EN / FI |
| --- | ---: | ---: | ---: |
| L1249 | 9/10 | 9/10 | 31.5 / 37.9 |
| W4 | 9/10 | 8/10 | 25.2 / 38.7 |
| W6 | 5/10 | 8/10 | 20.2 / 29.5 |
| W8 | 3/10 | 7/10 | 16.6 / 24.7 |
| Free | 0/10 | 2/10 | 7.2 / 11.6 |

Each flag required a shifted tail at most .01. The flagged free decks had 17 and 23 matches, with tails .0096 and .0001. Nine matches fell at offset 16 in the first deck, and 18 fell at offset 1 in the second. In aggregate, 96.6% of Finnish free-move matches linked different hidden letters. The L1249 and W4 rates of such false matches ranged from 7.5% to 20.6% across the four language and law combinations. These practice rates depend on the source and move laws. [Fresh pilot and exact profiles](../results/forkdrift_1847_20261126/PILOT.json)

| Law, language | +1–6 | +7–12 | +13–18 | +19–24 | +25–30 |
| --- | ---: | ---: | ---: | ---: | ---: |
| L1249 EN | 5.33% | 4.90% | 3.50% | 2.43% | 1.15% |
| L1249 FI | 6.86% | 5.10% | 4.39% | 3.11% | 1.97% |
| W4 EN | 3.76% | 3.18% | 3.00% | 3.16% | 1.56% |
| W4 FI | 9.48% | 3.54% | 3.78% | 2.82% | 1.64% |
| W6 EN | 4.52% | 2.68% | 1.67% | 1.36% | 1.56% |
| W6 FI | 8.00% | 2.63% | 2.33% | 1.86% | 1.39% |
| W8 EN | 3.57% | 2.68% | 0.83% | 1.30% | 1.72% |
| W8 FI | 7.33% | 1.72% | 1.89% | 1.41% | 1.64% |
| Free EN | 0.48% | 0.91% | 0.94% | 1.53% | 1.07% |
| Free FI | 1.24% | 0.81% | 2.83% | 1.30% | 0.90% |

The bins pool 10 decks per row over 210, 198, 180, 177 and 122 eligible cells per deck. The final bin is descriptive. Per-offset counts are in the pilot receipt. The shifts held each pair's eligible count fixed while rotating one strict post-fork tail by a signed offset of 1–30. Each of 9,999 draws shifted pairs independently. That can break clustered agreements across pairs sharing messages, and the Finnish free controls exceeded the allowed flag count. [Pushed protocol](../results/forkdrift_1847_20261126/PROTOCOL.json)

Stage 0 verified all 1,027 public CSV glyphs after frame removal, the 36 tree-derived fork positions and the union of 363 endpoint cells in the 18 step 1246/1267 windows. E1 and W2 share `66, 5` and fork to `48, 49` at zero-based body position 2. The ledger found no prior test with this mask, null and reader law. October steps 487, 497, 563, 621, 702 and 703 studied older lag, occupancy and return mechanisms. Steps 1272 and 1274 already counted overlapping same-clock matches under fixed readers and a different window rule, and step 1306 calibrated them as soft ties. Step 1782 gated its same-clock secondary, and 1827 tested opening survival. [Framing and ledger audit](../results/forkdrift_1847_20261126/STAGE0.json) · [October lag profile](K0_POSTFORK_LAG_PROFILE_20261030.md) · [TC return profile](TC_LAG_PROFILE_20261029.md) · [Prior same-clock calibration](POSTDIVTEXT_20261110.md)

Eight archived 1844/1845 controls reproduced their key and glyph hashes. Development selected the smallest K with 20/20 L1249 flags. The 100 fresh decks reused the archived book schedule and non-adjacent 27-site readers. All 102,700 generated glyphs round-tripped before the separate trailer-label step. The fresh seed and exact fragment checks covered steps 1774, 1840, 1842, 1844 and 1845. Of 280 accepted fresh prose draws, 181 partially overlapped earlier book spans, with zero exact fragment duplicates. The run started at 14:41:14 UTC, pushed the freeze at 14:50:03 UTC and ended scoring after 545.399 awake seconds. [Development](../results/forkdrift_1847_20261126/DEVELOPMENT.json) · [Timing](../results/forkdrift_1847_20261126/CLOCK.jsonl)

**NEXT:** Power-test a shifted null that moves each opening branch together and preserves clusters of pair agreements on fresh bilingual free-move decks.
