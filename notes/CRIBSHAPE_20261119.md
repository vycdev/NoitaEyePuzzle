# CRIBSHAPE · Step 1464

**Evenly spread blocks offered no recovery gain at 3/8.** They fixed fewer move rows on two of the four plants and left more legal move rows on all four. Neither new pilot produced a complete solver model, a certificate, or readable text. The frozen rule stopped the full panel. [Pilot grades](../results/cribshape_1464_20261119/STAGE2.json)

## Pilot and C1 returns

| Opened case | Stored prefix C1 | New block C1 | Block pilot |
| --- | --- | --- | --- |
| en0 | Abstained | Abstained | 0 certificates in 1,424.9 s, 4 GiB watchdog |
| en1 | 1,027/1,027, R2 | Gated out | Outside pilot |
| fi0 | 1,027/1,027, guarded R0 | Gated out | Outside pilot |
| fi1 | Abstained, best 1,002/1,027 | Abstained | 0 certificates in 1,799.4 s, time cap |
| Matched null and SHUFFLED | Both abstained | Gated out | Outside pilot |

The sealed searches had 801,444 and 1,169,048 conflicts, respectively. Endpoint repair needed a legal leader. Both block controls were prepared with the historical shuffle seeds. [Sealed pilot](../results/cribshape_1464_20261119/PILOT_SEALED.json) · [Control framing](../results/cribshape_1464_20261119/FREEZE.json)

## Root propagation

Each cell gives fixed move rows, fixed letters, and the sum of legal move rows remaining across the 27 letters. Fixed move counts include the structural row. Legal rows are those compatible with the propagated arcs for that letter. The receipts give the 27 individual counts. [Root audit](../results/cribshape_1464_20261119/STAGE2_ROOT.json)

| Known | Opened plant | Prefix (P) | Blocks (B) |
| --- | --- | ---: | ---: |
| 3/8 | en0 | 1 / 385 / 60,120 | 1 / 391 / 86,805 |
| 3/8 | en1 | 4 / 385 / 13,841 | 1 / 391 / 83,745 |
| 3/8 | fi0 | 1 / 385 / 69,282 | 1 / 391 / 83,045 |
| 3/8 | fi1 | 3 / 385 / 77,705 | 1 / 392 / 81,552 |
| 1/4 | en0 | 1 / 257 / 62,621 | 1 / 263 / 86,410 |
| 1/4 | en1 | 1 / 257 / 21,570 | 1 / 263 / 85,986 |
| 1/4 | fi0 | 1 / 257 / 71,197 | 1 / 263 / 83,078 |
| 1/4 | fi1 | 1 / 258 / 82,998 | 1 / 264 / 86,384 |

The native exporter uses the reset-anchored first block. The clause engine carries the deck through every interior gap, with unit clauses at later known letters. At 3/8, the block formulas started with 13.08–13.41 million clauses per plant, compared with 3.67–5.91 million for prefixes. The exact block-count formula gives one five-letter block in the 117-letter message at 1/4. [Frozen masks and settings](../results/cribshape_1464_20261119/FREEZE.json)

## Replay and checks

The stored 1459 prefix union reproduced 2/4 opened and 4/4 development passes and four control abstentions. The known keys round-tripped all 72 plant messages. On 24 seven-card toys, the engine matched all 545 legal keys and 25 distinct texts and rejected a wrong letter in a later block under the planted key. All 16 full-size B masks admitted the planted keys. Two stored 1453 cases with coincident masks matched byte for byte after timing and memory telemetry were removed. [Prefix replay](../results/cribshape_1464_20261119/STAGE0.json) · [Exactness checks](../results/cribshape_1464_20261119/STAGE1.json)

The first failing link was root propagation. The 25% gain criterion held on 0/4 plants, and neither pilot supplied the independent route past it, a certificate at 1,007/1,027 or better. One middle block is worth testing to preserve more of the reset-anchored prefix. The development and quarter-fraction searches were gated out. This opened practice earns no fresh-gate credit. [Stage 4 disposition](../results/cribshape_1464_20261119/STAGE4.json)

| Step | Tier | Puzzle framing | Known | Result |
| ---: | ---: | --- | --- | --- |
| 1464 | 1 | L1249, 29 cards, names unknown, readers supplied | 3/8 (385/1,027), B | Pilot 0/2 legal certificates; full panel gated out |

Started at 10:27:44 UTC with 91.55 GiB free. The pilot closed at 2,928.4 measured awake seconds. All 62 timed children were reaped. Archive reads used named, previously graded synthetic runs. [Closeout](../results/cribshape_1464_20261119/CLOSEOUT.json)

NEXT: Audit a 3/8 layout with one seven-letter middle block per message and all other known letters in the opening prefix.
