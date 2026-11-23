# Five-card move recovery with the full practice text · November 22, 2026 UTC

Step 1641 tested whether supplying all 1,027 letters would let the existing solver recover a legal key for practice packets that reached their 960-letter search limits in step 1635. The model uses 29 cards, 27 fixed floor readers and nine independently reset bodies. The deck emits at the reader, advances by one slot and applies the letter’s move. A row can move up to five sites. The worker received all nine bodies with every source letter specified, while the reset glyph names and all move rows stayed hidden.

The search used the pinned step 1635 width-five prefix worker with seed 1409 and no key hint. Each plant and shuffle received one inclusive 900-second measured-awake budget covering startup and formula construction. The controller used one worker at a time. It checked free disk before launch and reaped each child. Only the lane 1 practice files pinned by the prior input and retention receipts were opened. The controller extracted the full source from the evaluator file and passed the worker a separate packet with the source and ciphertext. The worker allowlist excluded the evaluator files and saved certificates. [Freeze](../results/fullwidthfive_1641_20261122/FREEZE.json) [Prior report](WIDTHFIVE960_20261122.md)

## Verification and pilot

The small full-crop checks matched physical enumeration on all four cases and 10,920 candidate keys. The five-cycle and the three-cycle plus swap each gave one legal planted key, and the two tiny shuffles gave none. The separate matrix check evaluated all 720 six-card rows for each of three letters. It rejected all 795 letter-row combinations that moved six sites. The saved Finnish prefix key independently decrypted and re-encrypted all nine 960-letter crops and never entered a full-crop worker. [Small checks](../results/fullwidthfive_1641_20261122/TINY.json) [Saved replay](../results/fullwidthfive_1641_20261122/FI0_INPUTS.json)

The unhinted Finnish pilot recovered a width-five key in 135.743 seconds. The independent physical replay decrypted all 1,027 supplied letters and re-encrypted every body exactly. The matched Finnish shuffle, paired with the same full source, was rejected in 46.276 seconds. This passed the pilot and opened the three practice pairs that had reached their 960-letter limits. A completed rejection establishes incompatibility of that specified source with that shuffled ciphertext under the model. [Plant worker](../results/fullwidthfive_1641_20261122/FI0_RUN.json) [Independent replay](../results/fullwidthfive_1641_20261122/FI0_REPLAY.json) [Shuffle worker](../results/fullwidthfive_1641_20261122/FI0-shuffle_RUN.json)

## Full-text panel

| Practice packet | Plant outcome and awake seconds | Matched shuffle outcome and awake seconds | Exact full-body replays | Changed suffix glyphs |
| --- | --- | --- | ---: | ---: |
| FI0 | Key recovered · 135.743 | Rejected · 46.276 | 9/9 | 59 |
| EN0 | Time cap · 900.260 | Rejected · 46.373 | 0/9 | 53 |
| EN1 | Time cap · 900.217 | Rejected · 45.917 | 0/9 | 57 |
| FI1 | Time cap · 900.239 | Rejected · 45.772 | 0/9 | 61 |

All four shuffles preserved the exact original 960-letter crop and the suffix glyph multiset of each of the nine bodies. Every shuffled suffix changed. The observed times above 900 seconds include process teardown and reaping after the search deadline. [Panel outcome](../results/fullwidthfive_1641_20261122/RESULT.json) [Worker and input receipts](../results/fullwidthfive_1641_20261122/)

The known-letter row is **1,027 of 1,027 supplied, 1/4 plants recovered, and 4/4 matched controls rejected at 900 seconds per packet**. No shuffle was compatible or unresolved. All three plants that capped at 960 letters also capped with complete text. Key search at this budget remains the obstacle for those cases. The recovered key reproduced readable Finnish practice text with all 1,027 letters correct, including the previously withheld 67-letter portion of FI0. Every one of those letters was supplied during search, and FI0 had already qualified in the earlier 960-letter study. The bilingual condition for an intermediate cut was unmet. This opened panel earned zero owner-gate credit.

## Timing and retained files

The run started at 23:12:01 UTC on November 22 with 127.03 GiB free. The panel finished at 3,165.637 measured awake seconds. Replay and cleanup finished at 3,171.621 seconds on November 23. The eight reaped workers used 3,020.797 awake seconds and 2,995.362 CPU seconds, with a peak resident size of 3.93 GiB. The 1609 and both gp1581 packets stayed sealed, and the Eye input and independent width-four search stayed outside this run. [Start](../results/fullwidthfive_1641_20261122/START.json) [Closeout](../results/fullwidthfive_1641_20261122/CLOSEOUT.json)

Removed 23 owned files totaling 151,693 bytes. The solver kept its formula in memory and generated no scratch near 1 GiB. The retained 43,249 bytes comprise `generated/fullwidthfive1641/inputs/FI0.json`, `generated/fullwidthfive1641/outputs/FI0.json` and the local ignore marker. These files support exact replay of the recovered key. The other derived packets can be rebuilt from the step 1635 pins. [Retention](../results/fullwidthfive_1641_20261122/RETENTION.json) [Reproduction](../results/fullwidthfive_1641_20261122/REPRODUCE.md)

NEXT: Add exact same-card return constraints across four to twelve moves and test both capped full-text English packets against the frozen width-five baseline.
