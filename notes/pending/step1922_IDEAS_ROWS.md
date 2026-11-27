# Step 1922 · Tier 1 · 2026-11-27

The short score picked out the right moved positions in only one of six eligible cases on each Finnish practice deck, and it also picked them once on a shuffle. Readable Finnish appeared in the two checks with moved positions supplied, while the failed score pilot kept the new search closed.

| Hypothesis | Expected observation | Test | Result |
| --- | --- | --- | --- |
| Chronological read depth ranks the true moved positions of frequent W4 rows. | Top 5% ranking in at least 4/6 eligible cells on both decks with no matching shuffle preference. | Compare the true set with 200 route-pool and 200 uniform legal sets per cell at 0, 6 or 13 true rows supplied. Repeat matched row-21 cells on archived shuffles. | **NOTHING at the frozen gate.** FA-480 and FA-360 each 1/6. Shuffles 1/2. Zero keys in 8,020 calls at 512 arcs each. [Pilot](../../results/beamfreq_1922_20261127/bf1922_STAGE1.json) |
| The archived supplied-position readings reproduce byte for byte. | Both legal witnesses replay nine messages. | Re-run FA-480 Arm P and the FA-360 20-row oracle in cd1917-v1 and check independent physical replay. | **Synthetic feasibility.** FA-480 1,027/1,027 in 0.012053 CPU s, FA-360 1,021/1,027 in 0.024087 CPU s. Zero owner-gate credit. [Replays](../../results/beamfreq_1922_20261127/bf1922_STAGE0_REPLAYS.json) |

| UTC date | Step and solver | Known letters and tracked result | Budget |
| --- | --- | --- | --- |
| 2026-11-27 | 1922 · cd1917-v1 with pi1920-v1 pools | 480 and 360 · starting deck supplied, positions-free threshold unestablished, beam gate closed | 79.803 pilot CPU s; 512 arc trials per call; 3 h awake cap |

[Report](../BEAMFREQ_20261127.md)
