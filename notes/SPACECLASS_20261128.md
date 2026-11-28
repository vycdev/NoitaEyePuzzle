# Fixed space glyphs · Step 2029

**The nine Eye bodies admit no fixed space-glyph class marking 10–25% of their cells under the 246 repaired window ties.** Those ties join **78 of 83 glyphs**, accounting for **994 of 1,027 cells**. The first two body cells of east1 contain glyphs 66 and 5, both in that component. Selecting it would put two spaces together. Leaving it out allows at most **33 space cells**, below the required **103**. No readable text appeared. [Eye proof and components](../results/spaceclass_2029_20261128/STAGE2.json)

## Exact test and controls

The ledger check found no exact repeat. The earlier stationary homophone test used different alignments. The cyclic and reshuffled pool bounds impose specific emission orders. Step 1964 tested a reset at every space, and step 2028 proposed the fixed-class check. [Ledger and toy receipt](../results/spaceclass_2029_20261128/STAGE0.json)

The solver assigns one Boolean to each of the 83 glyphs. It drops the frame from each body, forbids adjacent spaces, limits runs enclosed by spaces to 20 letters, equates roles at the repaired pairs, and requires 103–256 marked cells. The leading and trailing fragments are unrestricted. An independent position-based brute-force checker agreed on the complete solution sets of **6/6** planted toys across **2,304** candidate assignments. All six planted classes passed. Four boundary probes covered the 20/21-letter transition, an isolated space, and a double space. [Frozen test](../results/spaceclass_2029_20261128/FREEZE.json)

| Synthetic arm | Feasible | Recovered within 64 solutions |
| --- | ---: | ---: |
| Dedicated space, four English and four Finnish | 8/8 | 7/8 |
| Separator16 | 0/8 | |
| Eight random label permutations per Separator16 sheet | 0/64 | |

The pilot passed its 6/8 and at-most-2/8 gate. Seven positive counts ranged from **1 to 32**. The eighth enumeration found at least **65** partitions. All eight planted classes appeared. Each positive reused the same held-out prose and projected copies as its paired step 2027 Separator16 sheet. The positive encoder resets disjoint letter and space decks at each body. Each read advances its own deck by one. The 26 letter readers occupy nonadjacent sites. The 12–18 space glyphs use one rotating reader. The eight pairs preserved the native step 2027 opening forks and the equality patterns within each of the 18 original copied spans. Every sheet had zero adjacent glyph doubles. A global relabelling preserves every solution by construction, so the 64 relabellings check invariance. [Pilot](../results/spaceclass_2029_20261128/STAGE1.json)

## Eye certificate and robustness

CP-SAT and a direct enumeration of all **32** choices of the five singleton components both found zero primary solutions. The **72-rule inclusion-minimal core** contains 70 aligned-pair equalities, the adjacency at zero-based west1 body cells **31–32** (glyphs **0 and 25**), and the **103-cell floor**. It uses no word-length rule or density ceiling. Z3 independently rejected the core and verified a satisfying assignment for each single-rule deletion. [Core coordinates and deletion witnesses](../results/spaceclass_2029_20261128/STAGE2.json)

At a 30-letter limit with the density rule removed, both methods found exactly **two** partitions. They mark either no cells or the two occurrences of glyph **27**. The primary exclusion depends on the repaired ties and ordinary space density, and already holds with the word-length rule removed. The primary verdict gated off schedule export. [Robustness](../results/spaceclass_2029_20261128/STAGE2.json) · [Schedule disposition](../results/spaceclass_2029_20261128/STAGE3.json)

The clock started at **18:57:16 UTC**. The stages used **43.253 CPU seconds** and finished after **427.523 awake seconds**. The initial filename inventory traversed results and raw-data directories. Experiment content reads used named inputs, including one authorized read of the archived Eye glyph CSV. The retained ignored practice inputs, plant labels and sealed outputs total **247,569 bytes**. [Closeout](../results/spaceclass_2029_20261128/CLOSEOUT.json) · [Replay](../results/spaceclass_2029_20261128/REPRODUCE.md)
