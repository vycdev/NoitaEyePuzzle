# Exact A4 form skeleton, step 1012

All positions here are zero-based framed c1-onward body positions; c0 is excluded and every body resets. Only the previously published 933 tree and E1/W1 equality mask are used before Stage 4. No raw Eye values are parsed or fitted in this stage. Body order is E1,W1,E2,W2,E3,W3,E4,W4,E5.

Let r(a) be the physical reader for letter a and m(a) the physical permutation applied **after** emission. Let F_x(t) map initial physical card positions to positions immediately before emission t on plaintext history x. F_x(0)=id and F_x(t+1)=m(x_t)F_x(t). The emitted card's initial position is F_x(t)^(-1)r(x_t). Initial naming is a common bijection, so two ciphertext symbols agree **iff** these initial positions agree. With R_t=F_y(t)F_x(t)^(-1), the exact equality condition is

`r(y_t) = R_t(r(x_t)); R_(t+1) = m(y_t) R_t m(x_t)^(-1)`.

This is both necessary and sufficient, for every legal A4 keyword and naming. The physical implementation supplies m and r independently of the search table.

Starting from equal reset states, equal emitted cards force equal letters because readers are distinct. Induction gives equal plaintext through the entire initial common ciphertext prefix. The first unequal ciphertext card forces unequal letters. This proves all 36 pairwise tree constraints. The nested tree is root depth2; left triple bodies0/1/2 depth24; right bodies3/4/5/6/7/8 depth5, its middle bodies4/6/7/8 depth9, and inner triple bodies6/7/8 depth20. Children of each node have **pairwise different** next letters, not merely at least one different child. There is no inference that different nodes' literal words are equal.

For E1/W1 the first24 letters agree and letter24 differs. The ciphertext mask at positions24–48 is `!!!!====!!!!=============`. After the fork the exact state equation replaces the reset induction: a ciphertext return may use equal letters at fixed reader points of R, or unequal letters at different readers connected by R. Four differing ciphertext symbols do not assert four differing plaintext letters; after the first fork those are separate tests. Re-agreement after four differing **plaintext** letters is permitted only when the transported readers coincide at the next emission. Equal plaintext suffixes conjugate R by common permutations; a nonidentity R never becomes identity through that common suffix. Distinct histories may have equal action products, or may retain unequal states whose relevant readers happen to align. Neither whole-state reconvergence nor literal copied return blocks follow from the mask.

The 188-letter consumer needs these fields (half-open intervals):

|Bodies|Interval|Logical slots|
|---|---|---:|
|all nine|[0,2)|2|
|0,1,2|[2,24)|22|
|3,4,5,6,7,8|[2,5)|3|
|4,6,7,8|[5,9)|4|
|6,7,8|[9,20)|11|
|0,1,2 separately|[24,30) each|18|
|3,5 separately|[5,6) each|2|
|4|[9,11)|2|
|6,7,8 separately|[20,25) each|15|

That is79 independent literal slots expanded into188 supplied letters. The skeleton fixes relationships, **zero actual letter values**. A form must hypothesize the literal shared parts and the fields; calling these constants decoded would be incorrect. Leaf variables have lengths6/6/6/1/2/1/5/5/5, whose first letters obey the node inequalities. Extra constraints from a chosen lexicon or the E1/W1 state equation can narrow the menu but are not plaintext recovered from ciphertext.

Validation:8192 ordered reduced-source pairs, full83-card geometry, four selected legal A4 keywords per alphabet,40960 position equations, no violations. Four supplied-key full49-tick mask witnesses (A27/A30 × equal/unequal plaintext at first return position28) physically re-encrypt exactly. Three planted faults are caught: missing reset, reversed permutation composition, and treating return ciphertext as copied plaintext. This is a proof plus finite implementation validation, not exhaustive enumeration of full A27/A30 keys or the actual Eye face equations. The mask witnesses contain random letters and supply no language or recovery-gate credit.
