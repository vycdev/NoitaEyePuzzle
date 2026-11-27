# Finnish W4 supply ladder · Step 1887

Readable synthetic Finnish appeared in the fresh ladder. The lowest passing rung on FA and FB was 600 supplied letters. The first rung with fewer than two reads stopped the ladder. The 480-letter shuffle returned no key before its cap and remains unresolved.

## Archived replay

Check A certified **4/4** differences in the two archived FI0 arms. The same recovered key gave 1,023/1,027 letters and exact replay of all nine ciphertexts with the planted reset deck. The step 1878 fixed-schedule checker used the W4 row predicate and pinned the reset to verify the recovered text. The original key also round-tripped all nine messages.
[Replay certificate](../results/finladder_1887_20261127/fl1887_CHECK_A.json)

Check B kept the other moves, reset and planted text fixed for each single-row replay.

| Archived deck | Untied raw → truly wrong | Tied raw → truly wrong |
| --- | ---: | ---: |
| EN0 | 17 → 15 | 17 → 15 |
| EN1 | 5 → 4 | 4 → 3 |
| FI0 | 6 → 1 | 6 → 1 |

Parentheses give original supplied and copied uses of each truly wrong row.
[Six-arm replay scores and exposure](../results/finladder_1887_20261127/fl1887_CHECK_B.json)

- EN0 — 1 (5/0), 3 (25/6), 5 (12/0), 6 (15/3), 10 (9/0), 11 (15/0), 12 (8/3), 15 (5/0), 16 (6/0), 17 (22/2), 18 (30/3), 20 (4/0), 21 (2/3), 23 (6/0), 24 (7/2).
- EN1 — 9 (4/0) untied only, 16 (1/0), 21 (4/0), 25 (1/0).
- FI0 — 2 (0/0).

## Fresh Finnish decks

FA used *Anita Sorjola* (PG77556). Step 1493 had cached it before source selection and drew its fresh decks from other editions. FB used *Pyhän Julianuksen legenda* (PG53633). The step 1083 catalogue pinned its edition ID, and this run restored the public text from the Gutenberg mirror. The audit covered 29,301 tracked records and excluded lane 1’s five step 1885 editions. Both fresh decks passed all nine planted-key round trips. They used the 18-window source template, and every copy accepted by the frozen tie rule matched its planted letter.
[Source audit](../results/finladder_1887_20261127/fl1887_SOURCES.json)

The freeze reached origin at `317c26020` before the first ladder reader. The original 19 starts and copy-tied prefix adapter ran with the supplied floor sites. The shuffle reused FA’s proposal menus only when the prepared inputs matched. When the allocation left a whole message without a legal distinct rearrangement, the shuffle kept that message fixed and still changed the other eligible positions.
[Frozen protocol](../results/finladder_1887_20261127/fl1887_FREEZE.json)

| Supply | Deck | Effective / contiguous letters | Starts | Status | Correct | Proposal / reader CPU s |
| ---: | --- | ---: | ---: | --- | ---: | ---: |
| 600 | FA | 697 / 619 | 19 | Read | 1024 | 954.30 / 745.48 |
| 600 | FB | 725 / 643 | 19 | Read | 1021 | 982.93 / 35.47 |
| 480 | FA | 577 / 480 | 19 | cpu cap | — | 867.28 / 1494.11 |
| 480 | FB | 605 / 509 | 19 | Read | 1021 | 899.38 / 92.59 |
| 360 | FA | 457 / 387 | — | Gated | — | — |
| 360 | FB | 485 / 360 | — | Gated | — | — |

[600-letter checkpoint](../results/finladder_1887_20261127/fl1887_RUNG_600.json)
[480-letter checkpoint](../results/finladder_1887_20261127/fl1887_RUNG_480.json)
[Reconstructible replay witnesses](../results/finladder_1887_20261127/fl1887_CERTIFICATES.json)

The 480-letter shuffle returned no key before its cap and remains unresolved. It changed 356 glyphs and used 1494.05 reader CPU seconds.
[Shuffle decision](../results/finladder_1887_20261127/fl1887_SHUFFLE.json)

- FA at 480 had 11 raw wrong rows and 4 still wrong on replay. Rows and original/copied uses were 3 (0/0), 6 (2/2), 9 (4/1), 17 (2/2). The numbers of rows with fewer effective uses were 0, 8, 10, 8, respectively. 7 correct or equivalent rows had fewer effective uses than the most exposed wrong row.

The clock started at 2026-11-27T01:05:01+00:00 and the ladder and shuffle ended after 6373.0 awake seconds. The measured run charged 7725.91 CPU seconds. These opened synthetic trials earned zero owner-gate credit.
Kept the two packets and masks for 600 under `generated/finladder_1887/inputs/` (63,718 bytes). Removed 406,207,491 bytes of task scratch.

| UTC date | Step | Solver and menu | Known letters and results | Budget |
| --- | ---: | --- | --- | --- |
| 2026-11-27 | 1887 | 1791 W4 + wr1784@5abe84da8, floor sites supplied, 1876 copy-tied menu | 600 letters 2/2 · 480 letters 1/2 · 360 letters gated | 19 starts, 1,100 proposal and 1,500 reader CPU s per deck. 1,500 shuffle reader CPU s. |

[Tracked number](../results/finladder_1887_20261127/fl1887_TRACKED_ROW.json)

NEXT: Run the same reader on the 480-letter misses with the planted move schedules supplied to separate proposal errors from reader limits.
