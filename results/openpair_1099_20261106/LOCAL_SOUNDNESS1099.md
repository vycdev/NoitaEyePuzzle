# Conditional opening-local feasibility proof

This fallback is executable only after the sealed Stage 2 verdict is PAIR_WALL. It is report-only and supplies no Eye permission or recovery-gate credit.

Let the public PORT10 action selected by source letter `a` be `U[a mod 2]`, the bank site be `3a mod 83`, and the unknown initial physical card naming be the bijection `sigma`. Every body resets to that same naming. A full witness satisfies `ciphertext[t] = D_t[bank[a_t]]` and `D_(t+1)[x] = D_t[U[a_t mod 2][x]]`.

For a fixed opening hypothesis, first simulate only the supplied source prefixes using origin-site arrays starting at the identity. Each observed prefix glyph is required to occupy one determined initial origin site. If one site requires two different glyphs, or one glyph requires two different sites, no bijective initial naming exists. These contradictions prove EMPTY independently of a fitted solver.

Otherwise retain the unchanged swap-circuit constraints only through `W = maximum_opening_offset_count + 8` characters of each body. The nine-letter opening has W=17 and shape `[2,2,2,5,9,5,9,9,9]`; the five-letter opening has W=13 and shape `[2,2,2,5,5,5,5,5,5]`. Every initial naming, source membership, parity, action, ciphertext and shared-reset relation inside the retained window remains constrained. Chronological parity variables are the first fixed-search decisions; this changes search order without adding assumptions.

Restrict any full legal witness to its first W characters in every body. Its initial naming is still a permutation, and every retained constraint is literally one of its original constraints. It is therefore a local witness. Contrapositively, proven local infeasibility excludes every full extension of that crib. A local witness does not imply a full extension; a capped call is not an infeasibility certificate and must expand.

Reduced 7!/8! physical enumeration controls enumerate the complete local plaintext sets and compare their crib projections with all reduced three-letter cribs, including independently proved EMPTY cribs whose premises are sealed before the circuit calls. Every full legal witness's opening prefixes must pass the local check. These finite controls supplement the projection proof; they do not prove that PORT10 fits the Eye packet.
