# Step 1636 protocol

The tracked case is W4 family F, 29 cards, 960 known letters, EN0 with the `stride-01` reader layout supplied. FI1 with `floor-01-rev` supplied is the regression. Both are opened step 1580 practice packets. Use the stock worker and the local crops and suffix shuffle pinned in step 1629's `INPUTS.json`. Main prefix workers receive only their crop and no planted move rows or reset names. The stock ending worker can see the full masked ciphertext and its own independently replayed prefix certificate. Grade after it publishes the chosen ending. Sealed packets stay closed.

## Encoding and selection

For equal glyphs between emissions at positions `t` and `t + L`, use letters at `t` through `t + L - 1`. Consider all gaps `L = 4..12`. Within the common ciphertext trie, deduplicate on the history through the ending observation and the start position. Then deduplicate on the ordered letter tuple and the two reader sites.

Within each gap, sort returns inconsistent with pure advance first, then by descending number of deduplicated observations, then lexicographically by the word and readers. Take one per gap per round in increasing gap order. Charge `(L - 1) n²` clauses per relation against a fixed 73,000 bound. The precheck verifies the bound fits within 1% of both stock clause counts. A gap whose next item cannot fit has no later item that fits. This rule reads only the supplied glyphs, letters and readers. Record both the selected relations and the emitted clause hash before the timed workers.

Append a forward array of Boolean slot markers to the shared move rows. Start and end each have a single true marker, fixed at their respective reader. Each selected arc implies that a true marker at its source stays true at its destination in the following layer. The only nontrivial first-layer clauses leave the start slot. The only nontrivial last-layer clauses enter sites other than the end reader. Intermediate layers use at most `n²` clauses each, giving the specified bound. There are no glyph or deck-label links. A repeated letter reuses its move row.

Compare complete projected keys on the tiny fixtures against stock and physical enumeration. Check noncommuting rows and a false endpoint with no reset or deck glyphs in the formula. Separately verify both supplied practice keys satisfy the augmented formulas and replay their crops. Delay timed recovery until checks and freeze pass.

## Timed comparison

Run stock then returns, in serial, on FI1 at 240 seconds for prefix and 30 for its conditional ending. Both must select an ending with pinned C1, achieve at least 1,007/1,027 correct letters with an equivalence witness for each residual, and independently re-encrypt all nine bodies. Close the English stage if either fails or if the remaining awake time or timed recovery dispatch budget cannot cover the full English comparison.

Run the same two arms on EN0 at 540 seconds for prefix and 45 for its conditional ending. Time starts before creating the worker, so construction comes out of the allowance. Run the 45-second pinned suffix ending on the identical crop for every arm that qualifies on EN0. Reuse its own verified prefix. Count a control as completed silent only if it exhausts with zero legal endings and zero selected reads. A qualifying EN0 read with its completed silent control earns one additional distinct opened English case. Two prefix caps leave the row unresolved. Changes in clauses, decisions or conflicts alone do not advance it.

The worker dispatch ledger may reserve at most 1,800 seconds across the four recovery arms and both controls. Check disk before launching each child, use one computation worker, and measure Mac awake time and child CPU. Close within 7,200 awake seconds. Preserve compact counts and replay certificates before deleting owned transient files. This synthetic comparison earns no owner recovery-gate credit.
