# Site-anchored deck moves · Step 1800

Six fixed deck moves cleared the natural-statistics screen. None passed the bilingual return-profile pilot, so the Eye comparison and recovery protocol were skipped. No readable Eye text appeared.

## Move menu and checks

Each message starts from the same deck. Emit at reader (r), advance every card one site backward, then apply a shape to the advanced deck. The emitted card is now at (x=r-1). We dropped cut-to-emitted-card because the advance cancels and leaves the exact rotate-to-reader update already tested as (m=1). That historical test used a fixed rank book. Plain move-to-front omits the advance and has a different return path. [Frozen shapes](../results/siteanchor_1800_20261126/MENU.json) · [Earlier cut test](MODULAR_SHUFFLE_EDGES.md)

All 12 known-key round trips and 240 independent 20-card state updates passed. The six shapes gave distinct short-return patterns in a two-reader enumeration. An independent opportunity count from the published opening tree and a reaggregation of saved gap counts reproduced **678 returns in 57,686 opportunities**. [Stage 0](../results/siteanchor_1800_20261126/STAGE0.json)

## Natural statistics

Each zero-double count is out of 20 practice decks per language, shown English/Finnish. Flatness and depth-18 empty-domain ranges pool all 80 draws for the row. The Eye values are **0/1,018 doubles**, **0.998154 flatness**, and **9 empties**.

| Shape after advance | Zero doubles, random | Zero doubles, non-adjacent | Flatness | Empties |
| --- | ---: | ---: | ---: | ---: |
| Swap (x,x+2) | 2/2 | 20/20 | .997937–.999041 | 4–14 |
| Insert at (x+2) | 2/2 | 20/20 | .997889–.999022 | 4–16 |
| Reverse five sites | 2/2 | 20/20 | .997630–.998985 | 5–14 |
| Insert at (x-3) | 1/2 | 1/4 | .998062–.999043 | 3–15 |
| Move to absolute front | 14/13 | 16/18 | .993997–.998999 | 6–17 |
| Reflect about (r) | 2/2 | 20/20 | .997908–.999049 | 6–14 |

The frozen screen used flatness from all draws. The backward insertion covered Eye flatness only in unrestricted English draws. Its eight zero-double decks all had higher flatness than the Eyes. Advance-then-front covered all three published values in the zero-double ranges of both languages. The four B4 control cells reproduced all **800** archived profiles, with 200 zero-double decks from **213–218** key draws per cell. Their pooled flatness was **.997851–.999198**, with **2–15** empties. B4's L1249 and W4 controls both include a cyclic advance and sparse per-letter moves. [Stage 1](../results/siteanchor_1800_20261126/STAGE1.json)

Prose came from four public books screened against 6,225 tracked provenance and source files at the starting revision. Each stage used a disjoint third of each book in the inherited opening-tree and copy-window recipe. [Source audit](../results/siteanchor_1800_20261126/SOURCES.json) · [The Gay Adventure](https://www.gutenberg.org/ebooks/33823) · [A Vanished Hand](https://www.gutenberg.org/ebooks/28237) · [Ikuinen arvoitus](https://www.gutenberg.org/ebooks/71288) · [Velan kahleissa](https://www.gutenberg.org/ebooks/64784)

## Fresh power pilot

The score combined the step 1799 Pearson dispersion across 83 return residues with a short-return projection at residues 2–12 learned on the Stage 1 zero-double decks. The pilot used non-adjacent layouts and natural zero-double draws. Shuffles preserved each message's glyph counts, opening tree and zero doubles. At the 5% two-sided level a member needed at least 8/10 rejections against both B4 groups and at most 1/10 shuffle rejections against either group, in each language. [Frozen score](../results/siteanchor_1800_20261126/STATISTIC.json)

| Shape | Practice hits EN/FI | Shuffle alarms EN/FI |
| --- | ---: | ---: |
| Swap (x,x+2) | 6/10, 10/10 | 0/10, 0/10 |
| Insert at (x+2) | 2/10, 8/10 | 0/10, 0/10 |
| Reverse five sites | 3/10, 8/10 | 2/10, 0/10 |
| Insert at (x-3) | 1/10, 0/10 | 1/10, 0/10 |
| Move to absolute front | 9/10, 7/10 | 0/10, 0/10 |
| Reflect about (r) | 0/10, 0/10 | 0/10, 0/10 |

The closest member missed by one Finnish hit. Eye tails are unavailable under the frozen gate. The run started at **00:54:39 UTC** and logged both gated skips by **742 measured awake seconds**. The four pinned public texts, generator and frozen statistic support replay. [Pilot](../results/siteanchor_1800_20261126/STAGE2.json) · [Eye gate](../results/siteanchor_1800_20261126/STAGE3.json) · [Protocol gate](../results/siteanchor_1800_20261126/STAGE4.json) · [Verification](../results/siteanchor_1800_20261126/VERIFY.json)
