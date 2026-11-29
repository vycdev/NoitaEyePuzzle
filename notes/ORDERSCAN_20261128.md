# Common card order · Step 2049

**EXPLORATORY. The Eyes scored 9,339 against the frozen cutoff of 8,879. All 20 Eye-matched shuffles scored lower.** The working bracket is **up to eight cards moved per space**, the largest size with measured power. The score also falls in the size-16 pilot range, where 6/20 sheets flagged. Co2012-v1 and the deck and reader-bank solvers can try eight first while retaining larger sizes. No readable text appeared. [Eye result](../results/orderscan_2049_20261128/STAGE3.json) · [Handoff](../results/orderscan_2049_20261128/HANDOFF.json)

The single Eye access rebuilt 1,027 body glyphs from the physical directions, stripped one frame glyph per body and matched the archived SHA-256. The frozen optimizer ran once on those glyphs. The 20 shuffles preserved each body's glyph counts, shared openings through their forks, and zero doubles. Their scores ranged from **7,147 to 8,131**, with median **7,512**, no threshold flags and inclusive upper tail **1/21**. The run discarded the fitted order after checking its score. The Eye score was above the minimum size-8 fit and below the lowest size-4 fit in this pilot. [Eye access](../results/orderscan_2049_20261128/EYE_ACCESS.json) · [Per-sheet scores](../results/orderscan_2049_20261128/PILOT_SCORES.json)

## Practice gate and order accuracy

| Moved cards | English flags | Finnish flags | Total flags | Median fitted / true score among flags | Median correct directed neighbours among flags |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 10/10 | 10/10 | 20/20 | 18,222 / 17,985 | 75/83 |
| 2 | 10/10 | 10/10 | 20/20 | 14,253.5 / 12,762.5 | 15/83 |
| 4 | 10/10 | 10/10 | 20/20 | 12,013.5 / 9,557.5 | 8.5/83 |
| 8 | 7/10 | 10/10 | 17/20 | 10,399 / 5,984 | 6/83 |
| 16 | 2/10 | 4/10 | 6/20 | 9,262 / 3,489 | 3/83 |

Gate P passed with **0/20** glyph-shuffle and **0/10** W4 false alarms. The gates required at least 16 flags among 20 plants at a nonzero size and at most two false alarms in each control group. The fit concentrated the sites even when it recovered few reset-deck neighbours. At size eight, the true order scored below cutoff on every detected plant. The solver handoff is a search priority under this practice prior. [Gate and comparisons](../results/orderscan_2049_20261128/STAGE2.json) · [Independent replay](../results/orderscan_2049_20261128/VERIFY.json)

## Method and checks

The ledger yielded related tests of fixed geometric orders (1998), learned orders on selected copy arrows (2042), and physical replay with a supplied move (2046). No exact repeat was found. Stage 0 matched the archived body digest and the immutable input blob without opening the Eyes. Five fresh known-key round trips and one archived step 2034 replay passed. The true order on the pure-rotation sheet put all 1,027 observations on **25 of 27** reader sites. Independent histogram checks and **40,960** incremental swap checks passed. The initial filename search included `results/`. Subsequent reads used named inputs. [Intake](../results/orderscan_2049_20261128/STAGE0.json)

The frozen score counts unordered pairs landing on the same `(p(g) − t) mod 83` site. One representative per shared-opening or copy class leaves **666** observations at their original clocks. Separated reader sites explain why equal glyphs one clock apart cannot both be clean under an unchanged order. Development compared the pair score and a variant penalizing adjacent occupied bins at two depths. The winning fit uses all clocks, cyclic-order swaps and restarts, and **1.25 CPU seconds** per sheet. Development used Gutenberg 1400 and 65928. The fresh pilot used 1260 and 71242. The freeze reached `origin/main` before the first pilot draw. [Freeze](../results/orderscan_2049_20261128/FREEZE.json) · [Publication](../results/orderscan_2049_20261128/FREEZE_PUBLISHED.json)

The run began at **23:48:06 UTC on November 28**. The Eye stage ended at **1,093.101 measured awake seconds**. The development, pilot and Eye searches used **668.763 native CPU seconds** in total. The frozen binary, five intake sheets and 130 held-out synthetic sheets were kept for replay and comparisons. [Clock](../results/orderscan_2049_20261128/CLOCK.jsonl) · [Retention](../results/orderscan_2049_20261128/CLOSEOUT.json)
