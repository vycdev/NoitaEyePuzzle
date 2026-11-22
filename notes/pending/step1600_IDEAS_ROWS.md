# Step 1600 · LONGRUN33

The solver reached its two-and-a-half-hour limit without finding a key for the 33-card English practice message. The earlier practice checks passed, and no new readable text appeared.

| Tier 1 ID | Hypothesis and test | Result |
| --- | --- | --- |
| 1600-LONGRUN33-CONTROLS | The selected route engine rebuilds the known 29-card English result, accepts the 33-card planted key and rejects its matching suffix shuffle. Check the frozen formula and existing physical replays. | Controls passed. The 29-card certificate took 289.13 CPU s, the 33-card key check took 19.20 CPU s and the shuffle was UNSAT in 19.15 CPU s. The two pinned certificates replayed all nine messages each. |
| 1600-LONGRUN33-SEARCH | A single longer whole-text W4 search can certify the 33-card English practice key. Run the pinned route engine with one solver and 15-minute samples. | UNCLEAR / LONG33-CAPS. No certificate in 9,000.01 awake s and 8,404.63 CPU s. Peak 1.66 GiB, 3,589,726 conflicts and 8,092,906 redundant additions. The triggered shuffle and Finnish search were skipped. Start a future ladder at 33 cards. [Report](../LONGRUN33_20261122.md) |
