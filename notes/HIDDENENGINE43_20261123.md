# Whole-message search with hidden letters · Step 1699

**Readable English and Finnish practice text appeared.** The whole-message engine read two of three opened plants at 960 supplied letters. English 76681 reached the search limit, leaving the fresh sealed panel gated off. [Opened results](../results/hiddenengine43_1699_20261123/STAGE2_OPENED.json)

**Tracked number — 43 cards, 960 letters supplied, opened, 2/3 reads.** The sealed 43-card rung remains untested.

| Opened plant | Whole-message result | Search awake seconds | Distinct rows widened / pins dropped | Eight-pin reference |
| --- | --- | ---: | ---: | --- |
| Long-job English | 1,027/1,027, 67/67 hidden | 53.14 to replay | 0 / 0 | 1,027/1,027 in 63.74 s |
| English 76681 | Capped without a key | 1,799.85 | 24 / 8 | Exhausted in 34.15 s |
| Finnish 1665 | 1,025/1,027, 65/67 hidden | 100.24 to replay | 18 / 7 | 1,026/1,027 in 50.67 s |

Both recovered texts re-encrypted all nine messages exactly under legal keys. The two Finnish differences in the whole-message reading and the one in the eight-pin reading were all in hidden suffixes. The whole-message searches spent another 128.91, 128.91 and 129.11 awake seconds respectively on proposals. The earliest replay including proposal work was 182.05 seconds for long-job English and 229.35 seconds for Finnish 1665. The English 76681 search freed 16 rows and made 85 widening steps, with eight used planted moves still beyond the final cuts. [Freeze](../results/hiddenengine43_1699_20261123/FREEZE.json) · [Opened results](../results/hiddenengine43_1699_20261123/STAGE2_OPENED.json)

The Finnish shuffle exhausted the whole-message formula in 421.92 seconds. The two English shuffles reached the 900-second limit without a key and remain unresolved. All three eight-pin comparisons exhausted under their respective fixed pins. Each shuffle shared the proposal and root constraints from its identical supplied prefix. [Opened results](../results/hiddenengine43_1699_20261123/STAGE2_OPENED.json)

## First-choice proposal and longer prefixes

| Supplied letters | Long-job English | English 76681 | Finnish 1665 |
| --- | ---: | ---: | ---: |
| 960 | 918/960 | 153/960 | 848/960 |
| 999 | 954/999 | 158/999 | 883/999 |
| 1,027 | 985/1,027 | 161/1,027 | 916/1,027 |

These counts measure how many supplied-prefix ciphertext positions the first-choice key reproduced. English 76681 stayed near 16 percent even with every letter supplied, and seven of its eight pins were wrong at every level. The same plant had a poor starting fit with every letter supplied. At 960, the planted move ranked first on 3 of 25 used supplied-prefix rows for English 76681, 19 of 20 for Finnish 1665, and 26 of 26 for long-job English. The receipt records ranks for each used row. Raw first-replay grades apply because no frozen step 1698 ending rule was available on origin main at the freeze. [Proposal diagnostics](../results/hiddenengine43_1699_20261123/STAGE1.json)

| English 76681 comparison | Result | Search awake seconds | Distinct rows widened / freed / pins dropped | Used planted moves outside final cuts |
| --- | --- | ---: | ---: | ---: |
| 999 letters supplied | Capped without a key | 1,799.60 | 22 / 9 / 8 | 12 |
| 1,027 letters supplied | Capped without a key | 1,799.61 | 23 / 7 / 8 | 12 |

The longer-prefix comparisons were for diagnosis. [999 letters](../results/hiddenengine43_1699_20261123/RUNG_999.json) · [1,027 letters](../results/hiddenengine43_1699_20261123/RUNG_1027.json)

## Checks and resources

All nine supplied-key cases passed the full-message formula and independent forward and reverse replay. Four 7–11-card audits checked 12,240 literal keys and matched every legal key and all 45 hidden letters across the three positive cases. An altered-suffix case had no legal key. The original 960-letter mask and the proportional 999-letter mask each supported all three matched shuffles. At 1,027 supplied letters the exact shuffle rule has no eligible cells. The preflight receipt preserves the correction to the 960 crop adapter and the replacement of the generic factorial toy move menu with exact enumeration of legal moved supports. [Preflight](../results/hiddenengine43_1699_20261123/STAGE0.json) · [Corrections](../results/hiddenengine43_1699_20261123/PREFLIGHT_CORRECTION.json)

The run started at 16:12:37 UTC and finished research after 7,627.89 awake seconds. Proposal, ranking and search children used 9,168.36 CPU seconds. The final preflight children used 486.41 CPU seconds, and the earlier toy adapter used 178.73 before its cap. Peak child memory was 3.77 GiB. All measured children were reaped. The practice packets, shuffles, proposals and witnesses remain in 274.5 MiB of ignored storage for replay. [Resources](../results/hiddenengine43_1699_20261123/RESOURCES.json) · [Retention](../results/hiddenengine43_1699_20261123/RETENTION.json)

NEXT: Admit the eight planted moves still excluded on English 76681 and test whether the same 960-letter search budget gives a replay.
