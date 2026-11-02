|Tier|Step|Proposal/test|Result|Status|Receipt|
|---|---:|---|---|---|---|
|1|902|B2 repaired readability, A27; T/C/H/P book-disjoint, unchanged881 REAL Gibbs plans|REAL rejection 3/512; NONE acceptance 512/512; required<=5 and<=1|READABILITY_FAILS; no pilot/gate/Eye run|notes/SMALL_KEY_GATE_20261102.md; results/small_key_gate_20261102/HELDOUT.json|
|1|902|B2 repaired readability, A30; T/C/H/P book-disjoint, unchanged881 REAL Gibbs plans|REAL rejection 1/512; NONE acceptance 512/512; required<=5 and<=1|READABILITY_FAILS; no pilot/gate/Eye run|notes/SMALL_KEY_GATE_20261102.md; results/small_key_gate_20261102/HELDOUT.json|

898 calibrated on disjoint intervals of its plant books, rather than its training books, so separate-book calibration was missing. The repaired lexical rule fails the required NONE test under the inherited Gibbs REAL source; both alphabets stop before solver pricing or gate, with no unknown readable text and no weight movement.
