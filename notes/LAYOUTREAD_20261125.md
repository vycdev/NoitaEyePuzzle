# LAYOUTREAD1776 · Known letters and reader sites

**No tested level or crib shape fixed the 27 labeled sites.** With all 1,027 letters supplied, the fit returned the planted layout on **0/4** random non-adjacent decks and **0/2** floor controls, allowing a common rotation. The full-layout power rule stopped the whole-text benchmark. The supplied-layout smoke test separately reproduced all 1,027 practice letters. [Layout grades](../results/layoutread_1776_20261125/STAGE2.json) · [Read decision](../results/layoutread_1776_20261125/STAGE3.json)

The table gives exact random layouts out of four, proven unique optima out of ten, and total fit CPU seconds. Both shapes share the full-text calls.

| Supplied | Nine prefixes | Whole messages first |
| ---: | ---: | ---: |
| 1,027 | 0/4 · 0/10 · 77.2 | 0/4 · 0/10 · 77.2 |
| 840 | 0/4 · 0/10 · 77.8 | 0/4 · 0/10 · 77.4 |
| 720 | 0/4 · 0/10 · 77.5 | 0/4 · 0/10 · 77.5 |
| 480 | 0/4 · 0/10 · 77.1 | 0/4 · 0/10 · 76.9 |
| 240 | 0/4 · 0/10 · 76.2 | 0/4 · 0/10 · 76.1 |
| 120 | 0/4 · 0/10 · 30.5 | 0/4 · 0/10 · 34.9 |
| 60 | 0/4 · 0/10 · 5.2 | 0/4 · 0/10 · 1.4 |

The solver returned **130/130** feasible incumbents and proved **32/130** objective optima in **765.84 CPU s**. All 130 fits had a proven zero optimum margin, including the 98 capped searches, because a swap duplicates any optimum. All four full-text shuffles had feasible fits with zero margin. The shuffles preserved the missing letter names, so none met the frozen requirement for a margin strictly below the smallest plant margin of zero. Per-case receipts distinguish capped objective bounds from proved minima. [Solver receipts](../results/layoutread_1776_20261125/STAGE2_FITS.json)

| Full-text plant | Wrong sites | Wrong among used letters | Unused letters | Equivalent layouts, at least | Selected score minus planted |
| --- | ---: | ---: | ---: | ---: | ---: |
| L1249 English | 15/27 | 13/24 | 3 | 6 | -2,112 |
| L1249 Finnish | 9/27 | 3/19 | 8 | 40,320 | -439 |
| W4 English | 12/27 | 11/25 | 2 | 2 | -732 |
| W4 Finnish | 19/27 | 14/22 | 5 | 120 | -3,117 |
| Floor English | 19/27 | 16/24 | 3 | 6 | -4,545 |
| Floor Finnish | 9/27 | 3/20 | 7 | 5,040 | +114 |

Each wrong-site column uses its own best common rotation. Unused letters make the full layout ambiguous in principle. Swapping two such reader sites preserves the occupied sites and all nine ciphertexts. A used reader anchors the rotation, so the factorial counts above survive the rotation quotient. Each swap was replayed physically. Among equal-glyph pairs from the four random plants, the wrapped equation agreed at **51.8% at 0-17, 22.4% at 18-40, 8.9% at 41-82, 4.2% at 83+** by later clock. Every disagreement had at least one displaced endpoint, and the agreement fell with clock depth. All four random-deck layouts found at full text scored below their planted layouts. The Finnish floor fit scored 114 points above the planted layout, so maximizing this score can favor the wrong sites. The audit recomputed 280 layout scores and 84 rotation grades. [Audit](../results/layoutread_1776_20261125/AUDIT.json)

The **11:58:22 UTC** start pinned upstream `b5ebc3a4c9fc`. Freeze `a45edaeaf06a` reached origin before the draws. All six plants had natural zero doubles on their first draw. Stage 0 replayed four non-adjacent decks in both directions and certified a known key on one. The local adapter threaded arbitrary non-adjacent sites through the frozen proposal and root code. The archived floor proposal matched its committed bytes after substituting the original wall-time field. The three guarded children used **179.94 CPU s**. Stage 3 used **0 CPU s** across L1249 English, W4 Finnish and the matched shuffle. The power stop leaves all three cases without a text, residual grade or read-solver shuffle verdict. No ignored scratch was retained. [Controls](../results/layoutread_1776_20261125/STAGE0.json) · [Freeze](../results/layoutread_1776_20261125/PROTOCOL.json) · [Reproduction](../results/layoutread_1776_20261125/REPRODUCE.md) · [Retention](../results/layoutread_1776_20261125/RETENTION.json)

NEXT: Test a joint sparse-move solver that fits the readers used by the crib and leaves the other sites free, on fresh practice plants with hidden text and matched shuffles.
