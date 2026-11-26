# Step 1811 · Corrected-site move repair at 840 supplied letters

The revised search read the Finnish practice deck with 1,026 of 1,027 letters correct and an exact replay of all nine messages, while the English search capped without a key. Planted rows moved the true bank to first on both decks, and the sites-withheld and fresh tests stayed closed because the repair needed two reads.

| Tier | Hypothesis | Test | Result |
|---|---|---|---|
| 1 | Wrong move rows can bias the bank score. | Keep the 12,960 candidate banks and compare fixed-row path rescoring with archived, planted and corrected-bank re-proposed rows. | English true bank probe ranks 1/1/1, Finnish 2,644/1/1. The frozen score put the disputed coordinates at 5,694 and 4,562. [Rank comparison](../../results/freesite4_1811_20261126/STAGE1.json) |
| 1 | Exact path constraints and selective move release can repair both misses with corrected sites supplied. | Use corrected-bank proposals and free rare rows, followed by whole-row releases from failed cores and timed slices. Allow 900 reader CPU seconds per deck. | Finnish equivalent 1,026/1,027 at 73.59 CPU s. English capped at 896.02 CPU s. Its core releases opened zero wrong and 11 correct rows, and the timed fallback opened all seven wrong and 19 correct rows. [Repair receipt](../../results/freesite4_1811_20261126/STAGE2.json) |
| 1 | The repaired reader is ready to test with sites withheld. | Require both corrected-site repairs before the eight-deck development panel and matched shuffle. | Gate unmet. Joint 0/9 and fresh 0/5 started. [Report](../FREESITE4_20261126.md) |
