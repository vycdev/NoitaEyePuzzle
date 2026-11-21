# BLINDGATE360 frozen synthetic protocol

Use four distinct public prose roots drawn once each, two English and two Finnish. Each uses the 1554 L1249 generator with the nine Eye-geometry lengths, shared openings, 18 copy windows, floor readers, and 29 cards. Supply 360 letters as prefixes of lengths 34, 36, 42, 35, 48, 43, 41, 41, and 40. The plant keys must pass both formulas before launch. The cohort and evaluator secrets were committed by hash before recovery. Supplied-key eligibility is **INELIGIBLE**. [Pre-draw freeze](PREFREEZE.json) · [Cohort](COHORT.json) · [Sources](SOURCE_RESERVATION.json)

For the tied arm and each shuffle, detect windows and derive ties independently using ciphertext only, the frozen background geometry, the deterministic 1558 minimum-repair list capped at 5,000 entries, and the 1554 four-cell trim. The untied arm appends zero copy clauses. Within each root, both arms receive the same packet and prefix domains. The four shared controls shuffle the suffix in each body separately, preserve its multiset, the nominal prefix and background cells, and avoid adjacent equal cards. Use their tied formulas for both verdicts.

| Cell | Tie file SHA-256 |
|---|---|
| EN0-SHUFFLE | `5f533c3541ff645a7c1df3b5e6c5fcd555e8e7dcdf9c282914f7cfde10f6fa49` |
| EN0-TIED | `54ffc4a0136fc662bad70db14c1723e6994955b1d3fddf59e1234e0022ac7329` |
| EN1-SHUFFLE | `5f533c3541ff645a7c1df3b5e6c5fcd555e8e7dcdf9c282914f7cfde10f6fa49` |
| EN1-TIED | `aa482232ecb847597b810db7a93869fbfff0ffb778b24f94554cfd02bae6d598` |
| FI0-SHUFFLE | `5f533c3541ff645a7c1df3b5e6c5fcd555e8e7dcdf9c282914f7cfde10f6fa49` |
| FI0-TIED | `a77d18ce8d382d298fe1f22f49d710d1a65a3d16cc8e5b899ec143333c4db610` |
| FI1-SHUFFLE | `5f533c3541ff645a7c1df3b5e6c5fcd555e8e7dcdf9c282914f7cfde10f6fa49` |
| FI1-TIED | `6a8f11b15cb00f573d527afd45aa530381cf31f98bf1820db63a139ffd67f68d` |

Run EN0, EN1, FI0, and FI1 in that order. Launch each root's tied arm then its untied arm as a concurrent pair. Wait for both arms before advancing. Give each root run 7,200 awake seconds. Run the four shuffles afterward in two consecutive pairs in the same order at 4,200 awake seconds each. Use the single frozen 1549 E+P construction order, CaDiCaL seed 1409, the pinned scoring tables and C1 selector, and the 1544 collection window of up to 400 distinct legal texts, with the 0.8-second snapshot reserve and no post-certificate tail. Use one thread per child, a 4 GiB watchdog and at least 6 GiB free at every launch. [Pins](PINS.json) · [Machine-readable protocol](PROTOCOL.json)

**BLIND360-PASS** requires at least three of four tied C1 picks with 1,007 or more of the 1,027 letters correct, zero wrong picks, and four silent or UNSAT shuffles. **UNTIED360-PASS** has the same rule on the four untied roots and the same tied shuffles. Replay the supplied and selected legal keys independently against all nine messages, including their prefix and the chosen arm's constraints. Exact matching ciphertext for both keys certifies each residual. A selected root below 1,007 or any shuffle pick counts as wrong. A silent shuffle returns an eligible solver snapshot, has C1 abstain, and has no admitted text at or above the four-gram floor of −2.46. A cap with no snapshot fails. A capped root with no certificate also fails.

Report the first admitted certificate's awake and process CPU seconds, and whether it came under 1,200, 3,600, or 7,200 awake seconds. Capture CPU time as the engine first writes the legal certificate. A root miss with no certificate is a wall. A miss with legal texts is a muddle. Report TIES-HELP or TIES-HURT for a one-arm hit, and EVEN when the two outcomes agree. Use the sign of the hit-count difference for the overall label. These diagnostics carry no grading weight.

Checkpoint after every cell and at least every minute while active. On restart, keep completed cells and charge incomplete attempts against their own budget before restarting their search. Keep their snapshots in the attempt records. Apply C1 to the completed attempt's admitted pool and include charged prior time in its first-certificate timing. CPU is left unknown if an abandoned attempt could not be reaped. Seal all 12 completion receipts, pools and decisions before the evaluator opens any answer. The opened rehearsal uses 1558 EN0 at 600 seconds per arm, followed by a 60-second opened shuffle used to exercise restart after pair completion. Run the job with `LONGJOB_WORKERS=2` and `~/eyeloop/venv/bin/python -B scripts/bg1565_job.py --resume`.
