# LONGBUDGET — step 1394

**The Mac runner accepted `longbudget_1394` at 2026-11-17 23:58:50 UTC.** It has seven synthetic practice cases, 14,400 seconds per case, two workers, and an 18-hour runner limit. No new readable text appeared in the setup runs. The long-job results are pending.

The frozen binary, build flags, evaluator and tables matched the 1386 pins. The 300-second development en0 replay matched all 10,899 logged branch records byte for byte against the same-length historical prefix. It found zero certificates.

All seven packs were kept. They include 1389 en0, en1, fi1 and null_en0, both 1360 English plants, and 1378 development en1. Both conversions preserve the original ciphertext, supplied readers and 449-position prefix. Independent pull and push replay reproduced all 54 messages across the six planted keys. The null preserved each matching prefix and suffix multiset. The job reads only the solver packs. A validation fixture was briefly written in another task-local directory and moved under `answers/` before submission. It was never staged.

The 600-second en1 pilot expanded 8,537 states and found zero certificates. The sandbox blocked the `/usr/bin/time -l` memory line. The frozen decoder recorded 147,636,224 bytes (140.8 MiB) of peak RSS. The parent and decoder agreed exactly in a 30-second kernel-accounting cross-check. The linear four-hour projection was 3.30 GiB, below 6 GiB. The 60-second restart test skipped the sealed en1, reran the interrupted en0, and ended with two unique completions. R2 matched the frozen implementation on 240 checks.

R2 will be graded at 1,200, 3,600, 7,200 and 14,400 seconds. At full budget, three of five English plants and fi1 must return at least 1,007 of 1,027 correct characters with legal same-ciphertext witnesses. The null must remain unreadable and yield no R2 return. This is a test on revealed practice packs.

| Date | Step | Solver | Version | Known characters | Result | Budget |
|---|---:|---|---|---|---|---|
| 2026-11-17 | 1394 | 1378 decoder plus R2 | L1249, 29 cards, blank names, supplied readers | 449/1,027 (7/16) | Accepted, 7 packs pending | 14,400 s/case |

Start 2026-11-17T23:36:24Z with 82.02 GiB free. Acceptance came 182 seconds after submission and was observed after 1365.2 measured awake seconds. All 836 files in the older job archive matched the 1391 manifest before submission. The Eye input stayed untouched. [Plan and receipts](../results/longbudget_1394_20261117/)

NEXT: Grade the sealed long-budget outputs at all four cutoffs under the frozen R2 and equivalence rules.
