# Step 2092 · Second-move inference

P26 passed with three certified practice reads and three keyless controls. On exact decks, residual seeding recovered seven of eight hidden moves, compared with five and seven for the random controls, so the 24-card repair and P27 stayed closed.

| ID | Hypothesis / expected observation | Test / numerical result | Tier 1 outcome | Receipt |
| --- | --- | --- | --- | --- |
| 2092-P26 | Complete the frozen 2087 random-deck control | 3/4 certified plants. W4, glyph-shuffle and random-deck controls keyless at 386, 397 and 372. Rerun 1,798.009 CPU s. | PASS (synthetic) | results/secondmove_2092_20261129/P26.json |
| 2092-M2 | Space-only conflicts seed the withheld move and beat both controls by three sheets | 7/8 certified reads at 519.712 CPU s. Random 5/8 at 168.944 CPU s. True-width random 7/8 at 152.249 CPU s. Residual seed median three edits. | FAIL (comparative bar) | results/secondmove_2092_20261129/STAGE1.json |
| 2092-P27 | Joint repair of 24 scrambled cards and a withheld second move | Pilot and P27 stayed closed after the Stage 1 margin of +2 and 0. | NOT RUN | results/secondmove_2092_20261129/DOWNSTREAM.json |
