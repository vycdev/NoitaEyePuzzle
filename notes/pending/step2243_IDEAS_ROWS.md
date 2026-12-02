# lane 2 pending rows — step 2243 (gathering: short rules for permutations of 83)

Folded by lane 1 into `notes/IDEAS.md`. Do not edit lane-1 files from here.

## Two-sentence summary (plain English)

This step read the algebra of permutations of 83 points that have short descriptions: polynomial
degree, monomials and Dickson/Chebyshev families, complete mappings and orthomorphisms, and Carlitz
rank, with no test run. Nothing readable appeared, because nothing was decrypted; the useful result is
that polynomial descriptions are always *longer* than the permutation (516.4 bits of coefficients
against 413.9 bits for the permutation), that the whole degree-5-and-below menu at 83 has at most 85
members, and that Carlitz rank is the published "short description that can fail to commute", whose
lowest two rungs the record has already tested per phase (AFFINE17, PROJECTIVE13).

## Tier 1 rows (gathering only — no experiment)

| Tier | Idea | Hypothesis / expected observation | Test | Result |
|---|---|---|---|---|
| gather | 2243-ALG83 | Permutations of `F_83` with short algebraic descriptions (degree, monomial, linearised, Dickson, complete mapping, Carlitz rank) have forced cycle types, fixed-point counts and commutation behaviour; these decide which "simple rule" stories survive the record's noncommutation facts. | Reading only: 34 source rows, 25 information items, 6 unrun ideas. No solver, no glyph count, no fit. | READING COMPLETE: no test; the two lowest Carlitz rungs (affine, one-pole) are already the record's AFFINE17/PROJECTIVE13 per-phase tests; the first unread rung is rank 2; a complete mapping of `F_83` is either ≥44-points affine or has rank ≥41. [Report](../gather/GATHER_2243.md) |
| 1 | 2243-FIXCENSUS | A naming-free fixed-point census of the words the record already certifies separates the algebraic families: monomial and `D_3(x,1)` moves force exactly 3 fixed labels, Möbius ≤3, a few-transposition move ≈83−2k, random ≈1. | Fixed-label counts over `NONABELIAN1058`'s 2,604 length-≤4 words and `COMMTRIM1761`'s 12 defined squares. | UNRUN (proposed, ~90 min) |
| 1 | 2243-RANK2 | Carlitz rank 2 (`≈2^31.9` functions, two-pole convergent) is the first untested rung of the short-description ladder after AFFINE17 (rank 0) and PROJECTIVE13 (rank ≤1). | Same 4/4 exact-gate preflight, then one Eye call under its own freeze. | UNRUN (proposed, 3–4 h) |
