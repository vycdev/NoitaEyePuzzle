# Dormant W4 whole-text practice job

This specification records a possible follow-up on the open synthetic plants. It has no launch request or running worker. Use the compact variant and exact packet hashes in JOB.json. The 1584 open practice generator can regenerate the pinned inputs. Each packet has supplied full text and floor readers, with nine-message Eye geometry and no copy ties.

| Cards | Languages | Plant cap per language | Matched shuffle cap per language |
| ---: | --- | ---: | ---: |
| 43 | English, Finnish | 5,400 s | 1,800 s |
| 57 | English, Finnish | 10,800 s | 1,800 s |
| 83 | English, Finnish | 21,600 s | 1,800 s |

The proposed sequential search budget is 86,400 awake seconds plus a 3,600-second allowance for preflights and closeout. Try English then Finnish at each size. Use a supplied-key SAT probe to measure each previously untested formula and verify its pins before free search. Charge actual awake seconds and retain CPU seconds separately. Stop on a valid key for a matched shuffle or a physical replay discrepancy. A time or RSS cap leaves a search unresolved.

The worker is `scripts/sl1588_worker.py`. Call it through the one-child `run_child` watchdog in `scripts/wt1586_runtime.py`. Its argument order is `search <variant> <packet> <snapshot> {start} {cap} -`. For the keyed load probe, use `keyed` in place of `search` and the pinned key path in place of `-`. Set cache and temporary paths to the later job's ignored owned directory. Launch a one-thread child only with at least 6 GiB disk and 7 GiB free plus inactive memory. Reap at the limit of 6 GiB RSS or the awake cap. Keep each run's compact counters and only the successful certificate snapshots.

Free search receives no key file. After each plant certificate, check the pinned answer for nine-message forward and backward replay and exact agreement on every emission-relevant row entry. Record the same-variant matched shuffle status. The 83-card keyed load supports a bounded trial under the watchdog. Peak memory and runtime of unbound search await measurement. This is a synthetic whole-text job and carries zero recovery-gate credit.
