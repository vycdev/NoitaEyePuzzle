# ENDREPAIR · Step 1459

**Both 74-letter repairs fit under 4 GiB. Unchanged C1 stayed at 2/4 on the opened plants and 4/4 on development, with four clean controls.** Fi1 stayed at 1,002 of 1,027 letters, five short of the 1,007 threshold. No readable Eye text appeared. [Sealed panel](../results/endrepair_1459_20261119/STAGE3.json) · [C1 grades](../results/endrepair_1459_20261119/GRADE.json)

| Whole release | Variables, TAILENC → endpoint | Constraints, TAILENC → endpoint | Peak GiB, TAILENC → endpoint | First legal, TAILENC → endpoint | Endpoint result |
| --- | ---: | ---: | ---: | ---: | --- |
| Opened fi1, message 7 | 23,046 → 36,867 | 27,404 → 207,348 | 4.009 → 3.028 | 136.77 → 72.32 s | Feasible, 6 distinct fillings |
| Dev EN_a, message 8 | 23,565 → 37,698 | 27,556 → 214,908 | 4.001 → 2.990 | 150.15 → 71.41 s | Optimal in 947.57 s, 8 distinct fillings |

Both pilot exteriors match the earlier watchdog runs. The model rotates the deck, reads the three or four active endpoints from that state, and writes those endpoints simultaneously. Equality carries other positions. The pilot uses one CP-SAT presolve pass, which also differs from the historical runs. In the same-settings EN_c 32-letter check, endpoint transport peaked at 1.567 GiB and TAILENC at 3.192 GiB. [Pilot](../results/endrepair_1459_20261119/STAGE2.json) · [Correctness checks](../results/endrepair_1459_20261119/STAGE1.json)

The published rule takes the highest frozen R2 leader from clause and TAILENC, or from the retained archive if neither supplies a leader. It releases the entire hidden suffix of the lowest-R2 message per unknown letter. No 32-letter fallback was needed. Before publication, 40 seven-card releases matched TAILENC and brute force across 2,295 legal fillings. All eight planted exteriors admitted the planted filling, and both encodings rejected a deliberately wrong legal row. Both independently proved the same 32-letter objective on EN_c (−75,958) and opened fi0 (−65,411). On dev fi0, both optimizers capped, leaving the common optimum between −99,881 and −29,715. The equality proof checks all 78,562 symbolic row permutations and the shared message-prefix transport, and cross-replays both attained scores. [Freeze](../results/endrepair_1459_20261119/FREEZE.json) · [Proofs](../results/endrepair_1459_20261119/STAGE1.json)

| Panel | Plant | Message | Best endpoint | Best pooled | C1 return |
| --- | --- | ---: | ---: | ---: | --- |
| Opened | en0 | — | — | — | Abstained |
| Opened | en1 | 2 | 1,026 | 1,027 | 1,027, R2 |
| Opened | fi0 | 8 | 1,027 | 1,027 | 1,027, guarded R0 |
| Opened | fi1 | 7 | 1,002 | 1,002 | Abstained |
| Dev | EN_a | 8 | 1,027 | 1,027 | 1,014, R2 |
| Dev | EN_c | 2 | 1,025 | 1,026 | 1,025, R2 |
| Dev | en1 | 3 | 1,027 | 1,027 | 1,027, guarded R0 |
| Dev | fi0 | 8 | 1,017 | 1,027 | 1,027, R2 |

En0 had no legal leader. Fi1's release included all 25 wrong letters. Its five changed fillings scored 992–995 correct. The failing link was repair search within the budget. The matched null and SHUFFLED had no leaders. The legal scrambled EN_a and fi0 seeds, made by permuting and re-encrypting their hidden tails, targeted messages 4 and 7. Both abstained. No prior pass became an abstention. The evaluator replayed 52,002 message instances across the old pools and 24 endpoint certificates. Each return and its planted key reproduced all nine ciphertexts, certifying the residual differences. [Union audit](../results/endrepair_1459_20261119/GRADE.json)

Started at 08:08:19 UTC with 94.60 GiB free. The 1453 byte pins, nine-message replays and primary 2/4 union reproduced. The grading command was relaunched with its required `grade` argument against the sealed outputs. The named PORTFOLIO38 development archive dependencies were read from lane 1, the opened 1438 archive from lane 3, and all writes were local. This was opened synthetic practice. No handoff was written. [Preflight](../results/endrepair_1459_20261119/STAGE0.json) · [Closeout](../results/endrepair_1459_20261119/CLOSEOUT.json) · [Bulk hashes](../results/endrepair_1459_20261119/BULK_MANIFEST.json)

| Date | Step | Solver | Version | Known letters | Result | Budget |
| --- | ---: | --- | --- | --- | --- | --- |
| 2026-11-19 | 1459 | fg1412 + clause and retained TAILENC + endpoint repair, unchanged C1 | L1249, names unknown, 29 cards | 3/8 (385 / 1,027) | Opened 2/4, dev 4/4, clean controls | fg1412 14,400 s archive + clause 1,800 s + endpoint repair 1,200 s, with legacy TAILENC certificates reused |

NEXT: Test frozen five-gram-guided branching for whole-message endpoint repair on synthetic plants under the same bigram objective and C1.
