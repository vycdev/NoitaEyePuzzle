# Starting-deck holes · Step 2050

**Eight holes worked on all four fresh practice sheets.** With 75 of 83 starting slots supplied, the reader recovered the exact card order and move size on every sheet. Three texts were exact. The fourth differed in one of 1,027 characters and both versions re-encrypted to the same nine bodies. All four 16-hole searches capped. Gate P required three reads at 16 holes or more and failed. Gate G stayed closed.

| Sheet | Holes | Outcome | CPU s | Bound at deepest exact replay | Move found | Covered cells | Correct text |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| EN1 | 8 | Read | 336.713 | 8 | 8 | 1,027 | 1,027 |
| EN2 | 8 | Read | 330.702 | 8 | 5 | 1,027 | 1,027 |
| FI1 | 8 | Read | 328.898 | 8 | 4 | 1,027 | 1,026 |
| FI2 | 8 | Read | 324.601 | 8 | 2 | 1,027 | 1,027 |
| EN1 | 16 | Capped | 600.000 | 8 | — | 733 | — |
| EN2 | 16 | Capped | 600.001 | 10 | — | 879 | — |
| FI1 | 16 | Capped | 600.000 | 10 | — | 869 | — |
| FI2 | 16 | Capped | 600.000 | 12 | — | 998 | — |

Each sheet stopped at 16 holes, leaving the 32- and 64-hole rungs unopened. Coverage on capped runs is the best provisional projection. Strict replay reached 148–253 of 1,027 cells on those runs. Move search and its scoring used most of the CPU budget. Exact binding used 109.0 of 2,400.0 CPU seconds at 16 holes. About 98% of those replay probes reached their internal binding limit, so the timing alone leaves the binding bottleneck unresolved. [Plant output seal](../results/deckholes_2050_20261129/STAGE1_PLANTS_SEAL.json)

## Matched controls at eight holes

Each control used its parent's eight-hole mask. The wrong-card controls exchanged four known positions in two disjoint swaps. All four capped without a legal key. Their coverages are projections. [Gate P](../results/deckholes_2050_20261129/STAGE1.json) · [Control output seal](../results/deckholes_2050_20261129/STAGE1_CONTROLS_SEAL.json)

| Control | Parent | Outcome | CPU s | Bound at deepest exact replay | Move found | Covered cells |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| W4 | EN1 | Capped | 600.000 | 5 | — | 606 |
| Count-preserving glyph shuffle | FI1 | Capped | 600.000 | 3 | — | 634 |
| Four wrong positions | EN2 | Capped | 600.000 | 4 | — | 943 |
| Four wrong positions | FI2 | Capped | 600.000 | 7 | — | 992 |

## Reproduction and scope

The shared ledger and research map showed no exact repeat. Step 2003 supplied wrong deck values. Step 1923 used a different family with readers and moved sets supplied. The unchanged step-2012 source rebuilt to its archived executable hash. Its archived English sheet read exactly and re-encrypted all nine bodies. At zero holes the new reader emitted identical decoded bytes and the blind search transcript matched after removing CPU timestamps. The complete unnamed key sets agreed on all 12 toy fixtures with 13 or 17 cards, zero to five holes, two move rows per fixture and every possible space site. Brute force checked 1,326,144 candidates. [Stage 0](../results/deckholes_2050_20261129/STAGE0.json)

The held-out English and Finnish sheets used the step-2012 generator, unit advance and uniformly nested holes. The planted move sizes were uniform from 2 through 11. The reader searched sizes 2 through 35 with zero known letters. A hole got a card only when a replay encountered a glyph it needed to place. Each body started from the same partially supplied order. Every emitted key used assignments shared and checked across all nine bodies. The lane started at 2026-11-28 23:52:57 UTC and committed the freeze before drawing the fresh sheets. All tested sheets were synthetic. The initial baseline compiler invocation inherited the system temporary directory. The frozen build and research scratch used repository-local storage. [Freeze](../results/deckholes_2050_20261129/FREEZE.json) · [Reproduction](../results/deckholes_2050_20261129/REPRODUCE.md)


Gate P finished after 4,328.329 awake seconds and 6,120.916 native CPU seconds. The closeout verified all twelve output hashes, the nested masks and the four recovered decks. It folded and removed the pending rows from steps 2048, 2049 and 2051. The frozen build, sheets, packets, transcripts and evaluator files occupy 7.65 MB in ignored storage. [Checks](../results/deckholes_2050_20261129/CHECKS.json) · [Tracked row](../results/deckholes_2050_20261129/TRACKED_ROW.json) · [Retained files](../results/deckholes_2050_20261129/RETAINED.json)

NEXT: Measure exact hole binding at 16 holes on fresh sheets with the move and space reader supplied.
