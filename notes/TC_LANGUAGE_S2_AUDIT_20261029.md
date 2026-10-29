# TC confirmation language S2 count audit — 2026-10-29

**COUNT AUDIT COMPLETE.** All 1,024 selected synthetic TC cases were authenticated and independently recounted; all saved S2 values and every pair-level opportunity and count agreed. No readable text appeared or was sought. The four frozen pooled S2 containment flags remain true; all eight language flags are true, so there are **0 split flags differing from pooled and no split containment failures**.

Each cohort has 256 cases, 128 English and 128 Finnish. The source book ID and language were checked against the nine-book manifest and the exact balanced trial schedule; trial/level and score metadata were joined and verified. Uniform controls were excluded. The nine packet, score and job files matched their committed manifest sizes and hashes; the three protocol hashes also matched. The frozen protocol, file pins, code hash and selection are in [PROTOCOL.json](../results/tc_language_s2_audit_20261029/PROTOCOL.json).

The counter compares each eligible pair after its first mismatch, lags 1–32, capped by the shorter actual length. It excludes the mismatch itself, pairs without a shared prefix, and pairs censored before a mismatch, matching the historical counter. Before bulk aggregation, boundary/censoring fixtures, rank fixtures and the first two English and two Finnish cases in each cohort passed; [PRECHECK_PASS.json](../results/tc_language_s2_audit_20261029/PRECHECK_PASS.json) was hashed and sealed. Independent frequency-based order statistics and classification checks agreed with all sorted results.

Central 95% endpoints are inclusive order statistics, ranks 7 and 250 for pooled n=256 and 4 and 125 for language n=128. Counts at 66 appear in both the ≤ and ≥ columns.

| Cohort | Group | n | Min / median / max | Ranks | Central 95% | ≤66 | =66 | ≥66 | Contains 66 |
|---|---|---:|---|---|---|---:|---:|---:|---|
| 109-L2 | pooled | 256 | 41 / 104 / 192 | 7, 250 | [59, 178] | 20 | 3 | 239 | Yes |
| 109-L2 | en | 128 | 41 / 107 / 188 | 4, 125 | [59, 180] | 9 | 1 | 120 | Yes |
| 109-L2 | fi | 128 | 53 / 100 / 192 | 4, 125 | [59, 176] | 11 | 2 | 119 | Yes |
| 109-L3 | pooled | 256 | 34 / 106 / 206 | 7, 250 | [49, 187] | 19 | 1 | 238 | Yes |
| 109-L3 | en | 128 | 38 / 111 / 206 | 4, 125 | [58, 190] | 7 | 1 | 122 | Yes |
| 109-L3 | fi | 128 | 34 / 98.5 / 198 | 4, 125 | [46, 168] | 12 | 0 | 116 | Yes |
| 113-L3 | pooled | 256 | 43 / 103.5 / 238 | 7, 250 | [53, 192] | 26 | 0 | 230 | Yes |
| 113-L3 | en | 128 | 43 / 105.5 / 233 | 4, 125 | [51, 192] | 11 | 0 | 117 | Yes |
| 113-L3 | fi | 128 | 47 / 100.5 / 238 | 4, 125 | [53, 184] | 15 | 0 | 113 | Yes |
| 126-L3 | pooled | 256 | 43 / 106 / 224 | 7, 250 | [52, 179] | 16 | 0 | 240 | Yes |
| 126-L3 | en | 128 | 43 / 110.5 / 224 | 4, 125 | [58, 183] | 7 | 0 | 121 | Yes |
| 126-L3 | fi | 128 | 46 / 102.5 / 221 | 4, 125 | [51, 167] | 9 | 0 | 119 | Yes |

| Cohort | Pooled | English | Finnish | Split flags different from pooled |
|---|---|---|---|---:|
| 109-L2 | Yes | Yes | Yes | 0 |
| 109-L3 | Yes | Yes | Yes | 0 |
| 113-L3 | Yes | Yes | Yes | 0 |
| 126-L3 | Yes | Yes | Yes | 0 |

All twelve intervals and medians agree with the existing confirmation receipts; there is no S2 caption correction. These overlapping descriptive summaries are not independent tests, a new false-positive estimate, or a revised gate. Per-language containment does not prove source robustness; a failure would not falsify the cipher family. The step 113 late-prerequisite limitation remains, and this audit neither repairs it nor authorizes recovery or Eye access.

The generated per-record receipt is ignored and pinned by size and SHA-256 in [BULK_RECEIPT.json](../results/tc_language_s2_audit_20261029/BULK_RECEIPT.json); compact count tables, precheck and protocol are committed. No plants or source/mechanism changes were made.

Exact commands, from the repository root, in sequence:

```sh
/Users/vycdev/eyeloop/venv/bin/python results/tc_language_s2_audit_20261029/step138_audit.py freeze
/Users/vycdev/eyeloop/venv/bin/python results/tc_language_s2_audit_20261029/step138_audit.py precheck
/Users/vycdev/eyeloop/venv/bin/python results/tc_language_s2_audit_20261029/step138_audit.py bulk
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
```
