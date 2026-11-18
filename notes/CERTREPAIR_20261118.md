# CERTREPAIR · step 1434

**Readable synthetic English remained in two C1 returns. Window repair left EN_a at 1,001 and fi0 at 1,005 of 1,027.** C1 stayed at 2/4 at the 1,007-letter bar. The matched null was UNSAT with zero certificates. No fresh-gate handoff was written.

| Case | Method | Correct letters, start → final | R2 mean, start → final | Accepted / finished windows | C1 / R2 / guarded R0 | Peak GiB |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| EN_a | REPAIR | 1,001 → 1,001 | -2.371 → -2.371 | 0 / 22 | — / — / — | 2.24 |
| fi0 | REPAIR | 1,005 → 1,005 | -2.644 → -2.644 | 0 / 24 | — / — / — | 1.80 |
| EN_c | REPAIR | 1,025 → 1,025 | -1.934 → -1.934 | 0 / 23 | 1025 / 1025 / — | 2.71 |
| en1 | REPAIR | 1,027 → 1,027 | -2.048 → -2.048 | 0 / 24 | 1027 / — / 1027 | 3.32 |
| EN_a | RANDOM | 1,001 → 1,001 | -2.371 → -2.371 | 0 / 24 | — / — / — | 1.54 |
| fi0 | RANDOM | 1,005 → 1,005 | -2.644 → -2.644 | 0 / 24 | — / — / — | 1.55 |
| 1400 null | P | — | — | 0 / 0 | — / — / — | 1.96 |

Every retained certificate re-encrypted all nine messages. Peak GiB is for the new run. [Panel seal](../results/certrepair_1434_20261118/STAGE2.json) · [Grades](../results/certrepair_1434_20261118/STAGE3.json)

The targeted windows collectively reached 26/26 EN_a errors and 22/22 fi0 errors. The widest coverage in one window was 25 and 20, respectively. Random windows collectively reached 13/26 and 5/22. All 93 targeted and 48 random windows hit their time limits without certifying a new filling. Neither saved pool supplied another certificate whose differences from the initial leader fit within a targeted release. [Saved-window compatibility](../results/certrepair_1434_20261118/DIAGNOSTIC.json)

Freeze `490b5dfe3` set four centers per window, eight groups at each radius of 3, 6 and 12, and a 32-filling cap per window. It held out-of-window letters fixed and let the key vary. C1 reranked the saved pool with its R2 leader replaced by the final repair. [Freeze](../results/certrepair_1434_20261118/FREEZE.json)

The rebuilt P engine matched all eight EN_a prefix certificates in order, starting at 966 correct letters. All 477 saved certificates loaded from their sealed pools and passed physical replay. Both misses were in message 8. EN_a differed at 26 positions spanning 85–119, in runs of 1, 5, 8, 5, 6 and 1. fi0 differed at 22 positions spanning 88–118, in runs of 1, 1, 1, 2, 7, 7 and 3. R2 favored the plant in both cases, by 0.303 and 0.272 log-score units per hidden letter. [Pin checks and exact positions](../results/certrepair_1434_20261118/STAGE0.json)

After correcting the toy adapter, the seven-card oracle checked 26 starting keys and 182 windows. Full-width repair found the exhaustive optimum from every key and improved on both planted seeds. The scheduled repair kept the longer planted text and improved the shorter one under R2. [Toy checks](../results/certrepair_1434_20261118/STAGE1.json)

Started at 20:15:51 UTC with 111 GiB free. Each plant used a saved pool budgeted at 1,800 seconds and up to 1,200 awake seconds of repair. Individual SAT calls could overrun the 45-second window target. Twenty-three windows exceeded 46 seconds, with a maximum of 91.0 seconds. The watchdog reaped EN_a at its case cap. All children were reaped, peak memory was 3.32 GiB and grading finished after 5,328 awake seconds. [Timing audit](../results/certrepair_1434_20261118/TIMING_AUDIT.json) · [Bulk and replay pins](../results/certrepair_1434_20261118/BULK_MANIFEST.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-18 | 1434 | Adaptive P plus exact window repair | L1249, 29 cards, python-sat 1.9.dev17 | 385 / 1,027 | C1 2/4, R2 1/4, 0 accepted repairs, null 0 | 3,000 s per plant including saved pool, 1,200 s null P, 4 GiB per child |

The reused synthetic panel earns zero fresh-gate credit. NEXT — Test a compact exact solver that frees an entire suspect message suffix and propagates each glyph between appearances on fresh synthetic plants.
