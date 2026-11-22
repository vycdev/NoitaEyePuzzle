# SUPPORTFIRST29

**SUPPORT-CAPS.** The support-first solver reproduced the 29-card W4 practice key. The 29-card W8 English and Finnish searches and the 33-card W4 English search reached their time limits. No new readable text appeared. All practice plaintext was supplied.

| Run | Result | Awake s | CPU s | Peak GiB | Checker calls | Blockers | Wrong-support median |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W4 English, 29-card pilot | Certified | 98.07 | 81.77 | 3.52 | 21 | 20 | 5.00 ms |
| W4 pilot suffix shuffle | Proved impossible | 4.78 | 3.85 | 0.11 | 0 | 0 | — |
| W8 English, 29 cards | Capped | 1800.19 | 1505.43 | 4.13 | 20 | 20 | 2.67 ms |
| W4 English, 33 cards | Capped | 1200.43 | 1035.63 | 4.53 | 20 | 20 | 2.26 ms |
| W8 Finnish, 29 cards | Capped | 1800.20 | 1515.93 | 3.54 | 20 | 20 | 3.99 ms |

The pilot learned 12.31 blockers per minute over the full run. Its 20 wrong-support checks had a 3.88 ms median CPU time and median core size 4.5 literals. The stronger proposal retains 1,018 reads and discards every guessed move route and reset deck before calling the full checker. In the capped searches only the initial 20 proposals reached the checker. The larger proposal formula accounted for nearly all of the runtime. The capped counts reflect each worker's last snapshot. No main certificate triggered a suffix shuffle. With 2.26–3.99 ms median refutations and 1,762.8, 1,161.2 and 1,767.4 seconds spent in proposal solves on the main runs, 43 and 83 cards do not look reachable with this loop. [Run receipts](../results/supportfirst_1595_20261122/)

Both historical certificates and the new pilot certificate replayed all nine messages and 1,027 characters forward, by ciphertext-driven decoding and backward. Both proposal variants matched the full brute-force key sets on the same 12 toys across five to seven cards and both width limits. Each variant matched 956 legal keys across the six possible toys and the empty key sets of the six impossible toys. The pre-freeze comparison caught inherited four-endpoint loop bounds in the W8 checker. The corrected bounds passed both comparisons. The two shorter development projections capped before offering a support set. [Pin and replay checks](../results/supportfirst_1595_20261122/STAGE0.json) · [Toy comparisons and development](../results/supportfirst_1595_20261122/STAGE1.json) · [Frozen plan](../results/supportfirst_1595_20261122/PLAN.md)

The UTC start was 06:05:31 on November 22, 2026. Launch checks required 7 GiB free plus inactive memory and 6 GiB free disk, and the single child was reaped after every run. The searches used the public synthetic packets, so they earned zero recovery-gate credit. The byte-identical development and pilot certificates share one retained file. The frozen search and compact receipts preserve how it was found and checked.
