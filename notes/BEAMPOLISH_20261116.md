# BEAMPOLISH — step1324, lane1

**The 43-card English plateau is a move problem: neither saved English key admits any card naming consistent with the supplied prefixes. Beam polish fails; the Finnish pass is preserved.** Readable synthetic text appeared in both true-move ceilings and the Finnish control; no new English completion appeared. No Eye input read/hash/fit or owner-gate credit.

Stage 0 **PASS**: the unchanged 1283 native solver and independent PUSH/PULL checks each recover 1027/1027 in EN/FI. Saved 1315 replay reproduces 791/1027, 30/43 names and 10/27 exact moves without rerunning its search. The 1322 beam changes only storage 32→64 and its size assertion. True moves/no names/75% known/width 256 give **1027/1027 in both languages**, exact nine-message replay, EN 0.371s/FI 0.048s against 300s. Both one-hot 43-card rounding controls return the original key.

|Saved 1319 key|Start correct/1027|Names correct|Moves exact|First beam (body 1–9; clock from 0)|Polish / control correct|Each arm seconds|
|---|---:|---:|---:|---|---:|---:|
|en_a1|778|32/43|13/27|68 emissions; body 6, clock 7|778 / 778|140.05|
|en_a2|790|34/43|15/27|68 emissions; body 6, clock 7|790 / 790|131.15|
|fi_control|1027|43/43|20/27|complete|1027 / 1027|0.16|

Both English keys miss 14/12 whole move rows. All EN beams stop while **every visited letter is supplied**; there is no branching or beam-width loss. Independent naming contradictions: en_a1: origin card29→glyph7 at body3/clock4, but origin card27→glyph7 at body6/clock7; en_a2: origin card31→glyph7 at body3/clock4, but origin card29→glyph7 at body6/clock7. These are constructive impossibility witnesses for those fixed moves, regardless of names or language score. Original-key equality remains diagnostic: the exact Finnish text needs only 20/27 original move rows.

Frozen on en_a1 before the others, unchanged thereafter: discard all saved names; width 256 decode once with moves fixed; at most three alternations of deterministic beam name completion, existing 1254 fixed-name prefix smoother (≤60s/240 iterations), unchanged exhaustive 1283 L1249 rounding with names fixed, then beam again. Ascending unused-name completion follows 1322. Only supplied prefix letters drive smoothing. Retain original/candidates by certificate then unchanged annealer objective, with LM ties for certificates. Stop only on a complete certified beam. Each unchanged 1283 control continues from the same saved key for the actual polish wall time. Every child is timed and reaped; total polish ≤600s/key.

Beam depths (initial plus three alternations): **en_a1 [68, 45, 45, 45]; en_a2 [68, 45, 45, 45]; fi_control [1027]**. Every EN beam is incomplete. Selected polish retains the original key on both EN cases; gains against controls are [0, 0]. Failed projected counts include 766 forced letters and are **not physical plaintexts**. Stage 1 misses both alternatives (one certified EN or +100 over control on both), so **Stage 2 SKIPPED_RULE: fresh 0/0, null 0/0**. An unrun null gives no readability result. This finite polish failure does not exclude the puzzle family or every possible move repair.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-16/1324|1283 continuation +1322 naming beam256/exact L1249 alternation|43 cards,L1249,A27,names unknown,readers supplied,766/1027 known: EN0/2 saved-key polish certificates;FI1/1 retained;fresh0/0;43 FI/29 bilingual frontier and83-card number unchanged|≤600s polish plus equal-time control;10800s task cap|

Start **2026-11-16T16:08:07Z**; report 1018.2s charged awake. Initial46.92GiB free; minimum recorded45.78GiB; launch floor6GiB. Peak2 child processes, one numerical thread; all reaped. Broken configuredPython3.12 symlink required a local Python3.14.7 runtime, numpy2.5.5/scipy1.18.1; saved native scores/replays match. Venv creation preceded task TMPDIR setup, so its ensurepip bootstrap used standard Mac temporary storage; subsequent install/research temp/cache/bulk are repository-local. An AST child-namespace bootstrap error was corrected before smoothing; failed log retained, settings unchanged. Initial filename-only discovery listed results too broadly; no unrelated result content or prohibited input was opened/hashed. Source/history/gate/AGENTS preserved. Pending1321 folded;1323 was already folded and is reflected in README/map. [Audit and regeneration](../results/beampolish_1324_20261116/BULK_MANIFEST.json).

NEXT: Build exact constraints linking card names across the known 43-card prefixes to repair incompatible moves before annealing, starting with tiny exhaustive puzzles.
