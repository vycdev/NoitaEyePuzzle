# lane 2 pending rows — step 2246 (gathering: Latin squares of prime order and local permutation polynomials)

Folded by lane 1 into `notes/IDEAS.md`. Do not edit lane-1 files from here. This was a reading step:
no test, solver, simulation, statistic on the Eyes, fit or render was run, and no Eye input was read,
hashed or searched. Final counts: **28 sources, 47 information items, 13 ideas** (all ideas unrun).

## Two-sentence summary (plain English)

This step read what the published literature establishes about Latin squares of prime order that come from
local permutation polynomials — their degree bounds, their counts, their symmetry classes, and the
Latin-square and quasigroup ciphers built on them with the attacks that broke those ciphers — and nothing
was decrypted or fitted. The one short-rule class the previous reading left open turns out to be closed at
the bottom: over an odd prime a nine-coefficient bidegree-(2,2) rule is only an affine map, so at 83 there
are exactly 558,092 such rules, all of them commuting translations, while every published construction that
does reach order 83 lands on that same class or on a maximal-degree object of bidegree (81,81).

## Tier 1 rows (gathering only — no experiment)

| Tier | Idea | Hypothesis / expected observation | Test | Result |
|---|---|---|---|---|
| gather | 2246-LATINSQ | Latin squares of prime order described by local permutation polynomials have forced degree bounds, counts, symmetry classes and move structure; combined with the published attacks on Latin-square and quasigroup ciphers, these decide which "short per-letter rule" stories survive at 83 and what each check costs. | Reading only: 28 source rows, 47 information items, 13 ideas (none run); arithmetic only on published criteria, on description lengths at 83, and on two published construction families. No solver, no glyph count, no fit. | READING COMPLETE: no test; bidegree (2,2) collapses to the affine class by a published quadratic criterion, so the 2243 estimate of 4–6 h for its count is superseded; bidegree (3,3) survives with an explicit `F₅` witness; the general LPP compresses nothing. |
| 1 | 2246-NOAGREE | If the per-letter rule is one Latin square, no two letter-moves may agree anywhere (`M_a(s) ≠ M_b(s)`); a single shared value on a certified site kills every LPP description at once, and the condition is naming-invariant. A *fixed* label is legal and is not evidence. | For each pair of certified window relabellings with a common input label, test equality; report site and copy-arrow provenance for any hit. | UNRUN (25 min, naming-free, no solver) — the cheapest decisive check this corner produces |
| 1 | 2246-RATIO | Under the isolinear reading every ratio `M_b M_{b'}⁻¹` is a *single* 83-cycle, strictly stronger than "derangement"; a product of two or more cycles refutes isolinear while leaving a generic LPP alive. | Where two certified maps share domain and codomain, compute the ratio's cycle type. | UNRUN (45–60 min) |
| 1 | 2246-BIDE33 | Bidegree (3,3) is the smallest surviving class; its count over `F_83` is an explicit system of about 14 polynomial identities in 16 unknowns (cubic-PP criterion on both slices plus a non-vanishing condition). | Solve and enumerate; test each solution for isolinearity. | UNRUN (half a day, needs its own freeze; preflight at `q = 5` where the published census is known) |
| 1 | 2246-AFFCYCLE | An affine move is the identity, an 83-cycle, or one fixed label plus cycles of length 2, 41 or 82; any certified cycle of length 3, 5, 6, 7 … refutes the affine core without invoking commutation. | Cycle type of each certified completed map. | UNRUN (30 min, needs one declared naming) |
| 1 | 2246-CRITSET | At order 83 a square can be pinned by 1,723 entries and needs at least 96, while any ≤82 entries always complete; the record's budget is 1,027 glyphs, so "too short to determine a square" is not established either way. | Reading only: compare the record's symbol budget with the published `scs/lcs` windows. | READING COMPLETE (no run): 96 ≤ scs(83) ≤ 1723, constructive spectrum [1723, 3403] |
| 1 | 2246-ISOTEST | Fitting "up to isotopy" is not free: worst case `2^42.4` at 83, average-case polynomial only when row cycles are long — and the record's chains are short. | Reading only: state the cost under both bounds. | READING COMPLETE (no run) |
| 1 | 2246-RANK2 | Carlitz rank 2 is short compositionally (6 parameters ≈ 38 bits) and dense in coefficients (≥82 terms at 83), so "sparse polynomial rule" and "rank-2 rule" are disjoint hypotheses. | Reading only: state both description lengths. | READING COMPLETE (no run) |
| 1 | 2246-CUBE | A ternary rule is a Latin cube of 571,787 cells with the same no-agreement property; it expresses strictly more and costs strictly more, so it should follow the square question, not precede it. | Reading plus cost comparison. | UNRUN (30 min, no run) |
| 1 | 2246-ORTH | If letters index pairwise-orthogonal squares, the maximum at 83 is 82 and the extremal family is affine; orthogonality buys no non-abelian option and the object is an affine plane. | Reading only. | READING COMPLETE: line closed unless a design needs orthogonality |
| 1 | 2246-RANKCHK | Niederreiter's `rank A′ > rank A` criterion decides degree-2 multivariate permutation polynomials by linear algebra; it should give a second, independent proof of the bidegree-(2,2) collapse. | Write the 9×9 quadratic-form matrix with symbolic coefficients, impose the slice conditions, verify the rank criterion forces affinity. | UNRUN (45 min, arithmetic only) |
| 1 | 2246-CUBIC5 | The Corollary-2.9 slice system should reproduce the known `F₅` census (161,280 LPPs, 17,280 group-derived) and the published Example-22 non-isolinear witness before being run at 83. | Build and run the system at `q = 5`. | UNRUN (60 min, arithmetic on a published object) |
| 1 | 2246-GROUPAUDIT | 2243's group audit now has a sharper target: distinguish "the moves form a group" (group-isotope square) from "the moves merely generate a large group". | Schreier–Sims on the certified maps with copy identifications; report whether the move set is closed under composition. | UNRUN (60–90 min, naming-free) |
