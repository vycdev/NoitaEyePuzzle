# Language-scored deck basin · Step 2053

**The archived English practice sheet replayed all 1,027 readable characters. The new search covered 575 glyphs and recovered 15 correct characters from the true deck, so the required correctness gate stopped the basin test.** The radius at move sizes 4, 8 and 16 and the value of the Step 2049 start remain unmeasured. No new readable text appeared. [Stage 0](../results/deckbasin_2053_20261129/STAGE0.json)

| Correctness check | Result | CPU seconds |
| --- | --- | ---: |
| Rebuilt Step 2000 reader, using its archived winning key | Same 1,027 characters, all nine bodies re-encrypted exactly | Replay |
| Independent Step 2000 repeat, with the starting deck and advance supplied | 566 of 1,027 glyphs covered by the selected key, no full replay | 600.000 |
| Two known-key toys, move sizes 4 and 16 | 126 of 126 characters and exact replay on each | — |
| Short inner fit versus longer fit on 10 pairs at each distance | 10/10 rank agreements at one transposition, 9/10 at eight | — |
| New reader, true starting deck, move size 16 and zero known letters | 15/1,027 correct and 575/1,027 covered, no full replay. Selected deck kept 54/83 positions and 37/83 directed neighbours. | 300.000 |

The new reader tests every single swap around the current deck and samples longer moves. It scores the nine-body read with Step 2000's n-grams and a seven-bit penalty for each uncovered glyph. The best short proposals get a longer reader fit and the final candidate is checked with an independent physical replay. For the ranking check, both arms started with the previously recovered readers and move as a shared warm state. The 300-second true-deck search had only glyphs for inferring those components. It made 6,524,405 deck proposals over 1,915 sweeps. [Protocol](../results/deckbasin_2053_20261129/PROTOCOL.json)

The perturbed, learned and random starts and the W4 and glyph-shuffle controls stayed closed at Stage 0. The ledger check found supplied-deck language search, structural deck repair and structural order fitting as related tests. All input glyphs in this run came from synthetic practice. The UTC start was November 29 at 00:55:32. Stage 0 ended after 754.252 awake seconds. The three builds, synthetic packets and replay logs occupy 232,431 bytes of retained ignored storage. [Clock](../results/deckbasin_2053_20261129/CLOCK.jsonl) · [Retention](../results/deckbasin_2053_20261129/RETAINED.json) · [Reproduction](../results/deckbasin_2053_20261129/REPRODUCE.md)

NEXT: Test whether cycling through all feasible first-space sites in a supplied-deck language reader yields exact reads on fresh Separator4 and Separator8 practice sheets.
