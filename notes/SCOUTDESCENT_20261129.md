# Scout-seeded joint descent · Step 2065

**Joint descent read five of eight practice sheets in the eight-card pilot and one of four in the fresh P9 gate.** P9 required three reads. Two fresh cases lacked a nearby seed and one stalled from nearby seeds.

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2065 | sd2065-v1, co2012-v1 scout and em2064-v1 score | Separator, 83 cards, unit advance, supplied space site, planted widths 10–14 | 0 | True-deck moves 4/4, pilot reads 5/8 at eight wrong cards, P9 reads 1/4 | 400 scout CPU s and 900 total CPU s per case, two workers, 12,600 awake s hard cap |

## True-deck checks

The exact scorer, naming reader and original co2012-v1 binary rebuilt to their recorded hashes. A known-key round trip and the archived distance-four read each recovered 1,027/1,027 characters and re-encrypted all nine bodies. The distance-four run took 6.388 CPU seconds and repeated its archived descent path. At widths 10, 12, 12 and 14, the new scout recovered the exact planted move in 310.107, 314.301, 314.033 and 318.153 CPU seconds. Twenty toy descent paths matched an independent exhaustive check that scored 5,508 neighbors. [Build and replay](../results/scoutdescent_2065_20261129/STAGE0_REPLAY.json) · [True-deck scout](../results/scoutdescent_2065_20261129/STAGE0.json) · [Descent check](../results/scoutdescent_2065_20261129/DESCENT_CHECK.json)

## Wrong decks

The bilingual pilot used four archived and four new sheets. Two archived sheets also got independent four-card scrambles. The scout ranked widths 8–16 by total strict prefix length, then forced-path bank hits. Up to three seeds entered alternating full move and deck sweeps. The lowest final score won.

| Pilot sheet | Wrong cards | Seed support / distance | Final score / distance / wrong cards | Correct chars | CPU s |
| --- | ---: | --- | --- | ---: | ---: |
| archived en1 | 8 | 0/8 (identity fallback) | 360/12/38 | — | 4.048 |
| archived en2 | 8 | 0/11 (identity fallback) | 382/15/47 | — | 3.827 |
| archived fi1 | 8 | 16/2 | 0/0/0 | 1023 | 408.403 |
| archived fi2 | 8 | 0/13 (identity fallback) | 364/17/34 | — | 2.833 |
| fresh en1 | 8 | 12/1 | 0/0/0 | 1027 | 409.147 |
| fresh en2 | 8 | 15/1 | 0/0/0 | 1026 | 411.174 |
| fresh fi1 | 8 | 16/4 | 0/0/0 | 1027 | 408.755 |
| fresh fi2 | 8 | 16/2 | 0/0/0 | 1027 | 407.871 |
| archived en1 | 4 | 10/0 | 0/0/0 | 956 | 406.557 |
| archived fi1 | 4 | 12/0 | 0/0/0 | 1023 | 407.333 |

The three prelude refusals forced adjacent reader sites before exposing a move edge. Identity fallback entered descent through a transposition and stalled. The other five recovered the planted decks and moves. Three plaintexts matched identically, and the five differences on the other two re-encrypted exactly. Both four-card runs recovered the deck and move. One named only 956 characters correctly. [Pilot](../results/scoutdescent_2065_20261129/STAGE1.json) · [Output seal](../results/scoutdescent_2065_20261129/STAGE1_SEAL.json)

Eight-card pilot runs used 2,056.059 CPU seconds, including 2,000.044 for scouting. The four-card comparison read 1/2 in 813.890 CPU seconds, including 800.009 for scouting.

## Fresh P9 gate

The code and protocol reached `origin/main` at `6acd4aa3f` before sheet generation. The four fresh plants used eight unmarked wrong cards, a supplied space site, and withheld moves and widths. The selected English read recovered all 1,027 characters and re-encrypted all nine bodies. All outputs were sealed before grading. [Freeze](../results/scoutdescent_2065_20261129/FREEZE.json) · [Output seal](../results/scoutdescent_2065_20261129/STAGE2_SEAL.json)

| Fresh sheet | Planted width | Seed support / distance | Final score / distance / wrong cards | Read | CPU s |
| --- | ---: | --- | --- | --- | ---: |
| EN1 | 13 | 16/2 | 0/0/0 | 1,027 correct | 408.486 |
| EN2 | 10 | 16/6 | 292/3/29 | No | 408.561 |
| FI1 | 14 | 0/12 (identity fallback) | 337/15/29 | No | 3.013 |
| FI2 | 11 | 16/18 | 375/12/39 | No | 414.708 |

EN2 stalled from all three seeds at distances 6, 5 and 3. FI1 forced adjacent reader sites before exposing a move edge. FI2's top three distances were 18, 14 and 19. The true deck and move control re-encrypted all nine bodies with zero edits and 1,027 correct characters. W4 with a random deck, the matched glyph shuffle and the 83-wrong-card control stayed keyless at scores 446, 447 and 409. P9 used 1,258.028 CPU seconds including controls. The gate failure closed Stage 3. [Gate receipt](../results/scoutdescent_2065_20261129/STAGE2.json)

The run started at 04:01:58 UTC and reached the retention checkpoint after 4,010.696 awake seconds. The exact scorer, scout, language tables, synthetic sheets and final decks and moves occupy 7.44 MiB of ignored storage. Initial filename discovery enumerated tracked results beyond the task list. Content reads stayed on named inputs, and the puzzle runs used synthetic sheets. [Retention](../results/scoutdescent_2065_20261129/RETAINED.json) · [Reproduction](../results/scoutdescent_2065_20261129/REPRODUCE.md)

NEXT: Test whether an opening-bank scout that allows deck swaps produces more usable move seeds on fresh sheets with eight unmarked wrong cards.
