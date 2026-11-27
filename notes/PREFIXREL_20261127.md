# Prefix release at 480 · Step 1936

**The prefix-release question remains open.** The frozen reader reproduced the readable FA-480 control and the S3 prefix refutation. The four planted states needed for the oracle split were inaccessible, so the split and the gated reader build and panel did not run.

## Frozen intake

Intake started at 15:19:00 UTC with 112 GiB free. All 13 source digests and both binary digests matched the step 1930 freeze at `7bd0ba818`. The independently supplied FA key round-tripped all nine messages and all 1,027 letters.

| Case | Result | Prefix menu CPU s | Backbone CPU s | Frontier CPU s | Finish CPU s |
| --- | --- | ---: | ---: | ---: | ---: |
| FA-480 | Same recovered key, 1,026/1,027 letters, nine exact re-encryptions | 18.323 | 32.790 | 4.399 | 0.010 |
| S3 | Keyless in all three restricted prefix menus | 1.929 | 0 | 0 | 0 |

The prefix inputs and menus matched byte for byte. FA's one differing letter was certified by exact replay under the recovered legal key. [Intake receipt](../results/prefixrel_1936_20261127/STAGE0.json)

## Oracle input and prefix audit

The step 1902 lift receipt records that the Finnish evaluator was opened and then relocked. A read-only open of the only located copy in lane 2 returned `EACCES` with mode `000`. The four exact reset decks and move rows are in that file along with the independent 160-bit draw seeds required for regeneration. The public source recipe bounds the withheld letters and supplies no planted deck states. [Lift receipt](../results/sealjm_1902_20261127/LIFT_FINNISH.json) · [Oracle checkpoint](../results/prefixrel_1936_20261127/STAGE1.json)

All three historical cutoffs span all 1,027 positions on each deck. The audit checked the archived Arm A menu digest for each deck, located every withheld cell and reproduced the forced dropped-row positions. Coordinates and row indices are zero-based.

| Deck | Effective letters with copy ties | Withheld cells | Forced dropped cells at each cutoff | First Arm A blocker / replay-critical miss in 1902 union |
| --- | ---: | ---: | --- | --- |
| S1 | 587 | 440 | None forced | Row 3 / row 3 |
| S2 | 601 | 426 | Message 4, positions 98 and 102, both row 2 | Row 2 / row 2 |
| S3 | 577 | 450 | Message 0, position 83, row 1 | Row 15 / none |
| S4 | 603 | 424 | None forced | Row 2 / row 6 |

The menu blockers are from the opened step 1902 diagnostics. The split used 0 frontier and 0 finish CPU seconds. Its two-read prerequisite is unmeasured. No `pr1936-v1` build, toy suite, fresh draw, matched-shuffle solve or sealed protocol followed, and the 480 tracked result stays at step 1930's 0/4 opened Finnish reads with 4/4 shuffles keyless. All work used synthetic inputs. [Prefix receipts](../results/prefixrel_1936_20261127/) · [Prior result](FRONTIERS_20261127.md)

The ignored work directory retains the pinned reader binaries, intake inputs and replay logs, and withheld-position audits for resuming the split. [Retention manifest](../results/prefixrel_1936_20261127/RETENTION.json)
