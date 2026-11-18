# CLAUSEGUIDE · step 1426

**Readable synthetic English appeared in two C1 returns. Both arms left EN_a and fi0 below 98%.** P won the frozen tie-break. C1 returned two of four 3/8 plants, and R2 alone returned one. The 1400 null was UNSAT with zero certificates. No handoff was written.

| Stage and case | Arm | Pool | First / best | Best R2 rank | C1 / R2 / guarded R0 | Peak GiB |
| --- | --- | ---: | --- | ---: | --- | ---: |
| Pilot EN_a | P | 241 | 966 / 1,001 | 1 | — / — / — | 2.352 |
| Pilot EN_a | G | 0 | — | — | — / — / — | 3.324 |
| EN_a | P | 400 | 966 / 1,001 | 1 | — / — / — | 2.587 |
| EN_a | G | 0 | — | — | — / — / — | 3.185 |
| 1413 fi0 | P | 21 | 817 / 1,005 | 1 | — / — / — | 3.829 |
| 1413 fi0 | G | 3 | 837 / 837 | 2 | — / — / — | 3.321 |
| EN_c | P | 44 | 1,025 / 1,026 | 3 | 1,025 / 1,025 / — | 3.168 |
| 1413 en1 | P | 12 | 1,027 / 1,027 | 1 | 1,027 / — / 1,027 | 3.690 |
| 1400 null | P | 0 | — | — | — / — / — | 2.312 |
| Q25_EN | P | 0 | — | — | — / — / — | 2.087 |

The bar was 1,007 of 1,027 letters with legal re-encryption of all nine messages. Dashes in the decision column mean abstention. Best rank uses the frozen five-gram order. [Pilot](../results/clauseguide_1426_20261118/STAGE2.json) · [Comparison](../results/clauseguide_1426_20261118/STAGE3.json) · [Confirmation](../results/clauseguide_1426_20261118/STAGE4.json) · [Quarter](../results/clauseguide_1426_20261118/STAGE5.json)

P passed the pilot at 1,001, with scores ranging from 944 to 1,001 and median 966. It reached 400 texts in 796.5 seconds. The fi0 pool rose from 11 in step 1420 to 21, with the same 1,005 best. Q25_EN ran 2,399.8 seconds with 582,684 conflicts and zero complete proposals. [Pilot distribution](../results/clauseguide_1426_20261118/PILOT_EN_A_P.json)

The rebuilt 1420 engine matched all 50 prefix hashes in order, starting at 966, and stopped at the cap in 326.8 seconds. Both arms matched exhaustive toy sets of two and four texts. Five planted keys re-encrypted 45 messages. The unguided 7/16 control matched the stock key and counters. G started from the same formula and found a different legal first text. [Replay](../results/clauseguide_1426_20261118/STAGE0.json) · [Checks](../results/clauseguide_1426_20261118/STAGE1.json)

Freeze `cd3353196` reached origin before the pilot. P raised the cap to 400. G added fixed phases from the packet's R2 model and known neighbours. C1 tries R2 first and falls back to guarded R0. [Freeze](../results/clauseguide_1426_20261118/FREEZE.json)

The original P fi0 run lacked a reaping receipt after a macOS signal error. Its unscored snapshot was preserved, and a reaped solo retry used the same settings and 1,800-second cap. Q25_EN ran through the loop restart. Closeout verified its saved seal after the reporting pipe broke. Initial filename discovery traversed the results directory. Content reads used named synthetic practice files. [fi0 recovery](../results/clauseguide_1426_20261118/ORIGINAL_FI0_SEALED.json) · [Quarter seal](../results/clauseguide_1426_20261118/QUARTER_SEALED.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-18 | 1426 | Adaptive CaDiCaL with optional phases | L1249, 29 cards, python-sat 1.9.dev17 | 385 or 253 of 1,027 | C1 2/4, R2 1/4, zero quarter certificates | 600 s pilots, 1,800 s plants, 1,200 s null, 2,400 s quarter, 4 GiB per child |

Started at 17:03:19 UTC with 89 GiB free. The ladder closed at 11,188.6 awake seconds. These reused synthetic runs earn zero fresh-gate credit. [Bulk hashes and regeneration](../results/clauseguide_1426_20261118/BULK_MANIFEST.json)
