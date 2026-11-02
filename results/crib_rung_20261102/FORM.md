# Frozen form and forecast — step916

Frozen before any current synthetic plant is generated. Zero-based positions; ends exclusive.
Only the committed labelled opening tree, nine lengths and 18 passage coordinates enter this form.
This is a crib hypothesis, not a statement of Eye plaintext. A ciphertext isomorph does not prove literal plaintext equality; treating corresponding passage slots as the same repeated plaintext field is an explicit synthetic template assumption.

Shared opening segments:

|Field|Range|Bodies sharing it|
|---|---|---|
|H0|[0,2)|0,1,2,3,4,5,6,7,8|
|HE|[2,24)|0,1,2|
|HW|[2,5)|3,4,5,6,7,8|
|HW4|[5,9)|4,6,7,8|
|HW3|[9,20)|6,7,8|

Body lengths: 98,102,117,101,136,123,118,119,113 (1,027 total).
Opening-only known characters per body: 24,24,24,5,9,5,20,20,20.
The 18 repeated-passage fields, including overlaps and all endpoint pairs, are serialized in FORM.json and pins/PASSAGE_POSITIONS.json. All positions in either endpoint are supplied at CR_HEADER_MAP; overlapping positions count once. No extra backward-depth or return-tie positions are supplied.

Variable blanks after subtracting headers and passage endpoints:

|Body|Blank intervals (lengths)|
|---|---|
|0|[24,52) (28), [77,98) (21)|
|1|[24,28) (4), [56,59) (3), [86,102) (16)|
|2|[24,33) (9), [61,64) (3), [96,117) (21)|
|3|[5,101) (96)|
|4|[9,62) (53), [90,136) (46)|
|5|[5,123) (118)|
|6|[20,56) (36), [107,118) (11)|
|7|[20,33) (13), [66,67) (1), [110,119) (9)|
|8|[20,32) (12), [100,113) (13)|

|Level|Known characters per body|Total|Distinct observation nodes|
|---|---|---:|---:|
|CR_HEADER|24,24,24,5,9,5,20,20,20|151|42|
|CR_HEADER_MAP|49,79,84,5,37,5,71,96,88|514|405|
|CR_HALF nominal target|73,90,99,53,86,64,94,106,100|765|656 nominal|
|CR_ALL|98,102,117,101,136,123,118,119,113|1027|918|

CR_HALF adds the whole-word prefix of each variable field nearest half its character length, excluding partial boundary words; ties choose fewer characters. A field without a whole word adds zero. The numbers above are integer-half character targets, not promised actual word-aligned counts. Exact per-plant masks/counts are sealed before solving and reported separately. This rule must be frozen before prose exists: arbitrary word lengths prevent exact preplant numerical word-aligned counts. Observation nodes merge identical reset opening paths only; a repeated later field has a different state and is a separate observation.

Source: pinned904 opening-tree word-window builder, public EN/FI books, A27 with Finnish ä/å→a and ö→o. Verbatim word-window filler is retained outside the repeated-field mask; within that mask, the equality closure assigns each repeated position the letter at its earliest canonical occurrence. This is explicitly a segmented-prose template with copied fields, not untouched prose. Repeated plaintext fields alone do not guarantee ciphertext isomorphs. Before any claimed gate eligibility, measure all18 ciphertext isomorphs and require them for both plant and matched null; a failed geometry check cannot be silently counted as matched framing.

Forecast fixed before plants: supplied-key R0 will recover2/2 exactly. KP_LABELS CR_ALL may greatly reduce action domains but is forecast to cap on at least one of2 controls at600 seconds. CR_HEADER and CR_HEADER_MAP are forecast to recover0/4 under KP_FULL; CR_HALF0/4; CR_ALL0/4. Wrong cribs often conflict early under KP_LABELS; no forecast of universal600-second rejection under KP_FULL. No L* is forecast.

Both regimes use exact constraints only, with no language score. KP_LABELS supplies labels, ordered bank and origin, with all27 actions unknown. KP_FULL supplies none of these key components. Every crib letter is a hard plaintext constraint; no planted key values may enter a search input except the explicitly listed supplied regime. Exact original-key matches are diagnostic; a legal alternative key counts for text recovery only after independent full re-encryption. Unused action ambiguity is reported.

Power and budget: stage2 positive controls first, at600 seconds each. If CR_ALL KP_LABELS has no witness, record KP_WALL and stop the pilot as a failed prerequisite. If they pass, stage3 uses four fresh cases EN,FI,EN,FI, increasing levels, KP_LABELS then KP_FULL, true then wrong then null,600 seconds/case, maximum2,400 numerical seconds total; stop launching at the next whole-case cap if it would exceed that budget. This necessarily can censor later cells: the requested full96-case worst-case matrix would cost57,600 seconds, far beyond40 machine minutes. No unrun cell is called a failure or rejection. Total numerical study <=6,000 seconds. Stage4 only if L* and all matching requirements exist. No Eye run in this task.
