# JOINTROUND — step1316, lane1

**The tested joint beam does not repair the 25% failure.** Readable synthetic text appeared in 8/8 oracle basin controls and 0/12 joint warm tests; pilot 0/0. Synthetic only; Eye untouched, no fresh gate or p83 credit. Pass≥1007/1027 plus legal all-nine exact replay satisfying cribs/ties; residuals are thereby equivalent.

Stage 0 **PASS**: known key 1027/1027, exact re-encryption; all 16 rounded table files bitwise equal and all eight selected warm counts exact. Existing FI NONE 361/367, TRUE 377/363; EN NONE 374/392, TRUE 360/380. Reused 1309 plants/tables unchanged.

|Basin,25% NONE|Actual starting correct→final correct /1027|
|---|---|
|EN|450→1027 certified; 600→1027 certified; 750→1027 certified; 900→1027 certified|
|FI|450→1027 certified; 600→1027 certified; 750→1027 certified; 809→1027 certified|

Lowest tested passing start: EN 450, FI 450. Same 8,392,960 proposals and seed 1309001. Starts were measured without annealing; they are projections, not certified texts. Keys retain 25–29/29 names and 25–27/27 moves: this is an oracle direction test, not a general accuracy basin. FI’s ≈900 target reached only 809 after 140,000 attempts. Gate permits a pilot: 450<best raw+100 (EN 554, FI 643).

Loss split, chronological raw→same-table rounded medians: FI NONE 448→362.5; FI TRUE 543→336.5; EN NONE 417→361.5; EN TRUE 443.5→331.5. All eight old selected keys instead use the prefix table; raw→selected mixes tables. The marginal log-score objective factors, so Hungarian names/exhaustive legal moves already attain its global legal maximum: joint gap 0. Broader assignment-LP bounds relax the defect-two law. Chronological legal→LP medians: FI NONE -255.186→-49.573; FI TRUE -241.613→-59.197; EN NONE -307.072→-58.420; EN TRUE -324.519→-57.208. Prefix gaps: 264.963 FI, 353.631–384.163 EN. These log-score bounds are neither achievable legal gaps nor character ceilings.

Joint beam: width 16, top 64 exhaustive legal moves/letter, four alternating passes; name swaps/coupled Hungarian proposals. Score=unchanged class/physical/LM objective+4×soft log evidence; 90s/table, two native workers. Preserve a certified old warm key; otherwise prefer certification, then inherited score across both tables. Classes, ties, cribs and narrow-law legality hold; reader mismatches invalidate certification. Frozen before grades, no answer-based selection/retuning. Ideal whole-text one-hot controls return 2/2 true keys; EN 75% controls retain 3/3 exact texts. All 24 main tables finish four passes: 3,659,712 evaluations, 0 caps.

|25% cell|Existing median|Joint median|Gain|Joint seeds|
|---|---:|---:|---:|---|
|EN NONE|383|382|-1|[383, 381]|
|EN TRUE|370|375.5|+5.5|[380, 371]|
|EN SHUFFLED|322.5|332.5|+10|[330, 335]|
|FI NONE|364|377|+13|[370, 384]|
|FI TRUE|370|357|-13|[348, 366]|
|FI SHUFFLED|325.5|330.5|+5|[319, 342]|

Pooled NONE/TRUE median 370.5→375.5, gain +5; required ≥60: FAIL. SHUFFLED gain≤NONE, pooled/each language: FAIL (EN False, FI True). Stage 3 SKIPPED_RULE: 0/0 passes; Joint warm gain/control rule failed. Unrun calls are not failures; bounded failure is not exclusion.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-11 /1316|Joint legal beam→unchanged1283/1301 annealer;L1249,p29|29 cards, narrow L1249, names unknown:75% EN/FI passes;50% FI only (fresh2/4);25% and below fail;83-card number unchanged|8,392,960 proposals/basin call;90s/joint table;12600s total|

Start 2026-11-11T11:02:04Z; report 8745.8s charged awake. Initial disk 92.32GiB; launches ≥6GiB; bulk only generated/tj1316. All children timed/reaped; independent physical replay 28,756 characters. Deviation: helper overlap caused 88.0s at three workers; launch guards prevent recurrence. No foreign process intervention. Ledger 1309 preserved, pending rows folded by hash, 1316 added; AGENTS/history unchanged. Receipts/commands/hashes: results/jointround_1316_20261111/BULK_MANIFEST.json.

NEXT: Replace the unconstrained soft move matrices with mixtures over exact L1249 legal moves, then replay the same 25% synthetic plants.
