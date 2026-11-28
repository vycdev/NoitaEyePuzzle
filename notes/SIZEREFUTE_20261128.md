# Quick refutations do not make Separator size-blind at 36 cells

The 20 CPU-second sweep proved **67 of 165 wrong sizes keyless**. The other **98** reached the limit. Even the best deck ruled out only 20 of 33 wrong sizes, below the required 28 on four of five decks. The full sweep cost 430–586 CPU seconds per deck and left 13–24 wrong sizes unresolved on each. This reader would need a tighter bound on the move size to approach the cost of one known size. [Full profile](../results/sizerefute_2010_20261128/STAGE1.json)

## Five-deck profile

Each reader saw 36 opening pattern cells per message, including spaces, with zero named letters and zero supplied key components. Each of the 170 trials imposed one exact size from 2 through 35. The fifth deck was the first archived English size-16 sheet from step 1999. [Inputs and limits](../results/sizerefute_2010_20261128/PROFILE_PLAN.json)

| Practice deck | Wrong sizes proved keyless | Proof median / max, CPU s | Wrong sizes capped | True size | Sweep CPU s |
| --- | ---: | ---: | --- | --- | ---: |
| English, 11 | 9/33 | 9.29 / 11.74 | 12–35 | Capped | 586.12 |
| English, 21 | 13/33 | 8.25 / 13.54 | 15–20, 22–35 | Capped | 519.18 |
| Finnish, 21 | 20/33 | 6.86 / 18.01 | 23–35 | Capped | 430.48 |
| Finnish, 11 | 11/33 | 2.23 / 7.22 | 14–35 | Read in 15.82 CPU s | 493.95 |
| English, 16 | 14/33 | 10.55 / 15.89 | 17–35 | Capped | 554.71 |

The sweep ruled out 64 of 70 wrong sizes below the true size, compared with 3 of 95 above it. All five true sizes survived. The Finnish size-11 key was identical to the archived key and re-encrypted all nine messages exactly. It reproduced the known practice text and was the only readable result. Zero wrong sizes yielded keys. A capped trial leaves the existence of a legal key unresolved. [Per-size verdicts and CPU times](../results/sizerefute_2010_20261128/STAGE1.json)

## Run record

The run started at 11:50:55 UTC on November 28. The rebuilt `ws1993-v1` launcher and guard matched their frozen hashes, the `mr1995-v1` Python sources matched their pins, and the archived Finnish replay reproduced its key in 8.71 CPU seconds. The pilot used 2,584.43 accounted worker CPU seconds and reached its checkpoint at 1,601.68 measured awake seconds. The cutoff uses CPU time when a decision is made. Reap totals include limit delivery and cleanup. Two single-threaded workers ran at most. [Intake](../results/sizerefute_2010_20261128/STAGE0.json) · [Start](../results/sizerefute_2010_20261128/START.json)

The pilot gate closed the `sr2010-v1` reader build, the toy oracle and the fresh panel. There were zero fresh plants and zero W4 or glyph-shuffle control attempts. The pinned builds, 170 pilot packets and logs, per-size profile and replayed witnesses are retained. Generated files used about 4.5 MiB on disk. All inputs were synthetic. [Tracked numbers](../results/sizerefute_2010_20261128/TRACKED_ROW.json) · [Retained files](../results/sizerefute_2010_20261128/LOCAL_MANIFEST.json) · [Reproduction](../results/sizerefute_2010_20261128/REPRODUCE.md)

NEXT: Test whether joint constraints across known space transitions give a tighter upper bound on move size on the five synthetic pilot decks.
