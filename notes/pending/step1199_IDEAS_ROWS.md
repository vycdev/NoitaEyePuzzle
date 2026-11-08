A fixed rule for choosing between two equivalent letter namings corrected both earlier mistakes and kept all nine correct test results unchanged. The new test recovered all four hidden English/Finnish messages exactly, while the Eye search and all scrambled controls produced no readable text.

|ID|Tier|Idea|Verdict|Numerical evidence|
|---|---|---|---|---|
|1199-SYM|1|M1-3 reflection selector|CONTROLS PASS|12 reduced exhaustive puzzles,28 legal keys,6 cross cell 49; 11/11 development ≥1007; 9 exact unchanged; random 2/4 reflection|
|1199-GATE|1|Fresh M1-3 R owner gate 1,800 s|PASS|before [1027, 1027, 1027, 1027]; after [1027, 1027, 1027, 1027];null UNSAT 4/4; no readable nulls=True|
|1199-EYE|1|One gated frozen M1-3 Eye R with matched parents|[('Eye', 'UNSAT'), ('null0', 'UNSAT'), ('null1', 'UNSAT'), ('null2', 'UNSAT'), ('null3', 'UNSAT')]|489.332770221 paid bits/counting crossover 302.028940254; readable=False; see notes/RGATE_20261108.md|
|1199-TAIL|1|Fresh long-cap ciphertext-only pairs|DIAGNOSTIC|8 calls; 0 SAT; 8 CAPPED; no gate credit|

NEXT: Run a matched PM-versus-OLD M1-6 R pilot on fresh English/Finnish plants with caps of 1,800 seconds, with complete reduced controls.
