# Step 2004 · Tier 1 handoff

The 24-cell reader recovered all four practice texts after one evaluator renaming when given the exact space support. The language score had no way to rank the 400 tested near or distant wrong support guesses because none admitted even a crib-only key, so the withheld-support and fresh searches stayed gated.

| Idea | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2004 completion oracle | 1 | A guessed space support can be completed against a crib and graded across every body. | Replay one archived su1981-v1 witness, enumerate 24 toy support guesses and verify two full-size support-supplied reads. | **PASS.** 14 full-body and 27 crib-only key classes matched. Archived read 0.047642 CPU s and new oracle reads 0.073203 and 0.061181 CPU s. [Oracle](../../results/lmsupport_2004_20261128/STAGE0.json) |
| 2004 support language score | 1 | Whole-body letter scores improve as a guessed support moves toward the planted support. | Score 720 K24 calls at overlaps 0, 4, 8, 12, 14 and 16 across two English and two Finnish plants plus matched W4 and shuffle controls. | **NOTHING.** 0/4 gradients. All 400 wrong plant guesses and all 120 W4 calls exhausted crib-keyless. Shuffle scored 3/20 at 14 and 20/20 at 16, with zero full keys. All 80 true-support calls replayed. Median 0.005316 CPU s. Guided and fresh stages gated. [Report](../LMSUPPORT_20261128.md) |

| Date | Step | Solver and family version | Pattern cells per message | Development and fresh result | Budget |
| --- | --- | --- | ---: | --- | --- |
| 2026-11-28 | 2004 | ls2004-v1, Separator16 m=16 | 24 | 0/4 plant score gradients, 4/4 supplied-support replays, withheld-support development and fresh gated | 720 calls, 10.23248 CPU s, two workers. Guided allocation 1,800 CPU s per case. |

[Tracked row](../../results/lmsupport_2004_20261128/TRACKED_ROW.json)
