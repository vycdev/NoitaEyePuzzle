# Eye reading order · Step 2114

**The published order remains unverified.** The copy-window score ranked every true traversal first on all 50 synthetic sheets. The frozen shuffle gate failed because it awarded 49 all-zero ties to the published order. The Eye comparison stayed closed, so there is no Eye margin or fact 187. No readable Eye text appeared. [Pilot](../results/readorder_2114_20261130/STAGE1.json) · [Stage 2 decision](../results/readorder_2114_20261130/STAGE2.json)

## Reader and frozen comparison

The reader reproduced all **1,027** body glyphs from **3,108** individual eyes, agreeing with the published CSV and JSON. The unchanged detector returned exactly the **18** archived windows, with no extra or missing coordinates. The repaired panel replay contained **246** distinct aligned pairs. Every traversal covered every body glyph exactly once and held out the same nine framing triangles. Since every triangle spans two rows, the orientation-first order groups intact triangles by which row contains two of their eyes. [Reader checks](../results/readorder_2114_20261130/STAGE0.json) · [Frozen coordinates, inputs and bars](../results/readorder_2114_20261130/FREEZE.json)

The menu omitted permutations of whole messages with their identities retained, which leave the detector input unchanged. Reversing all bodies preserves the bijections, widths and repeat counts when the opening masks are reflected too. The detector recomputes its prefix masks, so any apparent difference can depend on which end is masked. Permuting whole row pairs preserves windows internal to those pairs when their immediate flanks and masks remain intact. Cross-seam windows can change under that permutation, which was left outside the menu. [Frozen exclusions](../results/readorder_2114_20261130/FREEZE.json)

## Synthetic pilot

Ten fresh Separator16 plants per true clock used the original 18 full-width copy locations, including the repaired pairs, so the copies could reach the detector's 24-glyph minimum. Each cohort used five English and five Finnish source draws. Each matched shuffle kept its parent's lengths, per-body glyph counts, opening tree and zero adjacent doubles in the true clock. The score counted distinct aligned pairs in detector windows. All five orders scored every physical sheet and its shuffle, for 500 scores. The reversed-pair round trip recovered **1,027/1,027** synthetic characters and re-encrypted exactly. An independent detector agreed on that plant and its shuffle. [Freeze](../results/readorder_2114_20261130/FREEZE.json) · [Replay and controls](../results/readorder_2114_20261130/VERIFY.json)

| True order | Plant wins | Lead over second place, aligned pairs | Canonical shuffle wins | Column-first shuffle wins |
| --- | ---: | ---: | ---: | ---: |
| Published, left to right within each pair | 10/10 | 256–431 | 10/10 | 0/10 |
| Right to left within every pair | 10/10 | 186–415 | 9/10 | 1/10 |
| Alternating pair direction | 10/10 | 298–451 | 10/10 | 0/10 |
| Top-heavy triangles first within each pair | 10/10 | 127–411 | 10/10 | 0/10 |
| Left-to-right columns across pairs | 10/10 | 254–448 | 10/10 | 0/10 |

All plant wins were outright and exceeded the 9/10 bar. The five-order shuffle allowance was at most **4/10** wins for any order within a cohort. The other three orders won zero shuffles. Every canonical shuffle win came from a five-way tie at zero. The one nonzero shuffle scored **27** pairs under column-first and zero elsewhere. The gate stopped as written, without changing the tie rule after the draw. The synthetic separation applies to the planted copy law and menu. [Scores](../results/readorder_2114_20261130/STAGE1.json) · [Independent tally](../results/readorder_2114_20261130/VERIFY.json)

## Retained work

Started at **04:25:33 UTC**. The detector build and run used **21.20 CPU seconds** on one worker. The frozen menu, detector build and all 50 synthetic sheets with their matched shuffles were retained. The ignored files occupy about **2.2 MiB** and have a hash and size manifest. To replay in a clean checkout, restore the two pinned public book files, recreate this result directory with its `START.json` updated for the new run, compile `scripts/m61_core751.cpp` to `generated/ro2114_detector.dylib` inside that directory using the frozen flags, and run `python -B scripts/ro2114_run.py`. [Retained files](../results/readorder_2114_20261130/RETAINED.json) · [Clock checks](../results/readorder_2114_20261130/CLOCK.jsonl)

The separate keydeckjob_2091 finished within its cap. In the Finnish size-8 cell, **2/10** random resets exceeded the threshold against an allowance of **1/10**. That power failure kept its Eye input unopened. [Fact 185](EYE_FACTS.md) · [Collected result](../results/keydeckjob_2091_collect/RESULT.json)
