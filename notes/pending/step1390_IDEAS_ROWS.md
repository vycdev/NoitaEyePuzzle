| Date / Tier 1 / ID | Hypothesis, expected observation and test | Result and numerical scope |
|---|---|---|
| 2026-11-17 / Tier 1 / 1390 WORDCRIB | L1249, 29 cards, unknown names, supplied readers, 7/16 known. Rank boundary continuations using only frozen S, then propagate each proposed crib for at most 10 s. Advance at ≥90/180 en1 wrong refutations and ≥5/9 true top-20 ranks. | Threshold stop. Wrong refutations were en1 175/180, en0 128/180, and fi0 177/180. All 27 true continuations survived. True top-20 counts were 0/9, 1/9, and 0/9. The fixed-node en0 replay returned 1,022/1,027 under R2. Zero extended decode or null calls. See [WORDCRIB](../WORDCRIB_20261117.md). |

The puzzle rules ruled out most of the English guesses for en1, and every true continuation survived. The language model left all nine of those continuations outside its top 20, so the planned decoding experiment stopped at the pilot.
