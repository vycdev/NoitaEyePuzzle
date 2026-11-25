# JOINTREPAIR 1787 · Reader-site menus from 840 letters

**Stage 0 stopped the joint reader.** The widest allowed menu, four candidates for each of the eight lowest-margin letters, contained every planted used site in **1/3** opened cases. The Finnish blocker ranked **14th** and the archived English blocker **11th**. Both were already among the eight lowest-margin letters. The joint reader and fresh panel stayed behind their gates. No new readable practice text appeared. [Per-letter ranks and all 36 settings](../results/jointrepair_1787_20261125/STAGE0.json)

| Opened practice deck | Wrong local first choices at 840 / 1,027 | 840-letter obstacles and supplied counts | Covered at 8 × 4 | Ranker CPU s at 840 / 1,027 |
| --- | ---: | --- | --- | ---: |
| Handoff English | 2/25 · 6/25 | Two true sites rank 2nd, seen 32 and 8 times | Yes | 8.91 · 9.05 |
| Handoff Finnish | 1/19 · 2/19 | True site ranks 14th, seen twice | No | 8.61 · 9.09 |
| Archived English | 1/24 · 1/24 | True site ranks 11th, seen four times | No | 9.08 · 9.04 |

The frozen 1778 ranker fits a bank from the supplied prefix. The diagnostic holds its other observed sites fixed, scores each legal single-site change with the frozen pair likelihood, and aligns the plant to the ranker's most frequent letter at site zero. It excludes unused-site fillers from the comparisons. Candidates sort by hard violations, then soft score, then site. Margin is the change in hard and soft score between the first two choices. A missing rank means the true site conflicts with a fixed peer under cyclic non-adjacency. The table uses local first choices, which in English at 840 and Finnish at 1,027 correct one error each relative to the fitted bank. At 840 every letter used in the full text appeared in the supplied prefixes.

At 840, the four wrong first choices were within the eight lowest margins. They were exactly the lowest-margin set of the same size only in archived English, and exactly the lowest-count set only in Finnish. The 32-occurrence English miss was 14th by increasing count. At 1,027, archived English matched both lowest sets. The other two cases matched neither. The Finnish blocker improved to rank 8 with the full text, while a second Finnish site ranked 24th. The archived blocker stayed at rank 11. No setting was selected. The smallest menu covering the English handoff alone was seven letters with two candidates each. [Rank tables](../results/jointrepair_1787_20261125/STAGE0.json)

Both handoff plants and the archived English plant matched their packet and key hashes. The English shuffle matched its packet hash. A new known-key non-adjacent L1249 deck passed forward and reverse replay and decoded all 1,027 letters across nine messages. The rebuilt 1779 assets matched the frozen binaries. The first build invocation stopped at a missing adapter metadata field. The corrected invocation reran the replays before building. [Replay hashes](../results/jointrepair_1787_20261125/REPLAYS.json) · [Build pins](../results/jointrepair_1787_20261125/BUILDS.json)

The run began at **16:48:05 UTC**. Stage 0 finished after **284.27 awake seconds** with one solver worker. The audit recounted 136 letter rows, 3,553 candidate scores and all 36 menu settings. The shuffle and wrong-bank reader controls belong to Stage 1, so reader CPU is zero and there is no A/B/C outcome. These were synthetic checks and earn zero Eye recovery-gate credit. [Clock and limits](../results/jointrepair_1787_20261125/START.json) · [Audit](../results/jointrepair_1787_20261125/AUDIT.json) · [Retention](../results/jointrepair_1787_20261125/RETENTION.json)

NEXT: Test whether exact short card-path constraints raise rare reader sites into the top four on fresh 840-letter practice decks.
