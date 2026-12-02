# lane 2 pending rows — step 2243 (gathering: short rules for permutations of 83)

Folded by lane 1 into `notes/IDEAS.md`. Do not edit lane-1 files from here. Four sittings; the second
read fifteen further documents and added the two-variable (Latin-square) axis, the third closed the degree
ladder at degree 8, added the prime-degree group trichotomy, the sequencing negative and the Rédei family,
and moved the orthomorphism degree floor to `[9, 42]`; the fourth opened the three places where a short
description is measured against a **second operation** (multiplicative and exponential orthomorphisms, both
empty at 83; the degree of the difference of two permutation polynomials, which bounds one move's Carlitz
rank by the other's simplicity; R-sequenceability) and added Jordan's short-cycle theorem to the group
frame. Final counts: 67 sources, 25 items, 15 ideas.

## Two-sentence summary (plain English)

This step read the algebra of permutations of 83 points that have short descriptions — polynomial degree,
monomials, Dickson/Chebyshev, linearised maps, complete mappings and orthomorphisms and their multiplicative
and exponential variants, Carlitz rank, the Rédei family and the two-variable Latin-square reading — with no
test run and nothing decrypted, so no readable text appeared. The useful result is a nearly closed menu: at
83 no permutation polynomial has degree 2 or 41, every permutation binomial is a two-branch Legendre shape and
no binomial of degree ≤ 6 exists, every permuting Dickson map fixes one label and the affine and one-pole rungs
are already excluded per phase, only the additive combination law has any members at all at 83 (the
multiplicative and exponential ones are impossible, not rare), two moves that differ by a constant force one of
them to have Carlitz rank at least 41, every non-identity complete mapping of `Z_83` moves at least 8 labels and
orthomorphisms are `2^{-109.6}` of all pairs of bijections, a transitive group of degree 83 is one of only six
groups and a single certified 3-cycle plus primitivity would force `A_83`, and the only published
short-description class left standing is a low-bidegree bivariate polynomial, which costs 57 bits for nine
coefficients against 11,175 bits for naming 27 arbitrary moves.

## Tier 1 rows (gathering only — no experiment)

| Tier | Idea | Hypothesis / expected observation | Test | Result |
|---|---|---|---|---|
| gather | 2243-ALG83 | Permutations of `F_83` with short algebraic descriptions (degree, monomial, linearised, Dickson, complete mapping, Carlitz rank, local permutation polynomial) have forced cycle types, fixed-point counts, cycle-length bounds and commutation behaviour; these decide which "simple rule" stories survive the record's noncommutation facts. | Reading only: 48 source rows, 25 information items, 11 unrun ideas, two five-line arithmetic audits of a published claim at `q = 5, 7`. No solver, no glyph count, no fit. | READING COMPLETE: no test; rank 0/1 are already the record's AFFINE17/PROJECTIVE13; the only surviving class is low-bidegree LPP; a complete mapping of `F_83` is either ≥44-points affine or has rank ≥41, and its polynomial degree is either affine or ≥9. |
| 1 | 2243-GROUPAUDIT | The eighteen certified relabellings are explicit maps of 83 labels, so the group they generate is computable exactly. By the trichotomy for transitive groups of prime degree it can only be intransitive, one of `C_83`, `C_83⋊C_2`, `C_83⋊C_41`, `C_83⋊C_82`, or `A_83`/`S_83`. | Schreier–Sims on the certified maps; report orbit partition, group order, solvability, and whether the group reproduces the 44·41 failed-square structure. | UNRUN (proposed, 60–90 min, no naming) — the cheapest decisive test this corner produces |
| 1 | 2243-MONOPART | A monomial (`x^d`) rule forces the three labels `{0,1,−1}` to be fixed by every move and the other 80 to split into two 40-blocks (elements of order 41 and of order 82). Search all 91,881 triples of common fixed labels, then ask whether the 80-part splits into two 40-blocks every map respects. | Finite exact check over the certified partial maps. | UNRUN (proposed, 45–75 min, no solver) — a null result kills every monomial rule and the whole Legendre-binomial corner |
| 1 | 2243-FIXCENSUS | A naming-free census of the labels fixed by *all* certified relabellings separates the algebraic families: monomials force 3 (`{0,±1}`), every permuting Dickson map forces 1 (`{0}`), zero-constant-term polynomials at least 1, translations 0, random ≈0. | Intersection of fixed-label sets over all eighteen window relabellings, on the labels where each map is defined; per-word counts over `NONABELIAN1058` and `COMMTRIM1761` as a secondary. | UNRUN (proposed, 60–90 min) — the cheapest test that can still kill the last single-variable family |
| 1 | 2243-RANK2 | Carlitz rank 2 is the first untested rung after AFFINE17 (rank 0) and PROJECTIVE13 (rank ≤1); it contains 6,806 explicit full 83-cycles at a prime field. | Same 4/4 exact-gate preflight, then one Eye call under its own freeze. | UNRUN (proposed, 3–4 h) |
| 1 | 2243-ORTHOGRAPH | `ω(Orth(Z_83)) = 81` exactly and the only complete set in `P(Z_83)` is the 81 scalars; a second complete set is Evans's open Problem 5 and would give a non-Desarguesian projective plane of order 83. Any "letters index pairwise-orthogonal moves" design therefore lands on the abelian family unless it realises that open object. | Reading plus the level-completeness audit at `q = 5` (3,125 functions → 5 solutions, all affine) and `q = 7` (823,543 → 7, all affine). | READING COMPLETE: the published "non-linear level-(p−2) complete PP" claim is false at `q = 5, 7` as literally stated |
| 1 | 2243-TYPE13 | Rank-1 maps at 83 realise exactly thirteen cycle types, but they cover ≈52.5 % of all permutations (81 fixed points plus one 2-cycle is half of permutation space), so the list refutes only on a *miss*. | Cycle type of every certified word against the thirteen; report miss rate, not hit rate. | UNRUN (proposed, 45 min, weak power) |
| 1 | 2243-TRANSPOSE | A complete mapping never has a 2-cycle; the record's own mixing analysis puts moves at 3–5 transpositions, which would have 2-cycles, so the orthomorphism reading of a per-letter move may already be dead. | 2-cycle count of each certified word. | UNRUN (proposed, 30 min) |
| 1 | 2243-DECODE | A monomial or Dickson rule makes one (or three) labels carry no letter information at all, so ~1/83 of ciphertext symbols would be filler — a ~12-symbol accounting at 1,027 glyphs. | Per-shape degeneracy count against the flat glyph totals. | UNRUN (proposed, 90 min) |
| 1 | 2243-LPP22 | A per-letter rule is a Latin square, so its short description is a bivariate polynomial: bidegree `(2,2)` is 9 coefficients ≈57.4 bits against 11,175 bits for 27 arbitrary moves, and it is neither abelian nor forced to fix a label. | Counting preflight: solve the 9-unknown coefficient system over `F_83` with the row/column permutation conditions; enumerate if small; then test products. | UNRUN (proposed, 4–6 h, needs its own freeze) — the one axis this corner leaves open |
| 1 | 2243-ORTHOCOUNT | Count *exactly* how many bijections of `Z_83` extend a certified partial move and are orthomorphisms (permanent of the residual constraint matrix, after fixing the known images). Orthomorphisms are `2^{-109.6}` of all pairs of bijections, so a non-zero count with no freedom is over 100 bits of design evidence, and a zero refutes the orthomorphism reading of that word outright. The distance bound already excludes every word of support 4 or 6. | Exact Ryser-type permanent count per word, `d ≤ 8` known images, against the null `2^{-109.6}(83−d)!`. | UNRUN (proposed, 60–90 min, no solver, no naming) |
| 1 | 2243-DIFFDEG | With one declared naming, interpolate each certified move and each pairwise difference `θ_b − θ_a` over `F_83` and record `deg g`. The published inequality `nk + k(k−1)√83 ≥ 83 − gcd(k,82) − n` then forces a Carlitz-rank floor on the lower-rank member: `n ≥ 41` for `k = 1`, `21` for `k = 2`, `7` for `k = 3`. | Degree audit in the AFFINE17 chart; with rank 0 and 1 already excluded per phase, a pair whose difference has degree ≤ 3 makes "short algebraic rule" and "two moves differ simply" jointly impossible. | UNRUN (proposed, 60–90 min, needs one declared naming) |
