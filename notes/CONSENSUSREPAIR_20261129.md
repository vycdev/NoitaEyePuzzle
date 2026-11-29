# Consensus restarts for deck repair · Step 2074

**One Finnish practice sheet read exactly, and the agreement pilot stopped at 1 of 4 qualifying sheets.** All four short descents independently recovered the same Finnish deck from 48 scrambled cards, with 1,027 of 1,027 characters correct and exact re-encryption of all nine bodies. That recovery happened in the first round before any restart. The run provides no comparative result at 48 or 64 cards and leaves the withheld-site question open. All inputs were synthetic. [Pilot grade](../results/consensusrepair_2074_20261129/AGREEMENT.json)

| Date | Step | Solver and family version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2074 | cr2074-v1 on frozen br2061-v1 K, Separator16 | 0 | Stage 1a stopped at 1/4. One exact nine-body practice read. P18 closed. | Four 15 CPU s slices per sheet, two workers. 204.481 pilot CPU s. 12,600 measured awake s limit. |

## What the short runs agreed on

The pilot used the four sheets from step 2061's 24-scrambled development cohort, each with a new 48-card scramble. The move and site were supplied. Four independent kick descents started from each scramble. Agreement meant the three lowest-score decks assigned the same card to a position. The table grades the lowest-score finisher on both sets of positions. Every starting deck had 35 of 83 cards correct (42.2%). The rule required at least 85% accuracy and a gap of at least 15 percentage points on three sheets. The preregistered comparison required a nonempty disagreeing set. [Pilot plan](../results/consensusrepair_2074_20261129/PILOT_PLAN.json)

| Sheet | Correct among agreed | Correct among disagreeing | Starting accuracy on those sets | Wrong cards left | Qualifies |
| --- | ---: | ---: | --- | ---: | --- |
| English 1 | 24/28 (85.7%) | 28/55 (50.9%) | 20/28 and 15/55 | 31 | Yes |
| English 2 | 39/49 (79.6%) | 14/34 (41.2%) | 25/49 and 10/34 | 30 | No |
| Finnish 1 | 83/83 (100%) | Empty | 35/83 and empty | 0 | No gap measurable |
| Finnish 2 | 26/51 (51.0%) | 2/32 (6.3%) | 25/51 and 10/32 | 55 | No |

Agreement was more accurate on all three sheets with both sets present, yet just one cleared the accuracy requirement. The stop rule closed the 48/64-card baseline comparison and site screen, so no P18 site choice was made. P18 plants, W4, glyph shuffle, random-key and baseline controls were undrawn. The report-only 64-, 72-card and random-start trajectories also stayed closed under the explicit Stage 1a stop. [Seal](../results/consensusrepair_2074_20261129/AGREEMENT_SEAL.json) · [Closeout](../results/consensusrepair_2074_20261129/CLOSEOUT.json)

## Checks and retained files

The step 2046 scorer and the step 2061 reader matched their frozen hashes. Two known-key checks each read and re-encrypted all 1,027 glyphs and scored zero. With one run and no restarts, cr2074-v1 reproduced two archived K outputs after masking CPU fields. The build harness needed the original auxiliary scorer install name and the standard header at file scope. Both corrections preceded preregistration. Independent replay checked all 16 reported scores after the seal. [Stage 0](../results/consensusrepair_2074_20261129/STAGE0.json)

The run began at 07:25:30 UTC. The agreement grade finished at 533.873 measured awake seconds. The successful preflight used 22.880 CPU s. The local ignored directory keeps 911,136 bytes of builds, development sheets and starts, sealed outputs, final decks and the legal replay certificate. The settings, seeds and retention hashes are tracked. [Retention](../results/consensusrepair_2074_20261129/RETAINED.json)

NEXT: Test whether whole-message conflict votes identify wrong cards on fresh 48-card scrambles with the move and site supplied.
