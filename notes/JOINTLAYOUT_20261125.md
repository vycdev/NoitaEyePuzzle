# JOINTLAYOUT1778 · Whole-text practice with unknown reader sites

**The joint search returned no exact key on either fresh 83-card deck.** Given all 1,027 letters and the ciphertext, the Finnish layout search recovered every used reader in 9.05 CPU s. The key search still capped. The English search missed 10 of 25 used readers and also capped. Total CPU was 1,158.70 s for Finnish and 823.19 s for English. [Finnish case](../results/jointlayout_1778_20261125/CASE_fresh-fi-l1249.json) · [English case](../results/jointlayout_1778_20261125/CASE_fresh-en-w4.json)

## Reader sensitivity

The six opened 1776 plants and four shuffled inputs matched their archived hashes. Both supplied keys independently replayed all nine messages. The closest prior joint searches used 43 or 29 cards, and step 1776 fitted only the layout at 83 cards. [Stage 0](../results/jointlayout_1778_20261125/STAGE0.json)

The pilot used one 64-iteration start with caps of 20 CPU s for propagation, 95 for the proposal, 120 for exact repair and 40 for ranked repair. It used seeded non-adjacent replacements and withheld the planted moves and reset names. [Pilot protocol](../results/jointlayout_1778_20261125/PILOT_PROTOCOL.json)

| Used sites changed | L1249 English CPU s | Proposal misses | W4 Finnish CPU s | Proposal misses |
| --- | ---: | ---: | ---: | ---: |
| 0 | 244.28 | 727 | 207.41 | 662 |
| 1, first probe | 230.54 | 741 | 172.07 | 658 |
| 1, second probe | 232.05 | 725 | 123.05 | 734 |
| 2 | 202.79 | 748 | 110.81 | 738 |
| 4 | 163.72 | 758 | 110.36 | 768 |

All ten cells ended without a legal key or exact replay. One wrong layout per language reduced proposal misses. Move-row release bounds were 5 for true English and 6–7 for wrong English, and 6 for true Finnish and 7 for wrong Finnish. Letter 0 has a fixed move and could never appear in the cores for its two probes. [Sensitivity cells](../results/jointlayout_1778_20261125/PILOT_CELLS.json)

The ranker compares observations after their last common plaintext state. With no nonidentity updates, it enforces the exact rotation offset. With 1–64 nonidentity updates, it weights agreements and disagreements by an approximate no-disturbance probability. With the other sites fixed, the true site ranked uniquely first in **4/4** tests over **20, 19, 17 and 17** legal replacements, using **0.898 CPU s** total. The independent recount checked all 73 scores. The preset threshold was 3/4. [Ranks](../results/jointlayout_1778_20261125/PILOT_RANKS.json) · [Pilot decision](../results/jointlayout_1778_20261125/STAGE1.json)

## Frozen full-layout search

Freeze `51bafe70a` reached `origin/main` before the draw. The layout search anchored the most frequent reader and ranked banks from a six-order beam with single-site refits. The top three went through a bridge proposal, exact repair and ranked repair, under 1,500 CPU s per case and a 5 GiB pre-exec cap. The exact rules enforced L1249 identity, 3-cycles and two swaps, or four moved sites for each nonzero W4 row. Both supplied-key controls and all 1,440 six-card row checks passed. [Freeze](../results/jointlayout_1778_20261125/FREEZE.json) · [Push receipt](../results/jointlayout_1778_20261125/FREEZE_PUSH.json) · [Controls](../results/jointlayout_1778_20261125/STAGE2.json)

The first natural zero-double draws used *Minun Marttani* for the Finnish L1249 case and *Pride and Prejudice* for the English W4 case. Both sources were checked against steps 1770, 1771 and 1774–1776 by book ID, normalized title and source hashes. The English null kept the ciphertext and shuffled the letters within each message. [Draws](../results/jointlayout_1778_20261125/DRAWS.json) · [Finnish book](https://www.gutenberg.org/ebooks/78782) · [English book](https://www.gutenberg.org/ebooks/1342)

| Case | Legal key | Exact replay | Used-site errors at rank one | CPU s |
| --- | --- | --- | ---: | ---: |
| Fresh Finnish L1249 | No | No | 0/21 | 1,158.70 |
| Fresh English W4 | No | No | 10/25 | 823.19 |
| English letter shuffle | Proved keyless | No | — | 2.12 |
| Archived English L1249, from scratch | No | No | 1/24 | 917.08 |

The single-site refits produced all three top banks. The Finnish bank occupied four sites outside the planted unused set and its move proposal missed 694 glyphs. After the run, the rotated planted reset and moves replayed all nine messages with that bank. The planted fresh English bank outscored all retained banks. The archived English top bank outscored its planted bank by 1.86 and matched 1,006 glyphs with one used site wrong. The null contradicted reset injectivity at clock zero, before repair. [Audit](../results/jointlayout_1778_20261125/AUDIT.json) · [Archived proposal](../results/jointlayout_1778_20261125/ARCHIVE_NEAR_PROPOSAL.json)

No new readable output appeared. For Eye-like practice panels, withhold the non-adjacent banks and require legal exact replay. The capped cases remain unresolved. The run started at 12:30:15 UTC, completed the panel in 5,417 awake seconds and used one worker. The compact archived proposal is retained with the receipts. Ignored scratch was removed. [Retention](../results/jointlayout_1778_20261125/RETENTION.json)

NEXT: Put reader sites and move rows in the same exact repair on the archived 1,006-hit English proposal.
