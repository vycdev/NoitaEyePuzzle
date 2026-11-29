# Scramble-restart joint search · Step 2099

**Two of six blind synthetic sheets read exactly with the second move, its width and 24 deck cards withheld.** The pilot missed the four-read bar. Both fixed-random controls stayed keyless, and P33 stayed closed.

| Date (UTC) | Step | Solver | Family version | Known letters | Result | CPU budget and use |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2099 | tr2087-v1 / jm2096-v1 | tm2073 two-mover Separator | 0 | Two frozen hashes, archived read, known-key round trip | 90.311 s across the two replay checks |
| 2026-11-29 | 2099 | tr2087-v1 | tm2073, 24 scrambled cards, supplied move panel | 0 | PASS, 6/6 true moves read and rank first, median Spearman .95 | 45 s × 36, 1,360.973 s used |
| 2026-11-29 | 2099 | tr2087-v1 | tm2073, 24 scrambled cards, true move supplied | 0 | 6/6 reads, 0 replacements | 1,200 s each, 89.127 s used |
| 2026-11-29 | 2099 | jm2099-v1 | tm2073, 24 scrambled cards, second move and width hidden | 0 | 2/6 exact, bar missed | 1,200 s each, 6,373.756 s used |
| 2026-11-29 | 2099 | jm2099-v1 fixed | tm2073, two random true-width moves | 0 | 0/2 reads, 2/2 keyless | 1,200 s each, 2,399.501 s used |
| 2026-11-29 | 2099 | jm2099-v1 P33 | tm2073 two-mover Separator | 0 | Closed before drawing | No gate trials |

The frozen rebuild matched both executable hashes. Replaying P-FI1 reproduced the archived deck, move and names and recovered all 1,027 characters. The new known-key sheet had S2 = 0 and re-encrypted all nine bodies. [Intake](../results/scramblerestart_2099_20261129/STAGE0.json)

Each cell gives repaired S2 / wrong cards. Distances are minimum pull-entry transpositions. Every arm used the same original scramble and archived repair seed on its sheet.

| Sheet | True | 1 edit | 2 edits | 4 edits | 8 edits | Archived | True rank | Spearman |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| G-EN1 | 0/0 | 154/7 | 329/33 | 354/54 | 371/59 | 364/61 | 1 | 1.00 |
| G-EN2 | 0/0 | 81/5 | 108/6 | 127/5 | 216/14 | 116/9 | 1 | 1.00 |
| P-EN1 | 0/0 | 236/15 | 140/8 | 180/13 | 294/30 | 73/0 | 1 | .70 |
| P-FI2 | 0/0 | 289/28 | 344/39 | 357/51 | 335/52 | 334/50 | 1 | .70 |
| R-FI | 0/0 | 54/0 | 120/6 | 260/27 | 294/34 | 0/0 | 1 (tie) | 1.00 |
| P-FI1 | 0/0 | 241/21 | 242/23 | 323/41 | 272/28 | 0/0 | 1 (tie) | .90 |

The true move read and ranked first on all six sheets. Both ties came from archived moves equal to truth. All six met the individual correlation bar, with median .95. The largest score rise was at 0→1 edit, with median +195. The trend weakened at 4→8, with four rises and median +25.5. These are independent draws at each distance, and most long walks reach width 12. [Frozen power rule](../results/scramblerestart_2099_20261129/POWER_PROTOCOL.json) · [Power results](../results/scramblerestart_2099_20261129/STAGE1.json)

The frozen pilot judged each distinct proposal by K24 repair from the original scramble with the same search seed. The seven-second cap covered all six supplied-true repair times in the power check. Five fresh sheets had the second mover fire by clock 20 in at least five bodies. P-EN2 and G-EN2 reached zero and independently re-encrypted nine bodies each, with 1,027/1,027 characters on both. The controls scored 201 and 362. The report-only jm2096 comparison was skipped with 43m23s left after the controls. [Pilot protocol](../results/scramblerestart_2099_20261129/PILOT_PROTOCOL.json) · [Pilot results](../results/scramblerestart_2099_20261129/STAGE2.json)

| Stall | S2 | Wrong cards | Move edits | Support overlap | First regression | True deck / true move S2 | Closest proposal |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| P-EN1 | 121 | 12 | 7 | 5/8 | deck | 373 / 216 | 3 |
| P-FI1 | 100 | 2 | 1 | 5/6 | deck | 145 / 51 | 0 |
| G-FI1 | 310 | 32 | 7 | 2/7 | deck | 411 / 416 | 7 |
| R-FI | 65 | 7 | 2 | 2/4 | deck | 167 / 114 | 2 |

The first regression is the first strict score improvement accompanied by a larger component error. Three stalls never proposed the true move. P-FI1 proposed it last, with 0.448 CPU seconds left for repair, and got S2 296. After sealing, the same move got S2 59 from a full seven-second restart, below the selected 100. The supplied-move baseline had reached zero after 8.321 CPU seconds of repair. The diagnostic carries no pilot credit. [Proposal audit](../results/scramblerestart_2099_20261129/STALL_PROPOSALS.json) · [Seven-second replay](../results/scramblerestart_2099_20261129/POSTSEAL.json)

Started at 20:10:18 UTC. One worker completed 10,320.680 measured native CPU seconds across intake, power, pilot and the post-seal replay, excluding compilation and pilot smoke. Retained roughly 9 MiB of ignored builds, pinned books, sealed packets, logs and replay certificates for verification. [Retention](../results/scramblerestart_2099_20261129/RETAINED.json)

NEXT: Rank second-move supports from deck-independent reset-prefix matches and measure top-ten recall on fresh synthetic sheets.
