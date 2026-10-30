| Tier | Item | Scope | Result | Limitation |
|---|---|---|---|---|
| 1 | step417 independent historical sampler profile | Six authenticated synthetic packet inputs; fixed-work 65,536-proposal excluded N7/N9 pilots and empty-directory repeats | PILOT_STOP: pilot hits 1/65,536 and 913/65,536; exact repeat and physical witness checks pass. Doubled frozen forecast plus reserve 13,325.662s exceeds 10,422.164s remaining. | 0/12 main streams; no N11 measurement or six-packet comparison. Forecast deliberately conservative; kernel and exact source scorer shared. [Report](../HISTORICAL_SAMPLER_STALL_INDEPENDENT_PROFILE_20261030.md). |

The two excluded pilot streams reproduced their counts, witnesses, anonymous classes and source scores exactly. Their frozen runtime forecast exceeded the allowed budget, so the requested main profile did not run and no new cipher or recovery conclusion follows.
