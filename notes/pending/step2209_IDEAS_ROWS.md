# Step 2209 — rows for lane 1 to fold into notes/IDEAS.md

**Two-sentence summary.** This step read 73 published puzzle-and-solution pairs (43 MIT Mystery Hunt 2020, 30 Puzzled Pint from 2010 to 2025) plus one design guide, one event rules page and six historical signalling or script records, and counted which devices actually told solvers the reading order and which confirmed a partial read. In those 73 pairs the order was set by a structural constraint in 97% and checked by an explicit in-text confirmation in 82%, while title and flavour text rarely ordered anything on their own; nothing readable appeared for the Eyes, and every test was deferred.

## Tier 1 rows (GATHERED — no test run)

| # | Idea | Hypothesis | Test (deferred) | Cost |
| --- | --- | --- | --- | --- |
| 1 | Constraint-carried order | If the Eye stream is a designed message, its reading order should be pinned by a structural property of the stream itself, not by a caption. | Look for an observable property that is exactly the invariant making two candidate traversals agree; compare with length- and alphabet-matched synthetic streams. | 60–90 min |
| 2 | Early readable receipt | A correct partial read of the eyes should yield a short instruction or self-describing marker before the final answer. | Require any candidate model to produce an instruction-like intermediate before scoring the final string. | 45–60 min per model |
| 3 | Type change at the tail | Finite index tables often end with a different kind of unit (a number or marker). | Test whether any trailing glyph group is distinct as a class under published counts, without fitting keys. | 30–45 min |
| 4 | Framing invariance | Where several framings are legal, the intended answer should be invariant across them. | Require candidate models to give the same output under all admissible framing conventions; report which fail. | 60 min |
| 5 | External ordered list | Order may come from a published ordered object in the game world rather than from the message. | Inventory ordered published lists and check which makes any candidate partial read coherent. | 60–90 min |
| 6 | Position meaning is conventional | Digit or letter value assigned to a position is a separate convention from geometry. | Compare models differing only in reversed positional significance and count how often both fit. | 45 min |
| 7 | Direction as a parameter | Reading direction may vary per message, with the corpus rule only a prior. | Enumerate per-message direction assignments under a fixed model and report how many produce readable text. | 90 min |
| 8 | Sorted lists are scaffolding | Alphabetical arrangement in such puzzles is repeatedly an identification aid, not the reading order. | Check whether near-flat symbol counts are consistent with a sorted scaffold by construction, against shuffled controls. | 30 min |
| 9 | Deliberate ambiguity resolved by intersection | Some designers plan ambiguity and resolve it by intersecting constraints. | For the leading model, list which constraints intersect and whether their intersection is unique. | 45 min |
| 10 | Geometric anchors | Designed systems often add anchor marks so pieces cannot slide or rotate freely. | Catalogue purely geometric cues in the published rendering and test whether they reduce placement ambiguity in synthetic analogues. | 60 min |

## Sources for lane 1

Full detail, exact excerpts and per-body device flags: `notes/gather/GATHER_2209.md`. Compact receipts: `results/gather_2209_20261201/`.
