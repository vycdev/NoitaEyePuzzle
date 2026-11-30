# Shared decks after the opening forks · Step 2119

**The pilot lacked power to decide whether the Eye bodies share a deck after their forks.** No tested size or window met both the separation and false-alarm requirements. The pilot closes queue item 1a(iii) as unpowered for this test. The shared-deck premise for P37 remains unresolved. The Eyes stayed unopened and no readable text appeared. [Pilot](../results/sharedpost_2119_20261130/STAGE1.json) · [Eye disposition](../results/sharedpost_2119_20261130/STAGE2.json)

## Pilot results

Each cell used 20 matched shared and branch-local sheets, half English and half Finnish. AUC is the probability that a shared-deck sheet scores higher than a branch-local sheet, counting ties as half. The primary gate required AUC ≥.90 for independent prose and ≥.80 for shifted templates in at least two of the same three Separator sizes, with at most 2/20 null flags per Separator cell. [Frozen protocol](../results/sharedpost_2119_20261130/FREEZE.json)

| Space move | Masked K16 AUC, prose / template | Primary masked K32 AUC, prose / template | K32 null flags, prose / template |
| --- | ---: | ---: | ---: |
| 8 | .838 / .808 | .923 / .938 | 8 / 11 |
| 12 | .785 / .808 | .863 / .915 | 12 / 7 |
| 16 | .810 / .823 | .883 / .930 | 8 / 8 |
| Two movers | .793 / .820 | .853 / .845 | 11 / 8 |

Only size 8 reached both AUC targets on the primary score. Without the copy mask, size 16 also reached them at K32 (.903/.935) and flagged 8/20 nulls for each source kind. At K32 with the mask, early-fork AUCs across Separator sizes were .833–.903 for prose and .895–.925 for templates. Late-fork AUCs were .773–.960 and .910–.974, respectively. Size 12 passed both late-fork AUC targets and flagged 5/20 nulls in each kind. All 20 tree-preserving suffix shuffles of the preselected plant stayed below the cutoff. [Early, late, masked and unmasked scores](../results/sharedpost_2119_20261130/PILOT_SCORES.json)

## Controls and scope

The statistic compared each of the 36 leaf pairs across its fork. Over the first 16 or 32 clocks after the first mismatch, it subtracted the mean agreement rate at offsets ±1 and ±2 from the equal-clock rate. It excluded labels seen in the pair's common prefix and masked either endpoint in the 18 repaired copy windows for the primary test. The cutoff was +10 excess agreements per 1,000 eligible comparisons. At each fork, the null independently reassigned free card labels for each outgoing branch, preserved the literal shared runs and rejected fork-clock collisions. The keys shared the reader bank, unit advance and moves. The template source enforced the 246 shifted copy ties, and the prose source redrew continuations at forks. [Protocol and sources](../results/sharedpost_2119_20261130/FREEZE.json)

The published geometry receipts reconstructed nine body lengths totaling 1,027, five fork clocks and 246 unique alignments. Step 1272's old mismatch-inclusive counts replayed as 12/480 early and 17/96 late. The hand toy matched exactly and showed how a held prefix label can add a null agreement. Eight synthetic pairs replayed 1,027/1,027 glyphs in each arm with zero doubles. A prefix-validator input shape was corrected before the pilot, with the initial freeze retained. An independent count replay agreed on all 4,080 scores from 320 keyed sheets and 20 shuffles. The run started at 06:01:07 UTC and used 21.95 measured CPU seconds for the completed stages and replay on one worker. The frozen code, scores and approximately 4 MiB of synthetic sheets remain. [Correctness](../results/sharedpost_2119_20261130/STAGE0.json) · [Replay](../results/sharedpost_2119_20261130/REPLAY.json) · [Reproduction](../results/sharedpost_2119_20261130/REPRODUCE.md)

NEXT: Pilot an unequal-clock glyph-return statistic on fresh paired decks, conditioning the null on the exact shared prefixes.
