HEAVYMOVE tested the 29-card names-unknown solver under W4 moves touching at most four cards, with exact enumeration and physical certificates. Narrow controls passed 2/2, narrow-on-W4 passed 0/2, W4 whole-text passed 4/4, and W4 at 75% passed 4/4; no Eye input was fitted.

|Date|Step/tag|Hypothesis and expected result|Test|Result and numerical line|
|---|---|---|---|---|
|2026-11-11|1321 HEAVYMOVE|Widening legal moves preserves 75% recovery; narrow plants pass and narrow-on-W4 fails.|4 W4 plants, 2 EN/2 FI; 1200s/call; all 221474 moves; whole-text then 75% rule.|SIGNAL for synthetic tracked rung only; whole 4/4, 75% 4/4; narrow 2/2, wrong-law 0/2.|
|2026-11-11|1321 HEAVYMOVE null|A shuffled-text source should not yield a certificate or readable output.|Matched W4 null, 766 known, 1200s.|No-certificate expectation failed: 1/1 legal certificate; readable 0/1. Physical validity is not a language test.|

Tracked row: 2026-11-11; step 1321; 1283 smoother/exact W4 rounding/annealer; W4, names unknown, 29 cards, A27; known letters: 766/1027 (75%), lowest qualifying tested rung; 4/4 certified; 1200s inclusive, 2 workers.

NEXT: Complete the remaining three W4 50%-known cases with the same frozen 1200-second solver.
