# Propagation before deck fitting · Step 2047

**Gate P failed with 0/4 exact reset decks.** The matched shuffles returned 0/2 decks. Gate G stayed closed. No readable text appeared. [Gate P](../results/propfirst_2047_20261128/GATE_P.json)

| Sheet | Outcome | CPU s | Deepest decisions | Wrong decisions there | Nodes per CPU s |
| --- | --- | ---: | ---: | ---: | ---: |
| EN1 | CPU cap | 600.000 | 229/236 | 54 | 9,268 |
| EN2 | CPU cap | 600.000 | 216/287 | 55 | 6,659 |
| FI1 | CPU cap | 600.000 | 125/213 | 34 | 10,896 |
| FI2 | CPU cap | 600.000 | 215/261 | 41 | 7,438 |
| SHUFFLE-EN | CPU cap | 600.000 | 138/236 | — | 8,516 |
| SHUFFLE-FI | CPU cap | 600.000 | 213/213 | — | 17,949 |

The depth and errors refer to the first deepest assignment that passed propagation and the word clauses. Fail-first can leave holes in body order. The four practice searches reached zero complete schedules. The Finnish shuffle reached 824 and the exact fitter rejected all of them. Both shuffles reached their time caps. Each search used nine bodies, unit advance and zero known letters. [Frozen method](../results/propfirst_2047_20261128/FREEZE.json)

The archive trial selected **fail-first**, scoring exact decks first and normalized depth next. Neither order recovered a deck at 120 CPU seconds per sheet and order. In body and fail-first order, EN11 reached 231/229 of 282 decisions. FI1 reached 102/209 of 308 decisions. Step 2044 froze archives only, so the new sheets used its inherited step 2039 held-out book generator. Word-rule rejections were applied before any search. Each shuffle inherited its parent's search cut and kept glyph counts, opening forks and zero adjacent glyph repeats. [Order trial](../results/propfirst_2047_20261128/ORDER.json) · [Input seal](../results/propfirst_2047_20261128/DEV_INPUT_SEAL.json)

### Wrong guesses and true controls

Propagation proved **58/80** wrong subtrees empty, including 22/40 tied and 36/40 untied. The observed median and 90th percentile were 1 and 160,945 nodes and 0 and 147 added decisions. Twenty wrong runs capped and two reached complete schedules that passed propagation. All 58 matched true prefixes reached their paired horizons. Across all 80 true prefixes, 24 capped, with observed node counts of 1 at the median and 187,660 at the 90th percentile. The earliest quarter had 6/25 extinctions, while the final quarter had 15/15. Each diagnostic used propagation alone with a cap of two million nodes or 20 CPU seconds. [Paired trials](../results/propfirst_2047_20261128/DIAGNOSTIC.json)

Step 2044 proved 43/80 wrong subtrees empty, with a median of one node and a 90th percentile of 103. Its two word-legal sheets account for 23/40 extinctions and its full panel included two word-rule waivers. The samples and the interior proof methods differ. [Step 2044](FLIPREFUTE_20261128.md)

### Checks and retention

The clock-order bank search and backjumping search stopped before deck fitting. Step 2031 used joint SAT, and step 2044 fitted decks at interior nodes. Four rebuilt executables and the derived fitter source matched step 2044 byte for byte. Both orders agreed with deck enumeration on 12 six-card cases, finding the same three legal schedules and confirming 828 empty-prefix verdicts across both orders. Propagation kept all 1,262 true prefixes from the four archives. [Stage 0](../results/propfirst_2047_20261128/STAGE0.json)

The run began at 22:39:48 UTC and used **4,996.50 native CPU seconds**. The frozen build, practice sheets, seals and raw transcripts are retained. [Retention](../results/propfirst_2047_20261128/RETAINED.json) · [Replay](../results/propfirst_2047_20261128/REPRODUCE.md)

NEXT: Propagate repeated-glyph and reader-slot constraints across undecided space gaps, then test whether they reject early wrong guesses on fresh word-legal practice sheets.
