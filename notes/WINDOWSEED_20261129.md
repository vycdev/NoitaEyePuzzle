# Copy-window deck seeds · Step 2081

**The copy windows did not produce a usable starting deck.** Gate W passed on 0/8 Separator16 sheets. The seeds had 80–83 wrong cards, and 13/464 retained pairs gave the true reset-deck offset (2.80%). With the true deck supplied in the precheck, br2061-v1 recovered all 1,027 practice characters and re-encrypted every body with zero deck edits. [Gate W](../results/windowseed_2081_20261129/STAGE1.json) · [Replay audit](../results/windowseed_2081_20261129/CLOSEOUT.json)

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2081 | wsd2081-v1 and em2064-v1 exact S, move and site supplied | tz2034-v1 Separator16 | 0 | W failed 0/8. Repair pilot, P24 and Eye count closed. | 16.777 CPU s for 24 fits, one fit at a time, 12,600 awake s cap. |

## Precheck

The generator reproduced the archived Separator16 intake. The br2061-v1, em2064 and rebuilt step 2046 hashes matched. Independent scoring agreed with exact S on two true decks and 16 random decks. Both full keys re-encrypted all nine bodies. Free space was 78.58 GiB. [Precheck](../results/windowseed_2081_20261129/STAGE0.json)

Unit advance puts a read at site `p` and clock `t` in slot `(p+t) mod 83` in the reset frame. When both copied cards are at their reset slots, subtraction gives right clock minus left clock. Every qualifying pair satisfied this identity, including offsets −25 and −1. Among 246 pairs, 5 English and 4 Finnish qualified. In later-clock bands 32–47, 48–63, 64–79, 80–95 and 96–120, English counts were `1, 3, 1, 0, 0` and Finnish counts were `1, 1, 1, 1, 0`, out of `22, 26, 75, 111, 12`. [Clock bands](../results/windowseed_2081_20261129/STAGE0.json)

## Gate W

The ledger has no earlier deck build from these offsets. Step 1854 tested cycle closure for an older family and failed its power check. Step 2067 voted from raw glyph clocks without windows. Step 2017 used supplied opening-space flags and a window reader bank. Here, 18 repaired post-fork windows supplied 246 distinct pairs. The filter discarded closures forced by the alignment itself. Exact S selected disjoint rotations with a random fill for the remaining cards. [Step 1854](ADVCYCLE_20261126.md) · [Step 2067](DECKSYNC_20261129.md) · [Step 2017](DECKSEED_20261128.md) · [Reproduction](../results/windowseed_2081_20261129/REPRODUCE.md)

| Sheet | Both at reset | True offsets | Glyphs in true offsets | True / kept | Seed wrong | Window shuffle wrong | Independent key wrong |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English 1 | 3 | 6 | 9 | 0/56 | 81 | 81 | 79 |
| English 2 | 1 | 6 | 8 | 4/75 | 83 | 78 | 81 |
| English 3 | 5 | 6 | 11 | 0/69 | 82 | 82 | 83 |
| English 4 | 1 | 5 | 9 | 1/65 | 83 | 83 | 82 |
| Finnish 1 | 3 | 13 | 20 | 2/39 | 82 | 82 | 83 |
| Finnish 2 | 5 | 11 | 22 | 0/51 | 80 | 83 | 83 |
| Finnish 3 | 5 | 8 | 13 | 0/73 | 82 | 82 | 80 |
| Finnish 4 | 13 | 22 | 31 | 6/36 | 81 | 82 | 82 |

True offsets touch at most 31 glyphs per sheet, while W requires 43 correct cards and 70% precision on 6/8 sheets. The filter kept 5/489 correct on window shuffles and 5/464 under independent keys. Both control arms averaged 81.625 wrong cards against 82 expected (aggregate match tail 0.184 each). One shuffle beat its 256 sampled uniform decks, failing the strict control check. [Per-arm totals](../results/windowseed_2081_20261129/STAGE1.json) · [Control audit](../results/windowseed_2081_20261129/CLOSEOUT.json)

The run began at 10:34:18 UTC and W finished at 387.638 awake seconds. It retained ten keyed sheets, 24 seeds, the known-deck replay and the verified builds, totaling 5,993,500 bytes. No post-repair decks were generated. The initial file-name inventory was broader than the allowlist. Experiment reads followed the named inputs and loaded no Eye glyphs. [Retention](../results/windowseed_2081_20261129/RETAINED.json) · [Start](../results/windowseed_2081_20261129/START.json)

NEXT: With anonymous reader sites supplied, count how many reset positions the first two space clocks per body force on fresh practice sheets.
