# Corrected injective plaintext-codebook control

The earlier `results/offset_rotor_coupling_v1/RESULT.json` used plaintext ranks drawn from all 83 values and assigned `q[p] = support[p % 24]`. That q table is noninjective across plaintext ranks, so its large synthetic positive is only a relaxed control; it did not validate the stated injective codebook with at most 30 plaintext classes. The original artifacts are preserved.

This corrected run keeps the same RNG seed (2026100708), 8 body lengths (914 total events), and fixed first-event cipher-label increment mutation. It draws exactly 24 plaintext classes, maps them injectively to 24 distinct cycle residues, and uses a bijective 83-label coordinate map. The positive is linearly consistent; the fixed mutation passes the old pair-difference projection but makes the shared-coordinate system inconsistent. The mod-5 exhaustive oracle and explicit four-event cycle counterexample are unchanged.

The condition remains necessary but not sufficient, and it requires a candidate plaintext sequence. This is synthetic-only: no Eye data were read and no cipher family is excluded.
