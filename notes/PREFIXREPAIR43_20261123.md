# Supplied-prefix move repair on 43 cards

**No solver arm produced readable synthetic text.** Both finishers exhausted with zero prefix keys on all three opened plants, all three matched shuffles and the report-only random start. The repair lengthened the matching openings in every case. It cut total supplied matches from 848 to 265 in Finnish and from 764 to 353 in the new English case. The earlier unmodified Finnish proposal had supported a 1,026/1,027 reading. [Opened decisions and grades](../results/prefixrepair43_1695_20261123/STAGE2.json) · [Earlier Finnish result](SMOOTHSEED43_20261123.md)

| Opened input | Matching opening lengths | Total matches out of 960 | Plant eight pins / radius six | Shuffle eight pins / radius six |
| --- | ---: | ---: | ---: | ---: |
| Archived Finnish | 36 → 195 | 848 → 265 | 32.86 s / 42.82 s | 32.52 s / 42.60 s |
| English, Gutenberg 76681 | 36 → 164 | 153 → 260 | 33.83 s / 45.05 s | 34.24 s / 44.07 s |
| New English, Gutenberg 77309 | 73 → 238 | 764 → 353 | 41.51 s / 448.26 s | 39.02 s / 457.86 s |
| Original English, random start | 0 → 128 | 29 → 224 | 34.36 s / 42.44 s | |

Every arm had a 900-second ceiling. The paired runs shared one smoother and repair calculation because their supplied prefixes were identical. Each finisher separately received the full plant or shuffled puzzle. There was no first legal all-nine replay to grade. The opened gate finished at 0/3 accepted plants and 3/3 silent shuffles. [Frozen rules](../results/prefixrepair43_1695_20261123/FREEZE.json) · [Opened receipts](../results/prefixrepair43_1695_20261123/STAGE2.json)

| Plant | Wrong move rows before → after | Wrong pinned rows after repair, with planted smoother ranks |
| --- | ---: | --- |
| Finnish | 8 → 25 | 4, 8, 13, 14, 18, 19, 20 and 26, all rank 1 |
| English 76681 | 24 → 26 | 4 at 5, 7 at 2, 8 at 300, 11 at 184, 14 at 23,687, 18 at 1, 19 at 23,638 and 26 at 2 |
| English 77309 | 3 → 16 | 14 and 19, both rank 1 |

The planted keys also fell outside the radius-six restriction after repair. Of the wrong rows, 18 Finnish, 24 original English and 14 new English were exercised by supplied letters. [Complete remaining row ranks](../results/prefixrepair43_1695_20261123/STAGE2.json)

## Checks and opened diagnostics

The native code replayed the supplied prefixes, maximizing the sum of initial matching runs before using total matches as a tie-breaker. It evaluated the entire legal menu for each row update, tried reset-name transpositions and restarted from the smoother's top eight choices per row. All four pilot repairs reached 600 seconds. The native best-row choice agreed with independent brute force in 84 comparisons covering 4,116 legal candidates. All three planted keys scored 960/960, stayed fixed and passed nine-message forward and reverse replay. [Preflight](../results/prefixrepair43_1695_20261123/STAGE0.json) · [Finite checks](../results/prefixrepair43_1695_20261123/STAGE1_CHECKS.json)

With every other row planted, the correct move was uniquely score-best for 22 of the original English smoother's 24 missed rows. The two unexercised rows tied across their menus. The repair restored the planted key after one corrupted original English row in 17.89 seconds. The other five one- or two-row corruption tests reached the cap without restoring the corrupted rows. These opened comparisons ran after the repair freeze. [Corruption and row-oracle receipts](../results/prefixrepair43_1695_20261123/STAGE1.json)

## Sealed panel and closeout

The opened gate failed with 81.13 minutes left at Stage 3 entry. We generated two English and two Finnish plants and four matched shuffles, committed all eight input hashes and stopped before panel search. The books were Project Gutenberg 75257 and 75018, and the National Library editions of *Kohtalon käsi* and *Haapakallio*. The evaluator retained the four answers in ignored storage. [Source receipts](../results/prefixrepair43_1695_20261123/SEALED43_SOURCES.json) · [Input seal](../results/prefixrepair43_1695_20261123/SEALED43_INPUTS.json) · [Stage 3 decision](../results/prefixrepair43_1695_20261123/STAGE3.json)

The run began at 13:57:39 UTC on November 23 and reached closeout at 131.60 awake minutes. The 79 reaped children used 7,306.05 CPU seconds, peaked at 2.83 GiB and sampled one thread each. Ignored storage retained 257.74 MiB of pinned assets, repair inputs, proposals, opened decisions, source copies and sealed packets for replay. Scratch stayed below 1 GiB. [Resource receipt](../results/prefixrepair43_1695_20261123/CLOSEOUT.json) · [Retention manifest](../results/prefixrepair43_1695_20261123/REPLAY_MANIFEST.json)

NEXT: Retest the opened plants with total supplied matches as the primary repair score and summed opening lengths as the tie-breaker.
