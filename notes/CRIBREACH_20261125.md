# CRIBREACH1768 · How far a crib reaches

**Openings alone take 792 guessed letters to fix 840 Eye positions with whole messages and one extra prefix. A 40-letter passage after the opening fixes only 40 positions on proved ties, or 162 if either S3 copy premise holds.** Nine-per-end trimming passed the practice precision rule, but every practice deck missed the 720 and 840 targets with the shorter, copy-dependent cribs. No readable Eye text appeared.

## Exact reach on the Eye positions

The rebuild found 918 classes for P0 (shared openings under the common reset), 651 for P1 (one selected S3 repair, including 17 additional background ties), and 724 for P2 (equalities shared by all 940 minimum S3 repairs). The two S3 tiers are conditional. [Class replay](../results/cribreach_1768_20261125/STAGE0.json)

Each entry is guessed → fixed. Whole messages and the optional prefix are charged by length. An explicitly guessed shared opening is charged once for each letter still unset by proved opening ties.

| Premise | 720, whole only | 840, whole only | 960, whole only | 720, plus prefix | 840, plus prefix | 960, plus prefix |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P0 openings | 670 → 723 | 797 → 841 | 1,027 → 1,027 | 652 → 720 | 792 → 840 | 960 → 960 |
| P1 selected S3 | 435 → 756 | 571 → 855 | 791 → 970 | 383 → 720 | 512 → 840 | 740 → 960 |
| P2 S3 intersection | 467 → 720 | 596 → 852 | 827 → 972 | 439 → 720 | 584 → 840 | 798 → 960 |

Guessing the shared 2/5/9/20/24-letter openings alone reaches 18/36/52/85/84 positions. Guessing all five takes 42 distinct opening letters and reaches 151. Adding any or all of them leaves the table minima unchanged. If a guessed letter shared by proved openings is charged once across entire messages too, the P0 minima with one prefix are 611/731/851 distinct guesses. [All winners and costs](../results/cribreach_1768_20261125/STAGE1.json)

Best reach by number of whole messages follows. Each cell is fixed positions / classes left free. The receipt names the winning subsets and includes all 511 subsets in each tier.

| Messages | P0 | P1 | P2 |
| ---: | ---: | ---: | ---: |
| 1 | 184 / 799 | 327 / 532 | 274 / 632 |
| 2 | 343 / 684 | 583 / 442 | 504 / 515 |
| 3 | 470 / 557 | 701 / 324 | 638 / 389 |
| 4 | 588 / 439 | 803 / 224 | 756 / 271 |
| 5 | 686 / 341 | 899 / 128 | 852 / 175 |
| 6 | 782 / 245 | 948 / 79 | 921 / 106 |
| 7 | 875 / 152 | 980 / 47 | 972 / 55 |
| 8 | 953 / 74 | 1,004 / 23 | 1,004 / 23 |
| 9 | 1,027 / 0 | 1,027 / 0 | 1,027 / 0 |

Across every 40-letter start, P0 peaks at 105 from the E4 prefix and both copy tiers peak at 169 from W1[16:56). After the shared opening, E2[31:71) reaches 162 under both copy tiers, spread across E1/W1/E2 as 42/55/65. Coordinates are zero based after the marker. [Subsets](../results/cribreach_1768_20261125/WHOLE_SUBSETS.csv) · [Passage scan](../results/cribreach_1768_20261125/PASSAGES.csv)

## Practice precision and reach

The first ten English and ten Finnish step 1766 holdouts per law gave 80 known-key round trips. True copied spans produced no wrong letters. Across the six best whole-message-plus-prefix shapes in the L1249 control, 6.72% English and 7.73% Finnish newly inferred positions were wrong without trimming. With 9/9 trimming the rates were 0% and 0.11%, with at most two wrong positions and two distinct true letters per case. The ≤1% rule passed jointly on 10/10 English and 9/10 Finnish decks. W4 and W8 each had 9/10 in both languages, and free moves had 10/10 in both. [Practice plan and results](../results/cribreach_1768_20261125/STAGE2.json)

| Copy-dependent shape | L1249 positions fixed after trimming | With all true copy spans |
| --- | ---: | ---: |
| P1 at 720 / 840 | 548–604 / 668–724 | 707 / 827 |
| P2 at 720 / 840 | 591–657 / 734–785 | 751 / 871 |

The practice comparison used the proved opening geometry and each deck’s own windows. Its full true-span control excludes the Eye-specific background ties. The 840-letter recovery benchmark still applies to its nine-prefix shape. For a single post-opening passage to be useful, validate practice recovery near 40 supplied positions with that shape. The conditional 162-position reach stays concentrated in three messages. Use detector ties as retractable hints in practice. [Benchmark](SEALED83_840_20261124.md) · [Per-plant counts](../results/cribreach_1768_20261125/PRACTICE_L1249.csv)

An initial counting preflight stopped when deeper opening groups at the same depth were pooled. The rerun identifies each shared string by its exact fork depth. Only a local ignore marker was kept as scratch. The sealed step 1766 archive remained in place for replay.
