# LAYOUTDEC · November 19, 2026

**Readable English and Finnish appeared in synthetic practice.** In the paired trial, the frontier passed 3/4 floor-00 cases and 0/4 stride cases. The new English key also missed on floor-00. The frontier recovered one exact stride-15 text in the new-key panel. The union finished at 1/4, below the 3/4 target. [Receipts](../results/layoutdec_1460_20261119/)

## Layout × key seed

| Text and layout | 1412 seed · frontier / clause | 1458 seed · frontier / clause |
|---|---|---|
| en0 · floor-00 | 1,027 / — | abstain / 1,027 |
| en0 · stride-01 | abstain / abstain | abstain / 1,027 |
| fi0 · floor-00 | 1,027 / — | 1,027 / — |
| fi0 · stride-15 | abstain / 4 GiB cap | abstain / abstain |

Both engines replayed opened en0 exactly. The family known-key round trip reproduced all nine messages. C1 used its −2.46 floor. A pass required 1,007/1,027 and exact re-encryption. Dashes mark clause runs skipped after a frontier pass. [Replay](../results/layoutdec_1460_20261119/STAGE0.json)

The four stride roots were consistent. Their frontier certificates fell short before C1. The layout sensitivity lies in search order and propagation cost. The adapter used the supplied coordinates for legality and lookup, and the frozen tables scored the letter sequences without layout coordinates. The Finnish gate-seed stride search expanded 62,425 nodes in 1,200 seconds with zero beam prunes. Floor-00 expanded 393,293 in 390 seconds. A candidate fix is to prioritize branches by how many suffix reads they unlock and give competing branches a share of the frontier. [Diagnostic](../results/layoutdec_1460_20261119/STAGE2.json)

Both generators sample legal endpoints by the same rule. Pairing seeds across layouts preserves the draw procedure. Layout-specific rejection changes the realized keys.

| Row in either generator | Identity | 3-cycle | Two disjoint swaps |
|---|---:|---:|---:|
| Structural row zero | 100% | 0% | 0% |
| Preceding site is a reader | 0% | 7.1429% | 92.8571% |
| Preceding site is a hole | 0.00146% | 9.6246% | 90.3739% |

Two CLI fixes recovered the English re-plant measurements from the saved 9,582 frontier texts and a 1,199-second clause rerun. The best frontier text had 997 correct. The clause return was exact at 155 seconds. The Finnish gate-seed stride clause run reached 4 GiB at 97.2 seconds with zero certificates. [Freeze](../results/layoutdec_1460_20261119/PROTOCOL.json) · [Correction](../results/layoutdec_1460_20261119/CLI_CORRECTION.json)

## New-key panel

| Case | Sole layout | Frontier | Clause | Union C1 |
|---|---|---|---|---|
| en0 | floor-01 | abstain | 4 GiB cap | abstain |
| en1 | stride-01 | abstain | 4 GiB cap | abstain |
| fi0 | stride-15 | abstain | abstain | abstain |
| fi1 | stride-15 | 1,027 | abstain | 1,027 |
| null | floor-01 | abstain | 4 GiB cap | abstain |

| Tracked configuration | Known | Result |
|---|---:|---|
| L1249, names unknown, readers from family F, 29 cards | 449/1,027 | Union 1/4, frontier 1/4, clause 0/4. The null returned no text and its clause check hit the memory cap. |

The refuter left the true layout alone on all four plants. On fi1 the clause stream reached 1,011/1,027 and C1 abstained. Pooling yielded 523 texts. R2's maximum disagreement was 32 characters against a limit of 20. Guarded R0 selected the exact frontier certificate. [Selection audit](../results/layoutdec_1460_20261119/AUDIT.json)

The diagnostic and panel replayed 24,977 and 524 retained keys, respectively. The watchdog interrupted three panel clause runs before any certificate. The 08:23:18 UTC start and 1,200-second engine cutoffs applied to opened synthetic practice. [Panel](../results/layoutdec_1460_20261119/STAGE3.json)

NEXT: Trace the planted frontier path in the matched Finnish floor and stride cases to locate the first search divergence.
