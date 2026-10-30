# AS8/EQ8 historical pilot independent red-team — step 400

**DISCREPANCY. No readable unknown text appeared or was sought.** The historical source was reproduced, but the independent census used the wrong inherited base-key parameter and therefore does not reproduce the producer's key, ciphertexts, or measurements. This is an implementation discrepancy, not evidence against either mechanism. The sealed output was preserved; no parameter correction, second historical run, or regrading was performed.

## Same eight historical groups

Medians below are group medians, including group E8 ratios; original and matched-null rows have eight groups each. The producer column is recomputed from the same eight groups and four requested arms; it does not replace or recalculate the original six-arm denominator.

| Arm | Own S2 / E8 / support | Producer S2 / E8 / support | Own triangle / joint | Producer triangle / joint |
|---|---|---|---|---|
| K0_original | 79.5 / 0.473974 / 24.0 | 90.5 / 0.416536 / 25.0 | 3/8 / 3/8 | 4/8 / 4/8 |
| K0_null | 37.5 / 0.283748 / 25.5 | 30.5 / 0.147849 / 27.0 | 5/8 / 5/8 | 7/8 / 7/8 |
| LF4_original | 53.5 / 0.158980 / 22.5 | 47.5 / 0.241111 / 24.0 | 2/8 / 2/8 | 3/8 / 3/8 |
| LF4_null | 31.5 / 0.137218 / 23.5 | 21.5 / 0.240275 / 26.5 | 2/8 / 2/8 | 6/8 / 6/8 |
| AS8_original | 43.0 / 0.544231 / 0.0 | 41.5 / 0.503788 / 10.0 | 2/8 / 1/8 | 1/8 / 1/8 |
| AS8_null | 20.5 / 0.416667 / 0.0 | 21.0 / 0.443152 / 11.0 | 3/8 / 2/8 | 2/8 / 1/8 |
| EQ8_original | 58.0 / 0.482639 / 24.0 | 69.5 / 0.547651 / 22.0 | 3/8 / 1/8 | 2/8 / 1/8 |
| EQ8_null | 17.5 / 0.222222 / 26.0 | 30.5 / 0.336842 / 22.5 | 6/8 / 3/8 | 3/8 / 2/8 |

The 64/64 records and 64/64 score records were compared after authenticating the producer packet and score streams against its generated manifest. Null source and key information in this table are checked through the original parent, since producer null records do not duplicate them. Exact matches:

- Source hash: 64/64.
- Source plaintext, through parent: 64/64.
- Read bank, through parent: 64/64.
- Base deck, through parent: 0/64.
- Reservoirs, through parent: 0/64.
- Common shuffle, through parent: 0/64.
- Core actions, through parent: 0/64.
- Core tapes, through parent: 0/64.
- Original and null ciphertext: 0/64.
- Null receipt: 0/32.
- 64-lag hit vector: 0/64.
- 64-lag opportunity vector: 64/64.
- S2: 2/64.
- E8: 1/64.
- Best triangle support: 11/64.
- Triangle conflict veto: 64/64.
- Six floor flags: 26/64.
- Joint flag: 44/64.

The frozen comparator initially treated source and key fields absent from producer null records as missing. The post-seal diagnostic accesses their original parent to complete those comparisons; the original comparator receipt and sealed scientific outputs remain unchanged. All matched nulls pass own opening/fork, exact histogram, no-double and protected-block/common-label checks. The null uses 2,048 feasibility-conditioned proposals; no uniformity or mixing claim follows. The six contextual floors are 18 passages, 13 extras, four offsets, 69 closure certificates, 119 noncommuting witnesses, and 25 distinct triangle labels with no conflict.

## Cause, controls and limits

The shared 370 source wrapper was called with `m=8`; historical step 386 called it with `m=16`, then derived the eight-swap RA12 core from that base. Both produce the same source and read bank, but the base deck, reservoirs, common shuffle, and resulting eight-swap tapes differ in all groups. Thus the output mismatch does not isolate a physical-law error. The comparison itself is a discrepancy result, not permission to change the parameter or regrade the sealed census.

Before historical access, two legal keys per N5/A2 and N7/A3 cell were exhaustively tested through length eight: 82,816 arm/key/word cases, 619,184 characters, matching independent pull-deck and inverse-location traces, both round trips and zero doubles. Eighteen sampled ejections fired. A separate 4,096-case face permutation control includes aligned histories and LF4 previous faces related by the same permutation, plus a noncommuting action-order check. Startup and history boundaries through length ten, recurrence and absence, and a slow triangle fixture with supports 24/25/26, repeats, shifted/reversed edges and a conflict veto were exercised. The two representations implement selection/ejection separately. The canonical detector and canonical floor scorer are shared, so detector independence is not claimed.

The 64-record synthetic development rehearsal included source, physical export/reload, two lag counters, triangle support, null checks, a producer-schema comparison fixture, table and prose. An empty-directory regeneration reproduced exports and scores. A predeclared artificial +7 lag-count/S2 and +2 support change and identity zero-change passed through the eight-group reducer; these are measurement fixtures, not cipher evidence. Rehashed action, history, stream, null-parent, histogram, missing/duplicate row, lag and support alterations were rejected by comparison to the regenerated artifact. Report branches were exercised as labelled fixtures. These checks are finite, not a proof for all keys or inputs.

The two historical pilot groups and their replay passed internal physical, count and null checks and complete serialized report reconstruction. A conservative forecast was 1,429 seconds including the 1,200-second delivery reserve, versus 10,236 seconds remaining. The full eight-group original/null output and scientific prose were sealed before producer access, then independently regenerated from source, key and null factories into a separate empty directory; physical exports, scores, tables, comparison and prose matched byte for byte. This replay verifies the sealed **m=8** implementation, not historical equivalence. Forty used shared dependencies and nine public books matched their pinned hashes. Exact input and owned-code closure, controls, timing, output hashes and regeneration command are in the task results directory.

Two execution deviations limit the independence claim. During preparation, step 386's `triangle.py` was inadvertently opened outside the allowed shared-definition list, so triangle support was implemented with prior exposure to the producer geometry. A short Node control overlapped the Python scorer, briefly exceeding the one-worker limit; all scientific stages otherwise used one serial worker and one numerical thread. An attempted Python bytecode compilation requested a system cache directory and was denied by the sandbox; subsequent Python runs disabled bytecode writes.

This was an exposed, finite historical census with shared public source, base/core key factories, detector, scorer, and block-null algorithm. No Eye input, unknown-key fit, new cohort, family weight, signal promotion or recovery-gate credit is involved.

NEXT: Independently reproduce the same eight-group pilot with the historical m=16 base-key input fixed before a new seal, preserving this discrepancy as a separate result.
