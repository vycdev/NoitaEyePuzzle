# W4 supplied-glyph routes · step 1912

**No readable text appeared.** Supplied-and-copied replay recall rose from 13 to 16 of 27 rows on FA-360 and from 15 to 16 on FB-360. All 22 misses changed supplied reads when replaced by pure advance. FB missed the 24-row requirement and its domain product exceeded the frozen limit. The 480-letter route lists were generated and propagated, but the planted truth was still locked. [Per-row grades and gate](../results/routeprop_1912_20261127/rp1912_STAGE2.json)

| Deck | Historical full replay | Supplied replay, old → route | Route full replay | Misses (i) / (ii) | Domain product after 1896 |
| --- | ---: | ---: | ---: | ---: | ---: |
| FA-360 | 12/27 | 13 → 16/27 | 14/27 | 0 / 11 | 3.140 × 10⁶² |
| FB-360 | 14/27 | 15 → 16/27 | 15/27 | 0 / 11 | 3.296 × 10⁶¹ |
| S1-480 | 26/27 | Ungraded | Ungraded | — | 1.264 × 10⁶² |
| S2-480 | 26/27 | Ungraded | Ungraded | — | 1.519 × 10⁶² |
| S3-480 | 27/27 | Ungraded | Ungraded | — | 1.772 × 10⁶² |
| S4-480 | 26/27 | Ungraded | Ungraded | — | 5.395 × 10⁶⁰ |

The independent intake matched every 1909 full-replay rank and round-tripped a new known key over all nine lengths and 1,027 letters. Class (i) means that no supplied read crosses a changed edge of the true row. Every class (ii) miss had a crossing and lost one or more supplied reads under pure advance. The uncapped filter retains every compatible move, so the observed misses are failures of the ranking and cap. FA gained four previously missing rows and lost one. FB gained four and lost three. [Intake](../results/routeprop_1912_20261127/rp1912_STAGE0.json) · [Row grades](../results/routeprop_1912_20261127/rp1912_STAGE2.json)

The proposer follows glyph paths through contiguous supplied and copied blocks. It shares the reset across message starts, gives detached copied blocks a free starting state, and pools soft route evidence across uses of each letter. The soundness argument requires correct observations and read sites, a shared permutation reset and a fixed legal W4 move per row. Each physical solution gives a path for every hard constraint. Exhaustive tests on 14 decks of 6–12 cards checked 79,226 legal replacements and retained all 62 compatible replacements before truncation. No target deck was used for development. The freeze reached origin at `468f88520`. [Frozen design and tests](../results/routeprop_1912_20261127/rp1912_STAGE1.json)

All eight cases produced one fixed row and 256 options on each mutable row, totaling 6,657 per case. The FA-360 and S1 shuffles changed 469 and 311 glyphs respectively. Their lists and domain products matched their source decks because the shuffles preserved every observation used by the proposer. [List digests](../results/routeprop_1912_20261127/rp1912_STAGE2_LISTS.json)

FB exceeded the domain limit of 2.879 × 10²⁵. The three 1902 restorations remain unverified. The 1902 lift receipt verifies the historical digest, and the current vault still has mode 000. Its public corpora cannot reproduce the planted keys without the draw seeds stored in the vault. The source permissions were preserved. No joint solve or Eye input was used. The run started at 09:08:26 UTC, finished Stage 2 after 806.77 awake seconds, and used 241.10 measured CPU seconds through that checkpoint. The frozen source and compact receipts were kept for reproduction. Generated lists and other task scratch were deleted. [Closeout and regeneration](../results/routeprop_1912_20261127/rp1912_CLOSEOUT.json)
