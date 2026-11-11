# MOVESFIRST — step 1322, lane 1

**The move landscape is the wall: the name-free scorer passes, but moves-first fails the basin pilot.** Readable synthetic text appeared in the known-key/true-move controls and reproduced English 392→1027 basin row; passes were 0/8 move-search calls and 0/4 matched annealer controls. Synthetic development only; no Eye read/hash/fit, fresh cohort, or owner-gate credit.

Stage 0 **PASS**: inherited EN/FI known keys each recover 1027/1027 with exact nine-body replay. The unchanged 8,392,960-proposal English basin run reproduces 392→1027, with 29 names/25 exact moves and bitwise-identical native output. The five-card/three-letter oracle explicitly enumerates 87,480 naming/text pairs; best text, used-card names and score match at 0/1/all supplied letters (compatible pairs 12/6/6). With full text and true moves, forced names match all 29 used cards in both languages. At 25% supplied and **no names supplied**, true moves give **EN 1027/1027, FI 1027/1027**, both certified at width 128. Before the first unknown letter, 28 EN/29 FI names are forced; the last EN name follows by bijection. This is chiefly a physical ceiling, not new LM power.

The beam visits increasing clock then body, carrying nine reset decks and one shared injective naming. First use binds origin→glyph; any forward or inverse naming clash kills that path. Score is 64 per legal emission +20 per supplied-letter agreement +the unchanged inherited conditional 1–4gram LM. Supplied letters are hard constraints. On death, only the deepest legal prefix is returned; unvisited characters stay −1. Legal prefixes can differ from the planted text; correct counts measure actual matches. Uncertified control counts are invalid full-text projections. Only complete legal replay certifies. Names in input files are ignored identity placeholders.

Frozen on one 75% EN plant before 25% search: width 128, 300s/call, 30s reheats, temperature 8→.025×, 35% random legal-row replacements/65% transposition conjugations; exact score ties rejected. Both 60s temperature pilots stop at a 112-character prefix; depth/score tie-breaking selects the lower temperature. Endpoints are identity, a 3-cycle or two disjoint swaps: 78,562 before reader filtering. All 26 variable moves remain searchable; no true move is fixed. Corrupt starts use uniform legal endpoints different from truth; controls use the same moves and 16 EN/18 FI correct names. Both methods receive 300s.

|Language,k damaged|Moves-first exact moves|Correct/1027|Emitted prefix|Certified|Control correct;moves;certified|
|---|---:|---:|---:|---|---|
|EN 3|15/27|150|150|no|—|
|FI 3|15/27|433|885|no|—|
|EN 8|19/27|236|238|no|389;14/27;no|
|FI 8|17/27|123|123|no|386;11/27;no|
|EN 15|9/27|117|117|no|352;1/27;no|
|FI 15|10/27|149|149|no|348;6/27;no|
|EN 26|2/27|122|122|no|—|
|FI 26|1/27|95|95|no|—|

Largest certified k: EN 0, FI 0 (0 means none of 3/8/15/26). Basin rule: **FAIL**; matched-control improvement=False. Shuffled-ciphertext k8 null: 1 emitted, 1 matching parent characters, certificate=False; no readable null text. SKIPPED_RULE: 0/0 from-scratch passes. The conditional stage was skipped under the failed basin rule. No further moves-first extension is permitted: k≥8 was not recovered. These bounded failures do not exclude the puzzle family.

|Date/step|Solver/version|Tracked known-letter number|Budget|
|---|---|---|---|
|2026-11-11/1322|Move-only SA +forced-name beam; L1249, p29|29 cards,L1249,names unknown,readers supplied:75% EN/FI pass;50% FI only(fresh2/4);25% and below fail;83-card result unchanged|300s/call; beam128; 12600s total cap|

Start 2026-11-11T14:54:18Z; report 3374.9s charged awake; initial 121.3 GiB free, launches ≥6 GiB. Peak 2 numerical children; every child timed/reaped. Bulk/temp/cache only generated/mf1322. Independent PUSH replay verifies all selected prefixes and complete witnesses; inherited inputs, AGENTS and the 98%+equivalence gate preserved. [Compact receipts and regeneration](../results/movesfirst_1322_20261111/BULK_MANIFEST.json).

NEXT: Close the moves-first line and test an exact multi-card transition likelihood on tiny synthetic decks, measuring the joint information lost by marginal warm starts.
