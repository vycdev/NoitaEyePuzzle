# Whole-message move descent · Step 2062

**The archived practice sheet read exactly, but an 11-card counterexample stopped the hidden-move test at Stage 0.** Both archived binaries rebuilt to their recorded hashes. The reproduced nd2059-v1 run repaired 16 wrong cards in eight swaps, returned score zero and recovered 1,027/1,027 characters with exact re-encryption of all nine bodies in 5.568 CPU seconds. [Stage 0 receipt](../results/movedescent_2062_20261129/STAGE0.json)

| Date | Step | Solver | Family version | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-29 | 2062 | md2062-v1 using the 2046 forced-replay score and nd2059-v1 | Separator, unit advance, 83 cards and supplied space site. Planned sizes 10–14. | 0 | Stage 0 stopped on a native score of 62 versus exact score 64. L3 and the recovery pilot stayed gated. | 10,800 awake seconds. Stage 0 checkpoint at 492.313. Archived repair 5.568 CPU seconds. |

## Correctness wall

The native score matched literal physical replay on 240 edited moves from the archived 83-card sheet. Each left transposition has a right-transposition counterpart by conjugation, giving 3,403 distinct edits at full size. On the small decks, nine paths matched exhaustive selection before a candidate in the tenth path disagreed. The audit evaluated 2,568 candidates through the failing sweep. Both the native single score and the native sweep gave 62 for the left transposition of sources 7 and 10. Literal fixed-cardinality dynamic programming and exhaustive bank enumeration both gave 64. [Complete toy input and scores](../results/movedescent_2062_20261129/STAGE0.json)

The space site consumes one of five reader slots. The best three ordinary sites cover 30 reads, while the best four cover 16. At the archived lower price bound of −12 the three-site bank still wins, with a penalized value of 66 versus 64 for four sites. Extrapolating from this bound yields ordinary coverage of 18, two more than any legal four-site bank covers. The native score is therefore two too low. The two sizes tie at −14 on this witness. [Archived scorer](../scripts/da2046_v1.cpp#L98)

## Stage outcomes and retention

L3, the pilot, the escape, P7 rungs A and B, and their controls and extensions stayed gated. They used zero CPU seconds and no fresh sheets were drawn. No Eye glyph file was opened. The run started at 03:35:05 UTC. Frozen builds, copied practice inputs, the archived sheet and its repaired deck and move, and the toy reproducer are retained in this clone. Ignored scratch was about 6.5 MiB. [Reproduction and retention](../results/movedescent_2062_20261129/REPRODUCE.md)

NEXT: Replace the negative price floor with a proven bound and rerun the Stage 0 oracle audit before opening L3.
