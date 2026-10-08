# Attempt 06 frozen-selection diagnostic

This is a post-answer diagnostic of the four already-frozen synthetic selections. It performs no search, optimization, parameter fitting, or selection edits. The diagnostic freeze and execution marker were recorded before reading the generated solver input, separate truth, or finalist records. Integrity hashes and access timing are recorded in `DIAGNOSTIC_FREEZE.json` and `ACCESS_RECEIPT.json`.

Each case is chronologically legal under an independent replay for both the selected and planted maps. Every selected map differs from truth at exactly one of 83 labels. The label frequencies are 1, 2, 3, and 4 of the 914 ciphertext events, consistent with a rare-label ambiguity. The truth character has a singleton class in EN_725 and FI_725; in EN_925 and FI_925 its class size is two.

| Case | One differing label | Changed events | True map in 16 finalists? | Selected ? truth raw text | Selected ? truth channel | Selected ? truth joint | Diagnosis |
|---|---:|---:|---|---:|---:|---:|---|
| EN_725 | 50: Z?B | 1 | Yes | +14.3243 | ?6.3561 | +7.9682 | Search retained truth, but the fixed objective preferred the wrong map. |
| EN_925 | 80: P?R | 2 | No | ?8.6725 | ?15.9866 | ?24.6592 | Truth scored better, but was absent from the finalist set: search/finalist miss. |
| FI_725 | 51: ??? (U+00D6?U+00C4) | 3 | No | +49.8349 | ?14.5175 | +35.3174 | Objective preferred the wrong map; truth was also absent from finalists. |
| FI_925 | 28: Y?I | 4 | No | ?2.7298 | ?20.6418 | ?23.3716 | Truth scored better, but was absent from the finalist set: search/finalist miss. |

Thus two errors are explained by objective preference when comparing the frozen selected map directly to truth (EN_725 and FI_725); two are search/finalist misses where the fixed objective favors truth (EN_925 and FI_925). FI_725 has both a search omission and an objective preference for the wrong map. The uniform recency channel penalizes the selected map in all four cases.

`DIAGNOSTIC_RESULT.json` contains the numerical decomposition and independent legality results. `BODY_SCORE_DETAILS.json` gives each body?s selected and true raw-text scores; `DIAGNOSTIC_MENU.json`, `DIAGNOSTIC_FREEZE.json`, and `ACCESS_RECEIPT.json` preserve the pre-read protocol and hashes. This is synthetic post-answer diagnosis, not a new recovery result or an actual-data claim.
