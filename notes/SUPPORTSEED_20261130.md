# Support-seeded search · Step 2104

**The ciphertext-only ranker reached the top-ten overlap target on 0 of 14 opened sheets.** It found zero hits on both early and late sheets. This power miss closed the seeded pilot and P36. The frozen intake replay and the new known-key round trip each read 1,027 synthetic characters.

| Date (UTC) | Step | Solver | Family version | Known letters | Result | Budget and use |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2104 | jm2099-v1 | tm2073 two-mover Separator | 0 | Frozen build matched. P-EN2 reread exactly. | 700.180 of 1,200 CPU s |
| 2026-11-29 | 2104 | tr2087-v1 / physical replay | tm2073 known-key control | 27 in the verification oracle | Frozen build matched. S2 = 0 and 9/9 bodies re-encrypted. | 16.683 of 90 CPU s |
| 2026-11-29 | 2104 | ss2104-v1 | tm2073 two-mover, ciphertext and space action | 0 | Opened 0/14 hits. Body-wise relabelled 0/14. | 5.957 / 6.536 native CPU s |
| 2026-11-29 | 2104 | ss2104-v1 | tm2073 Separator16, passive decoy site | 0 | 14/14 ranked a candidate. First-place margins 0–7 points, median 1. | 5.956 native CPU s |
| 2026-11-29 | 2104 | jm2104-v1 / P36 | tm2073, second move, width and 24 cards withheld | 0 | Closed at the power bar. Baseline replacements and stall diagnostics are inapplicable. | 0 trials and 0 CPU s |

The ranker kept possible slot masks for glyphs before and after a hypothesized first second-mover fire. It compared those masks across bodies whose shared openings and allowed reader sites were consistent. The input held the ciphertext, both sites and the space move. It ranked all 115,797,922,116,948 subsets of size 4–12. Toy enumeration checked 2,460 exact ranks. A separate known-key schedule confirmed the mask transitions through 256 clocks and preserved the true coordinates. In that control, 5,976 cross-body checks using shared reset masks yielded zero disjoint pre- and post-fire masks with the firing clocks supplied. [Preregistration](../results/supportseed_2104_20261130/PREREGISTRATION.md) · [Frozen checks](../results/supportseed_2104_20261130/STAGE1_PROTOCOL.json)

Counts below use the best single support in each top ten. A hit requires at least 75% of the true cards. Early means at least five bodies fire by one-based clock 20. The opened arm had 0/10 early hits and 0/4 late hits. Nine opened sheets had zero top-ten overlap, and the strongest overlap was 3/11 on early 2096 G-EN1. The latter was also the relabelled control's overlap on that sheet. The receipt gives every Separator16 winner and its margin. [Rank table and control winners](../results/supportseed_2104_20261130/STAGE1.json)

| Sheet | Bodies by clock 20 | Opened true rank | Opened overlap | Relabelled true rank | Relabelled overlap | Separator16 margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2096 G-EN1 | 9 | 11,260,951,965,221 | 3/11 | 18,357,917,218,819 | 3/11 | 2 |
| 2096 G-EN2 | 7 | 88,485,169,683,133 | 0/10 | 104,357,099,052,456 | 0/10 | 1 |
| 2096 G-FI1 | 1 | 2,676,401,504,459 | 1/6 | 9,946,712,259,643 | 1/6 | 0 |
| 2096 P-EN1 | 7 | 52,176,710,103,987 | 0/8 | 57,847,909,263,883 | 1/8 | 0 |
| 2096 P-EN2 | 2 | 67,728,823,669,789 | 0/9 | 82,441,049,541,858 | 1/9 | 1 |
| 2096 P-FI1 | 9 | 83,571,656,691,052 | 0/10 | 30,748,320,565,491 | 2/10 | 1 |
| 2096 P-FI2 | 9 | 111,469,595,486,720 | 0/12 | 112,536,378,138,783 | 0/12 | 2 |
| 2096 R-FI | 3 | 9,538,295,058,429 | 1/5 | 1,516,494,643,411 | 1/5 | 1 |
| 2099 G-EN2 | 5 | 58,705,601,035,701 | 0/9 | 61,112,488,767,895 | 1/9 | 1 |
| 2099 G-FI1 | 9 | 46,835,233,125,972 | 0/7 | 21,457,325,186,487 | 0/7 | 7 |
| 2099 P-EN1 | 9 | 25,867,929,613,922 | 1/8 | 4,642,614,890,623 | 3/8 | 2 |
| 2099 P-EN2 | 4 | 35,790,824,300,114 | 1/7 | 41,891,324,980,899 | 0/7 | 3 |
| 2099 P-FI1 | 9 | 38,061,796,842,917 | 0/6 | 31,198,694,308,291 | 1/6 | 1 |
| 2099 R-FI | 9 | 19,798,218,302,086 | 0/4 | 13,411,947,141,122 | 0/4 | 4 |

The 42 power outputs were sealed before grading. The intake had begun before the local-book resolver correction, and its inherited loader copied the pinned public book from lane 1. The power panel used byte-verified lane 2 copies. Closeout checked all 42 ranker input schemas and 14 single-mover certificates. The run began at 23:33:47 UTC with about 82 GiB free and used 736.187 native CPU seconds plus 52.378 Python CPU seconds for the ranker checks and panel. About 6.3 MiB of builds, books and sealed inputs and outputs were retained for replay. Eye input remained unopened. [Intake](../results/supportseed_2104_20261130/STAGE0.json) · [Output seal](../results/supportseed_2104_20261130/STAGE1_SEAL.json) · [Retention](../results/supportseed_2104_20261130/RETAINED.json)

NEXT: Audit published Eye reset-prefix and same-clock rejoin relations for an independent constraint on second-mover firing times.
