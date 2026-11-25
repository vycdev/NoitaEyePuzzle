# RESETNAME1770 · Early reset-deck names

**No reliable naming hints.** None of the ten frozen settings met the practice accuracy rule. The secondary test admitted one Eye measurement at 18 positions with strict intersection. The Eyes gave **9 empty domains**, more than all 40 sampled floor-layout decks (range **1–7**) and within the range of every null group. The maximum matching covered **74/83** glyphs. Naming bits were undefined, **zero glyphs** had globally consistent names, and one raw singleton could not be promoted to a name. No readable Eye text appeared. [Pilot](../results/resetname_1770_20261125/STAGE2.json) · [Eye measurement](../results/resetname_1770_20261125/STAGE3.json)

## What was tested

For a read at site `s` and clock `t`, pure rotation gives reset site `(s+t) mod 83`. The 27 readers were `0,3,…,78`, and clock zero followed the marker. Each glyph observed at least twice contributed an intersection of the corresponding shifted reader sets. A shared opening node contributed once. The tolerant arm allowed one lost vote. Singlets and unseen labels started with all sites available. For a feasible graph, pruning retained every glyph/site edge occurring in any complete matching. When the matching failed, wrong-site rates used the raw restrictions and included empty sets. Feasible naming bits are bounded below by the Brégman–Minc permanent bound and above by the savings allowed by permuting assignments within groups of identical domains. [Frozen rule](../results/resetname_1770_20261125/PROTOCOL.json)

Earlier work counted within-message gaps, equal-clock agreements or pooled phases, or checked whether short return windows admit small card moves. Step 1626 used the same shifted-set intersection for touch cuts on a different bank and did not measure reset-name accuracy. Archived 1769 controls reproduced 20 known-key round trips. All **4,108** pure-rotation emissions and **2,241** dense reader/clock probes agreed with the rule. An exhaustive assignment comparison on **712** small matching graphs verified matching size, retained edges and bit bounds. Independent opening-trie reconstruction and glyph relabelling agreed for every control and pilot setting. [Controls and ledger review](../results/resetname_1770_20261125/STAGE0.json)

## Practice and placement

The freeze (`5c2a3d026`) reached `origin/main` before the 80 fresh draws. Each row below represents ten English and ten Finnish plants. The selected strict rule at 18 positions had **0/80** feasible matches, so bits were undefined for all eight cells. Error measures how often a restricted glyph’s planted site was excluded. [Per-plant scores](../results/resetname_1770_20261125/SCORES.json)

| Law | Median error EN / FI | Empty domains EN median (range) | Empty domains FI median (range) | At most 5 empties EN / FI |
| --- | ---: | ---: | ---: | ---: |
| L1249 | 35.4% / 33.6% | 3.5 (1–5) | 3 (1–6) | 10/10 / 9/10 |
| W4 | 39.4% / 38.4% | 3 (1–5) | 3.5 (1–7) | 10/10 / 9/10 |
| Random readers | 88.8% / 89.7% | 9 (4–11) | 8 (6–12) | 1/10 / 0/10 |
| C0nd | 88.9% / 91.6% | 8.5 (6–13) | 9.5 (6–13) | 0/10 / 0/10 |

At the same depth the one-miss L1249 arm matched all 20 decks, with median lower bounds of **22.2/21.2 bits** in English/Finnish and median errors of **10.8%/7.4%**. Only **2/10 English and 0/10 Finnish** plants met both naming thresholds, the best result across settings. W4 reached **0/10 and 1/10** there. At 18, 24 and 36 positions the strict rule met the secondary count criterion for both empty domains and matching deficit. The selection rule chose the first depth, then empty domains. The cutoff was selected and assessed on the same pilot, so the placement is descriptive. [Full pilot](../results/resetname_1770_20261125/STAGE2.json) · [Seed replay](../results/resetname_1770_20261125/REPLAY.json)

The single Eye computation used **69** opening-trie emissions and restricted **15** repeated glyphs. Its nine empty sets explain the entire matching deficit. The result conflicts with treating most early sightings as untouched rotations under the sampled floor-layout laws. Matching infeasibility alone did not separate the Eyes from practice, and this comparison does not isolate reader layout from perturbation rate or source. There is no hint file or recovery-gate credit. [Eye placement by cell](../results/resetname_1770_20261125/STAGE3.json)

The run started at **08:48:00 UTC** and finished measured stages at **395.401 awake seconds**, within the 9,000-second cap. Recorded stage CPU was **52.983 seconds** on one research worker. Initial clock, Git and ledger lookups were batched in parallel before the experiments. The compact score, seed and verification receipts are retained. The task kept no ignored scratch or practice keys. [Closeout](../results/resetname_1770_20261125/CLOSEOUT.json)

NEXT: Validate the frozen 18-position empty-domain cutoff on fresh English and Finnish books under the same four practice laws.
