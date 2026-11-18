# TAILSOLVE · step 1437

**Two readable synthetic English texts passed C1.** The Finnish repair reached 1,012 of 1,027 correct letters and re-encrypted all nine messages. C1 abstained on it, leaving the panel at **2/4** at the 1,007-letter threshold. The saved 1400 null had zero certificates and C1 abstained. [Sealed panel](../results/tailsolve_1437_20261118/STAGE2.json) · [Grades](../results/tailsolve_1437_20261118/STAGE3.json)

| Arm | Plant | Correct letters, start → final | R2 mean, start → final | Spans tried / exhausted | Messages by pass | C1 correct | Peak MiB |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: |
| TAIL | EN_a | 1,001 → 1,001 | −2.37149 → −2.37149 | 9 / 0 | 8, 3, 2 | Abstain | 59.0 |
| TAIL | EN_c | 1,025 → 1,025 | −1.93353 → −1.93353 | 9 / 0 | 2, 3, 1 | 1,025 | 60.2 |
| TAIL | en1 | 1,027 → 1,027 | −2.04802 → −2.04802 | 9 / 0 | 3, 2, 1 | 1,027 | 60.3 |
| TAIL | fi0 | 1,005 → 1,012 | −2.64415 → −2.60094 | 18 / 12 | 8, 2, 3 twice | Abstain | 86.2 |
| RANDOM | EN_a | 1,001 → 1,001 | −2.37149 → −2.37149 | 9 / 0 | 4, 9, 7 | Abstain | 60.0 |
| RANDOM | fi0 | 1,005 → 1,005 | −2.64415 → −2.64415 | 9 / 9 | 4, 9, 7 | Abstain | 66.7 |

The pilot exhausted fi0's 64-letter and 73-letter tails on messages 2 and 3 in 0.038–0.061 seconds. The panel repeated those completions in 0.075–0.112 seconds. The three whole-tail completions in the fi0 random control took 0.097–0.124 seconds. Each completed whole span had one legal filling. [Pilot](../results/tailsolve_1437_20261118/PILOT.json) · [Span details](../results/tailsolve_1437_20261118/STAGE3.json)

**EN_a ran out of solve time.** Its 74-letter message 8 tail reached 120 seconds with zero enumerated fillings. The fixed exterior left 26 ambiguous reset-name slots and 24 unforced move rows. The search visited about 417 text and key nodes per second. **On fi0, the planted tail was outside the first 2,000 fillings and C1 withheld the improved certificate.** The 32-letter message 8 release supplied the seven-letter gain. Both whole message 8 runs hit the filling cap in 1.19–1.37 seconds. R2's consensus candidate was 206 letters from one top-20 candidate, above the limit of 20. Guarded R0 picked the repair before its worst-message check, which scored −4.104 against the Finnish floor of −3.249. Both random controls omitted message 8. [Selector replay](../results/tailsolve_1437_20261118/FI0_SELECTOR.json)

The rebuilt engine matched all eight prefix hashes. All 477 saved certificates passed independent replay and the two error maps matched step 1434. The two missing evaluator files were read from their original pinned lane 3 paths. The solver matched brute force in 49 seven-card spans, including 17 with two fillings. The planted toy stayed fixed across nine releases and a legal wrong row was rejected. In the report-only full-size check, unrestricted search missed both planted message 8 tails. Supplying the candidate suffix to check membership yielded a legal key in 1.506 seconds for EN_a and 0.128 seconds for fi0. The pilot and panel received no candidate suffixes. [Pin check](../results/tailsolve_1437_20261118/STAGE0.json) · [Solver checks](../results/tailsolve_1437_20261118/STAGE1.json)

Freeze `f31350bf1` fixed the three-message targeting rule, R2 order and per-span caps at 120 seconds or 2,000 distinct fillings. The run started at 21:51:34 UTC with 110 GiB free. Grading finished at 4,554 awake seconds. All children were reaped under the 4 GiB watchdog. The reused synthetic panel earns zero fresh-gate credit. [Freeze](../results/tailsolve_1437_20261118/FREEZE.json) · [Regeneration and hashes](../results/tailsolve_1437_20261118/BULK_MANIFEST.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-18 | 1437 | Glyph-propagating suffix DFS plus saved adaptive P and C1 | 29-card L1249, `f31350bf1` | 385 / 1,027 | C1 2/4, one repair, null 0 | 1,800 s saved pool + up to 1,200 s repair per plant |

NEXT: Test an exact best-tail search with an admissible R2 bound on the capped synthetic tails and check whether the best certificate clears the frozen C1 guard.
