# Exact hidden-site tracking · Step 1814

**No rule qualified for an Eye check, and no readable Eye text appeared.** All 336 decisions in the 12-rule bilingual pilot capped. The stop rule closed the full panel and left the 80 compact rules without new Eye verdicts. [Pilot results](../results/exacttrack_1814_20261126/STAGE1.json) · [Untested rules](../results/exacttrack_1814_20261126/STAGE2.json)

Step 1807 already tracked exact card positions with unknown glyph names. This tracker adds a choice of the most constrained live message frontier, sparse updates in rotating coordinates, and exact short-path constraints between reader sites. [Step 1807](JOINTRULE_20261126.md) · [Tracker](../scripts/et1814_track.cpp)

## Correctness

Tier B shares the reset deck, glyph naming and a cyclically non-adjacent bank of 27 sites. Identical ciphertext openings merge into one path. Each known glyph identifies a starting card and forces its current reader site. A new glyph branches over legal sites holding unnamed cards. Rotating all sites and the reset together permits anchoring the first read at zero. Tier A shares the bank and gives each message its own reset and names.

- **400/400 decisions across 320 toy decks agreed with exhaustive fixed-bank search.** The oracle found 339 feasible and 61 infeasible across 11–17 cards and 3–5 sites.
- **10/10 supplied-key plants re-encrypted all nine messages exactly.** Pure advance, swap two forward, insert three back and reverse five replayed 10,270 of 10,270 symbols, with the same count for hidden letters up to site renaming. The ten fully blind companion calls capped.
- Synthetic equal-glyph labels replayed four prior verdicts. Pure advance failed at E3 **20/102** in Tier A and E1 **66** with W1 **67** in Tier B. Swap two forward failed at E1 **42/45** in both tiers with the interior reads left unknown. These are published positions after removing the framing glyph. The widened pure-advance receipt publishes 35 positions without their glyph equality groups. A synthetic legal labelling fits those same positions, so the historical widened proof could not be replayed from its position list alone. [Correctness receipt and historical pins](../results/exacttrack_1814_20261126/STAGE0.json)

## Frozen pilot

The sample included all three named rules, four of the 18 swaps and five of the 59 three-cycles in the frozen catalogue. The order prioritized the smallest cumulative unread drift footprint over the first 12 clocks. The old generated directories held the earlier Eye guards. Practice cases were regenerated with fresh seeds using the archived generator, framing and four audited Gutenberg books (77483, 2358, 34631 and 34241). Raw and normalized book hashes matched. [Pilot design](../results/exacttrack_1814_20261126/PILOT_FREEZE.json) · [Source audit](../results/driftrule_1810_20261126/SOURCES_FINAL.json)

Each rule received five W4 and five pure-advance controls per language. All **240** control decisions capped, for **0/5** rejections in every cell against the **4/5** pilot bar. All **96** blind true-rule plants also capped, leaving no site-renaming accuracy to score. The search assigned a median of **57** and a maximum of **101** of 918 merged reads. The **1.20 CPU-second** limit per decision used **403.40 CPU seconds** across the pilot calls.

The run started at **05:00:46 UTC**. Completed Stages 0 and 1 took **96.25** and **405.34 CPU seconds** respectively. The first toy pass was interrupted to remove redundant work in the independent-reset oracle, then the same cases were rerun under the original deadline. Its CPU time was unmeasured. The catalogue-count correction preceded the freeze and all pilot draws. Stage 4 made zero reads and produced no new cores. Generated practice sources, binary and logs were removed. The task directory retains only its ignore rule. [Closeout](../results/exacttrack_1814_20261126/CLOSE.json) · [Eye stage receipt](../results/exacttrack_1814_20261126/STAGE4.json)

NEXT: On step 1809’s synthetic six-card decks, test whether requiring repeated letters to share one move row improves exact recovery with reader sites supplied.
