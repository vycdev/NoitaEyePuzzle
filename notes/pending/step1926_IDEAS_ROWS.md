## Step 1926 · Frontier-first English W4 finish

Exact deck states yielded a 20.795 CPU-second English oracle finish and a 515-of-516-letter prefix with the starting deck and moves withheld, where the full English search reached its cutoff. Both Finnish 480-letter cases read with exact replay, and FA-360 and both shuffles exhausted their prefix menus without a key.

| Tier / step | Hypothesis and expected observation | Test | Result |
| --- | --- | --- | --- |
| 1 / 1926 opened | Exact deck states at rare-letter occurrences can narrow W4 moves enough to finish EN1-600. | Replay the four-row backbone, intersect move sets across messages, and bind the smallest current set first. | Oracle gate passed, 1,022/1,027 in 20.795 CPU s. All five true moves survived, with a starting product of 9.43 × 10²¹. Frozen EN1-600 capped at 1,455.842 CPU s after 8.95 billion move tests. [Report](../FRONTIERFIRST_20261127.md) |
| 1 / 1926 opened | The frozen reader should retain existing Finnish 480 reads and reject the matched shuffles. | Give each plant and shuffle the same 1,500 CPU-second budget and require exact nine-message replay. | Finnish 480 read 2/2, FA-360 0/1, shuffles 0/2 keys. [Panel](../../results/frontierfirst_1926_20261127/ff1926_STAGE3.json) |

| UTC date | Step | Solver | Known letters and result | Budget |
| --- | --- | --- | --- | --- |
| 2026-11-27 | 1926 · opened | ff1926-v1 with 1896 menu prefixes and cd1917-v1 | EN1-600 0/1, Finnish 480 2/2, both matched shuffles keyless at the prefix ladder. Zero owner-gate credit. | 1,500 solver CPU s per case |
