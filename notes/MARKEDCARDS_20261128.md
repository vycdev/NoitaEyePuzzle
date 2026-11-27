# The marked-card test stopped at the W4 pilot

**The Eye packet stayed unopened.** The W4 control median was **15** distinct glyphs, below the required **greater than 16**. The other two medians were **21**. This run leaves the 16-mark design unresolved and supplies no Eye-derived lower bound. No readable text appeared. [Pilot receipt](../results/markedcards_1961_20261128/STAGE0.json)

| 50 draws each | Median distinct glyphs | Range | Draws above 16 |
| --- | ---: | ---: | ---: |
| Position-keyed Separator16 | 21 | 13–33 | 43/50 |
| W4 | 15 | 3–25 | 21/50 |
| Equal-width physical sites | 21 | 11–29 | 43/50 |

The sole frozen variant strips each frame glyph and starts at body clock zero. It counts a glyph once when one body shows it at clock `t` and a different body shows it at `t+1`. Both body orientations count. A card that never gets moved by space stays at its reset slot minus the clock, modulo 83. Reading it in both clocks would require adjacent reader sites, so every witnessing glyph would have to be marked. This is a whole-sheet distinct-identity cap, extending the pure-advance argument in fact 45 beyond the fork-local count of step 1782. [Frozen rule and seeds](../results/markedcards_1961_20261128/RULE.json) · [DIVOFF](DIVOFF_20261125.md)

The pilot used the nine lengths, exact opening tree, all 18 window positions and widths, and zero adjacent repeats. It held each window's synthetic equality signature fixed across the three control arms. Those signatures came from the step 1957 synthetic profile. The control design used one shared logical reader bank and sampled independent spaces only after each body's last protected clock, following one common space at clock one. W4 used a shared four-site ordinary move and a separate four-site space move. Two counters agreed on all **150** pilot sheets. [Pilot cases and signatures](../results/markedcards_1961_20261128/STAGE0.json)

The frozen practice gate required **19/20** plants to stay within 16 and **18/20** per control to exceed 16. The failed pilot stopped all four practice arms before they ran. The additional known-key round trips, Eye count and tails stayed gated. [Stage disposition](../results/markedcards_1961_20261128/CLOSEOUT.json)

**Lanes 1–2.** Keep the fixed-identity width unresolved. The pilot supplies no marked identities or Eye-derived width bound. [Hand-off](../results/markedcards_1961_20261128/STAGE3.json)

The run started at **22:19:37 UTC on November 27**, used **8.98 research CPU seconds** on one worker, and retained the frozen checker and seeds. The shortlist is unchanged. [Closeout](../results/markedcards_1961_20261128/CLOSEOUT.json)
