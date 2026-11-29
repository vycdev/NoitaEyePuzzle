# Separator foundation audit · Step 2101

**Four exact entries re-derived, four agreed, zero disagreed and zero were left unreproduced.** The other six entries are three statistical comparisons and three assumptions. No readable text appeared.

The committed CSV and JSON agree cell for cell. In E1, W1, E2, W2, E3, W3, E4, W4, E5 order, the body lengths are **98, 102, 117, 101, 136, 123, 118, 119, 113**. There are **1,027** body glyphs, **83** distinct labels, and **0/1,018** within-body adjacent doubles. The canonical input is `data/derived/trigrams.csv`, SHA-256 `5b29cbef844adecf90b8c77ee9f9a47b125c26d78c91017bce0d432a6d38a466`. [Intake and companion hash](../results/foundation_2101_20261129/GLYPHS.json)

| Entry | Class | Result and scope |
| --- | --- | --- |
| Glyph inventory and doubles | EXACT | Facts 1/2/79/114, steps 1058/1071/1774/1856. The counts use orthodox trigrams and omit the first glyph of each body by convention. The observed labels require at least 83 cards in a one-label-per-card model. |
| Pure advance | EXACT | Facts 95/96, steps 1807/1810. The repeated glyph at E3 body positions 20/102 forces adjacent sites even with independent resets. E1 66 / W1 67 reproduces the shared-reset witness. For a common reset and a 27-site bank allowing adjacency, 35 observations of glyphs 64 and 13 require at least 28 sites over all 82 relative placements. This is a different certificate from step 1810’s 35-cell core. |
| Position-only maps | EXACT | Fact 45, step 1277. Shared stateless maps that guarantee zero doubles for every plaintext pair fail **59** glyph overlaps across **46** neighboring clock pairs. Omitting E1/W1 leaves **47** at **38**. The first-eight period-83 check also reproduced its three witnesses with separate body maps. A position-only map that avoids doubles only on its particular text stays open. |
| Fixed reset at every space | EXACT | Fact 155, step 1964. With an emitted space, one common 83-card reset, 27 separated reader sites including space, 1–12-letter words and a possible final cutoff, the new solver proved infeasibility in **62.6 CPU seconds**. This used no presumed literal copies. The wider word-length case and the original capped space-only relaxation stay open. |
| First glyph is external | ASSUMED | Facts 100/102/116, steps 1827/1833/1860. The `83^-8` survival bound assumes an inside first glyph and a particular free-move comparator. The direct framing pilot lacked power. |
| Shared starting deck | STATISTICAL | Facts 157/158/179/180, steps 1970/1973/2082/2083. The return-gap score was at the **74.58th** independent-key and **1.25th** shared Separator16 percentiles. Later matched power gates did not settle the reset question. |
| Deck, alphabet and mechanics | ASSUMED | Facts 1/78/103/145/156/161/168. Exactly 83 cards, A27–A30, fixed sites, the cyclic advance and a distinct space action jointly define the practice model. The A27 runner includes space in its 27 symbols. The number of actually used letters and the second mover remain unknown. |
| Reading order | ASSUMED | Fact 98, step 1824. Physical row reconstruction agrees. Its alternate-clock-order test stayed gated. Reset bodies can be permuted as whole units without changing any within-body check. |
| Free per-letter moves | STATISTICAL | Facts 44/123/161, steps 1274/1872/1988. Against matched C0nd prose/template controls, corrected **p=.005858** became **.1113–.2226** when E1/W1 were omitted. The exploratory **.003** post-fork tail used opening-child relabels. Neither comparison identifies Separator16. |
| Zero doubles favor separated sites | STATISTICAL | Fact 164, step 2009. Matched bilingual plants had zero doubles in **1,600/1,600** with separated sites and a space-card guard, **105/1,600** with unrestricted sites and **1,531/1,600** with separated sites alone. The sampled likelihood ratios are **15.24×** and **1.045×**. |

Each independent script passed satisfying and violating synthetic controls before reading its glyph input. New receipts were recorded before opening the historical receipts. The pure-advance, stateless and space-reset exclusions use the declared inner-body clock order and first-glyph strip. P31’s 30-cell equality crib, P32’s supplied-deck two-mover reader and the step 1991 runner have synthetic evidence for their stated configurations. Those experiments leave the Eye premises open. [Full conditions](../results/foundation_2101_20261129/TABLE.json) · [Comparison with original receipts](../results/foundation_2101_20261129/RECONCILIATION.json)

## Weak points, in order of estimated test effort

| Premise | What could look different | Prior check |
| --- | --- | --- |
| External frame | The first glyph behaves like a legal early deck read at clock zero. | 1827 lacked power. The proposed schedule comparison is new. |
| Reading order | A different row-pair traversal restores repeat-checked copy charts in held-out suffixes. | 1824 measured seams and left alternate order gated. |
| Shared reset | Labels unused in both opening prefixes lose their zero-offset excess after the forks. | 1970 measured a different return statistic. 1973/2082/2083 stopped at power. |
| Free moves | Masked returns are ordinary once the strongest opening is removed. | 1274 saw this sensitivity. |
| Separated sites | Quiet-span returns resemble unrestricted, zero-double controls. | 2009 measured the zero count. 2036–2038 gated bank geometry. |
| Deck and alphabet | Reader capacity and return geometry favor a wider alphabet or changing sites. Unseen cards have no direct glyph signature. | 1771/1834/1944/1988 left the relevant inference open. |

The first three rows supply candidate tests with matched controls. Each starts with synthetic power on the precise contrast. The frame test comes first because a wrong strip changes the clock used by every finite exclusion here. No decoder ran or fitted an Eye key. Only scripts and compact receipts are retained. [Candidate Tier 1 rows](pending/step2101_IDEAS_ROWS.md) · [Ranking details](../results/foundation_2101_20261129/WEAK_POINTS.json) · [Stage clocks](../results/foundation_2101_20261129/CHECKPOINTS.json)
