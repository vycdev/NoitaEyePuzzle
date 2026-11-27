# Relabelling survival by move law · Step 1953

**The frozen Eye reading supplied no move-law exclusion.** It found 18 unrestricted windows and 11 within the detector’s ±6 offset range, with zero detected links at any gap. The short-gap count was **n = 0**, outside the frozen range of 3–12. Zero shared glyph observations fall in the nominal [0,10) band and leave the survival fraction undefined. The exploratory reading stopped before interval tests, likelihood ratios or the wrong-offset and fixed-window shuffle controls. No readable Eye text appeared. [Single Eye receipt](../results/relabelwidth_1953_20261127/STAGE3.json)

## Fresh practice power

The gate passed on **180/180 scorable keys**. All self-exclusions were **0–2/20**, and **0/1,440** same-opening replacement panels gave a link. There were **46** powered directions, including nine that qualified for the gate. L1249 and W4 excluded W16 on **19/20** and **20/20** draws, respectively. W16 excluded each narrow law on **20/20**. W4 excluded W8 on **11/20**, with **8/20** in reverse. Free and every other law excluded each other on **20/20**. Separator16 excluded L1249/W4 on **9/20 and 8/20**, with **5/20 and 4/20** in reverse. [Power and controls](../results/relabelwidth_1953_20261127/STAGE2.json)

Each matrix entry is the count out of 20 draws from the row law that fall outside the column law’s frozen 95% interval at seven links and 20–30 shared glyphs.

| True law | L1249 | W4 | Separator16 | Separator32 | Shared2-75 | Shared2-875 | W8 | W16 | Free |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| L1249 | 1 | 1 | 5 | 1 | 12 | 17 | 8 | 19 | 20 |
| W4 | 1 | 1 | 4 | 0 | 9 | 14 | 11 | 20 | 20 |
| Separator16 | 9 | 8 | 0 | 0 | 3 | 6 | 17 | 20 | 20 |
| Separator32 | 3 | 3 | 5 | 2 | 13 | 16 | 7 | 18 | 20 |
| Shared2-75 | 16 | 16 | 0 | 0 | 0 | 1 | 20 | 20 | 20 |
| Shared2-875 | 17 | 16 | 0 | 0 | 0 | 0 | 20 | 20 | 20 |
| W8 | 8 | 8 | 19 | 8 | 19 | 20 | 2 | 12 | 20 |
| W16 | 20 | 20 | 20 | 19 | 20 | 20 | 12 | 1 | 20 |
| Free | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 0 |

## Calibration and diagnostic

The calibration used 48 independent keys per law and 24 separately seeded nine-message practice panels per key. Each pilot key supplied one uniformly drawn seven-link subset conditioned on 20–30 shared glyphs. Calibration and pilot used separate seeds, checked against steps 1948, 1951 and 1952. Each link had a trimmed gap of at most 16 clocks, the unchanged step 1952 rule. The central 95% intervals admitted their endpoints. Of 5,652 law, link-count and denominator cells, **321** had at least 2,000 accepted draws and **5,331** remained missing. The final freeze used exact subset sampling for the pilot after eight calibration keys with valid combinations missed the capped sampler. This left the tables and gate unchanged. [Protocol](../results/relabelwidth_1953_20261127/PROTOCOL.json) · [Tables and calibration](../results/relabelwidth_1953_20261127/STAGE1.json) · [Sampler check](../results/relabelwidth_1953_20261127/PILOT_SAMPLER_FREEZE.json)

W8 and W16 extend W4 with eight- and sixteen-site moves beyond the common advance for each non-space letter. Free draws an independent unrestricted permutation for every letter. The full-deck diagnostic used 630 known breaks from ten separate keys per law. It confirmed **195/200** detected survivor sets. For L1249 versus W8, AUC rose from **.594** with detected links to **.770** with exact gaps on shared glyphs, then to **.900** with exact gaps and all 83 cards. For Separator16 versus W4, the corresponding figures were **.625, .790 and .815**. Both sampling and incomplete card coverage can limit discrimination. [Planted diagnostic](../results/relabelwidth_1953_20261127/DIAGNOSTIC.json)

Intake verified the detector digest and replayed all **41 L1249 and 41 W4** archived links, including their glyph sets. The awake clock started at **20:23:42 UTC** on November 27. The Eye stop was recorded at **1,574.563 awake seconds**, and the receipt audit at **1,612.232**. The stages used **1,131.75 CPU seconds**, followed by **4.03** for the audit. The seeds, tables and frozen test are retained. Ignored task scratch is empty. [Intake](../results/relabelwidth_1953_20261127/STAGE0.json) · [Audit](../results/relabelwidth_1953_20261127/CLOSEOUT.json)

NEXT: Validate survival links between different-offset windows against exact gap boundaries on fresh practice decks.
