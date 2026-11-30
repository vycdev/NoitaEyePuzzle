# Harvested opening bank · Step 2129

**None of the 3,000,000 harvested patterns survived, and no readable Eye text appeared.** The range checker used the published body order, stripped the first glyph, and tested one space reshuffle at sizes 4–24. [Fact 190](../results/corpustree_2129_20261130/FACT190.json) · [Survivors](../results/corpustree_2129_20261130/SURVIVORS.json)

## Harvest

The first 22 books yielded zero sets. The expanded census covered 462,336 starts in 460 Gutenberg or canonical book scopes. Each book had zero exact-tree sets. Cross-book pools supplied the matches below. Each nine-unit set permits 72 labelled sibling assignments. [Source manifest](../results/corpustree_2129_20261130/SOURCES.json) · [Leaf-labelled tree](../results/corpustree_2129_20261130/TREE.json)

| Language | Cross-book sets counted | Distinct patterns screened |
| --- | ---: | ---: |
| English | 59,960,319,899,300 | 600,000 |
| Finnish | 1,754,626 | 600,000 |
| German | 1,145,041,937,003 | 600,000 |
| French | 38,095,267 | 600,000 |
| Spanish | 1,016,047,431 | 600,000 |

The bank took 30 tokens from sentence, printed line and paragraph starts. Verse-per-line editions provided sentence and line starts. Normalization folds ä/å to a, ö to o, ü to u, é to e and ñ to n by removing diacritics. It expands ß, æ and œ to ss, ae and oe, collapses nonletters to spaces, and drops units with unmapped letters. The seeded sample had zero overlap with the 8,240 previously screened patterns. [Harvest](../results/corpustree_2129_20261130/HARVEST.json) · [Freeze](../results/corpustree_2129_20261130/FREEZE.json)

## Checks

Both archive freezes verified. The warm workers matched 64/64 verdicts and 40/40 practice relabellings. The trie matched brute force on four corpora with 72, 144, 0 and 72 assignments. The early rejection path matched the archival logic on 3,126 comparisons. [Precheck](../results/corpustree_2129_20261130/STAGE0.json) · [Bank audit](../results/corpustree_2129_20261130/BANK_AUDIT.json)

Four harvested sets supplied five independent practice sheets. One English set covered two sizes. All five round-tripped 1,027/1,027 with zero adjacent doubles. Every true crib survived at the cap, and each sheet refuted 400/400 wrong cribs. [Controls](../results/corpustree_2129_20261130/STAGE1.json)

## Eye screen

The first 2,000 had zero survivors. After 25,000 completed patterns, the continuation certified an existing contradiction early. Two readers with the same offset in one component always require the same site. The check matched 36 synthetic refutations and preserved all five true cribs. The frozen order, size ranges and caps carried through the switch. [Continuation freeze](../results/corpustree_2129_20261130/CONTINUATION_FREEZE.json)

| Sizes | Refuted | Consistent | Unresolved |
| --- | ---: | ---: | ---: |
| 8–16 | 3,000,000 | 0 | 0 |
| 4–7 | 3,000,000 | 0 | 0 |
| 17–24 | 3,000,000 | 0 | 0 |

The screen used 1,339.02 worker CPU seconds. The recount verified all six million variant verdicts. The cap left 494,795,193,897,768 literal assignments unvisited before deduplication. Individual checks at the measured continuation rate would cost roughly 3,858 worker CPU years. Other sources, unsampled patterns, alignments and puzzle rules remain possible. [Verdicts and reasons](../results/corpustree_2129_20261130/STAGE2.json) · [Recount](../results/corpustree_2129_20261130/AUDIT.json)

The run began at 09:30:33 UTC and closed after 67.0 awake minutes. Measured work used 2,091.07 worker and 2,024.16 controller CPU seconds. Kept the sources and compact receipts. Removed the 1.83 GiB temporary database after hashing it and its pattern order. [Closeout](../results/corpustree_2129_20261130/CLOSEOUT.json) · [Reproduction](../results/corpustree_2129_20261130/REPRODUCE.md)
