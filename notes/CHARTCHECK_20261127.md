# Eye chart conflict · Step 1886

**The blind chart failed in 20/80 L1249 decks and 19/80 W4 decks with the split geometry. Both meet the frozen 20% threshold for ordinary. Free moves gave 0/80.** Exact abutment was scarce, with 2 L1249 and 9 W4 decks and no free decks. Use **es1884-0587** as the representative Eye release, at **31.1%** conditional probability. No readable Eye text appeared. [Rates](../results/chartcheck_1886_20261127/MAIN_SUMMARY.json) · [Revised bundle](../results/chartcheck_1886_20261127/EYE_SUPPLY_R.json)

## Calibration

The committed 1884 replay recovered all five minimal cores and ten single releases. In zero-based body coordinates, raw window 10 spans E4 56–88 / E5 57–89 and raw window 13 spans E4 71–98 / E5 72–99. They overlap by 18 glyphs, then abut after trimming nine per end. The abutting charts map glyph 26 to 54 and 73. True ties passed on all 64 toy and 40 full-size decks. The checker detected 38/40 isolated wrong edge ties (95% Wilson 83.5–98.6%). [Replay](../results/chartcheck_1886_20261127/STAGE0.json) · [Soundness](../results/chartcheck_1886_20261127/STAGE1.json)

Finnish W4 reached 4/10 geometry hits in the first pilot. One adjustment retained the first of up to 24 independent keys with the blind split, based on geometry alone. The adjusted pilot reached 10/10 in each arm. The main run froze and pushed before testing 40 decks per arm. It regenerated the 240 original unedited decks, added 240 edited-passage decks and matched them to letter shuffles preserving the planted alignment and mismatch positions. The selected decks took 407 key draws, at most five each. The first draws give a separate estimate under independent keys. [Frozen protocol](../results/chartcheck_1886_20261127/PROTOCOL.json) · [Push receipt](../results/chartcheck_1886_20261127/PUSH.json)

| Practice arm | Selected, overall and given split, with 95% Wilson CI | First draw, overall, with 95% Wilson CI | First draw, given split |
| --- | --- | --- | --- |
| EN L1249 | 11/40 · 16.1–42.8% | 5/40 · 5.5–26.1% | 5/19 |
| FI L1249 | 9/40 · 12.3–37.5% | 5/40 · 5.5–26.1% | 5/22 |
| EN W4 | 9/40 · 12.3–37.5% | 6/40 · 7.1–29.1% | 6/28 |
| FI W4 | 10/40 · 14.2–40.2% | 3/40 · 2.6–19.9% | 3/24 |
| EN free | 0/40 · 0–8.8% | 0/40 · 0–8.8% | 0/19 |
| FI free | 0/40 · 0–8.8% | 0/40 · 0–8.8% | 0/23 |

Pooled selected CIs were **16.8–35.5%, 15.8–34.1%, 0–4.6%** by law. A split pair itself was a two-window conflict in **15/80, 19/80, 0/80**. Among exact-abutment decks the full chart failed in 2/2 L1249 and 7/9 W4, with 1 and 7 direct abutting-pair conflicts respectively. Unedited decks failed in 5/80, 3/80, 0/80. Matched shuffles failed in **11/80, 13/80, 0/80** overall and **11/57, 13/54, 0/50** given their own recovered splits. The Eye conflict was known before this exploratory comparison. [Intervals and per-arm controls](../results/chartcheck_1886_20261127/MAIN_SUMMARY.json)

The 39 selected conflicts had smallest cores of two windows in 36 decks and three in 3. All minimal cores through arity four numbered 54 pairs, 10 triples and 6 quadruples. At least one planted edit fell in either trimmed span in 93/135 bridges on conflicting decks and in 48/50 direct conflict bridges. Thirty-six decks had a wrong tie among the single releases. Fifteen had exactly one wrong tie and could clear the full chart by releasing it. [Case receipts](../results/chartcheck_1886_20261127/)

## Release

On the eight eligible held-out decks, the position rule ranked the true release first in **3/8 (37.5%)**, versus **16.2%** expected for uniform selection. Mean log loss was 2.35 versus 2.79. Twelve other held-out conflicts fell outside the one-error rule. The weighted recipe therefore uses the fitted distribution. Its leading Eye branch releases E4 **66** / E5 **67**. If a single wrong tie accounts for the conflict, the candidates bound the aligned edit to E4 **66–75** / E5 **67–76**, with either message able to carry the changed letter. All 148 retained links pass the chart with the reset prefixes. The loader and a 1,027-glyph weighted-recipe round-trip passed. [Rule](../results/chartcheck_1886_20261127/RELEASE_RULE.json) · [Recipe](../results/chartcheck_1886_20261127/RECIPE_R.json) · [Verification](../results/chartcheck_1886_20261127/STAGE3.json)

Research used **357.0 CPU seconds** from the 00:50:22 UTC start. The final receipt recount normalized numeric JSON keys and agreed with all saved rates. Owned compiled scratch was removed. The bundle supplies zero named Eye letters. [Closeout](../results/chartcheck_1886_20261127/CLOSEOUT.json)
