# Step 2243 · Short rules for permutations of 83: permutation polynomials, complete mappings, Carlitz rank

Gathering only, lane 2 (cryptography and puzzle design). The clock was started with `date -u` at
**2026-12-02 03:38:56 UTC** and ran in **seven sittings**: the first 03:38:56–04:04, the second
04:05:58–04:34:48, the third 04:34:55–04:52:40, the fourth 04:53:57–05:07:48, the fifth 05:08:53–05:17:01,
the sixth 05:18:33–05:25:00 and the seventh 05:25:37–05:4x, with clock samples listed in the last
section together with the reading/writing split. **The seventh sitting added no document: it audited the
clock arithmetic and replaced an over-counted reading figure with the wall-clock-derived one** (see the
seventh-sitting section and the closing section, both corrected rather than silently rewritten). The second sitting read fifteen further documents and added
Stage 5b (the two-variable reading); the third closed the degree ladder through degree 8 (everything on it is
Dickson) and added the group-theoretic trichotomy for degree 83, the sequencing/terrace negative at odd order,
the Rédei family and the degree floor for non-affine complete mappings; the fourth opened the three published
places where a short description is measured against a *second operation* rather than against degree — the
multiplicative and exponential orthomorphism variants (both empty at 83), the degree of the difference of two
permutation polynomials (which bounds one move's rank by the other's simplicity), and R-sequenceability — and
added Jordan's short-cycle theorem to the group frame; and a fifth sitting (05:08–05:2x) read the three
places that were still open — the orthomorphism-as-permutation-matrix lemma with the exact small-order
counts, the universal Carlitz-rank ceiling and the fully classified rank-3 rung, and the Rédei
same-cycle-structure criterion with its iterate fixed-point ladder — adding the **diagonal** form of the
per-letter condition. The final counts are **70 sources, 25 items, 18 ideas**.

This is a reading step. **No test, solver, simulation, statistic on the eyes, fit or render was run.**
The only arithmetic below is on the sources' own formulas and on description lengths at `p = 83`; every
such number is labelled *arithmetic*, and none of them measures the published glyphs. Two five-line
enumerations were run in the second sitting, both of them audits of a *published statement* at `q = 5`
and `q = 7` and neither touching the puzzle: they are in the receipts and are described where they are
used. No Eye input file was read, hashed or searched. No ledger, map or lane-1 file was touched.

The question. The eyes relate 18 windows by per-window relabellings, each a permutation of 83 labels;
83 is prime; the recorded relabellings do not commute and do not fit a small group (`EYE_FACTS` facts
11, 13, 14, 34, 71); and the standing direction says the general deck key is larger than the text
unless the per-letter moves follow a simple hidden rule. The canonical "simple rule" class for
permutations of a prime-sized set is algebraic. The affine maps are already excluded by the
community's AGL result; this step asks what the published literature establishes about the remaining
short algebraic descriptions — degree, monomials, linearised maps, Dickson/Chebyshev, complete
mappings and orthomorphisms, and Carlitz rank — and what each family forces that an arbitrary
permutation does not.

**Answer in brief.** Four short-description axes exist and they are not independent. Degree is
almost always maximal (a random permutation's polynomial has degree exactly `q−2`), so a low-degree
rule is a tiny menu: at 83 the complete degree-≤5 list has at most 85 members, described by ~7 bits
against 413.9 bits for a general permutation. Monomials, linearised maps and *composition-closed*
Dickson families are abelian, so they cannot produce the record's noncommuting pair *inside one
family*; only Dickson maps with `α ∉ {0, ±1}`, which are explicitly **not** composition-closed, and
the non-abelian complete-mapping class escape that. Carlitz rank is the published notion of
"short description that need not commute", and it is *inverse* to degree: rank ≥ q−1−deg, so at 83 a
degree-3 monomial has rank ≥ 79. Rank 0 is exactly the affine class the record already tests, rank 1
is the one-pole fractional-linear class the record already tests per phase (PROJECTIVE13), and the
first genuinely unread rung is rank 2 with its two-pole convergents. The single sharpest naming-free
consequence: a complete mapping of F_83 either agrees with an affine map on at least 44 points or has
Carlitz rank at least 41, so "short algebraic move" and "orthomorphism move" cannot both hold except
very near the affine rule. The second sitting added the axis that survives all of this: a *per-letter*
rule is a Latin square, so its short description is a **bivariate** polynomial, and a bidegree-`(2,2)`
one costs 9 coefficients (57.4 bits) against 11,175 bits for naming 27 arbitrary moves, with no abelian
or fixed-point defect — the one published short-description class the record's facts do not exclude.

The fourth sitting's three additions are of a different kind, and all three are negative-by-structure rather
than negative-by-count. (1) The additive law is the only combination law that has members at 83:
multiplicative orthomorphisms exist for no `n > 2` and exponential ones only for `n ∈ {2,3,4}` or `n = 2p`
with `p−1` squarefree, so both are *empty* at 83, for the same rank reason that makes Hall–Paige true.
(2) Two moves cannot both be short and differ simply: if `f` and `f+g` are permutations with `Crk(f) = n` and
`deg g = k`, then `nk + k(k−1)√83 ≥ 83 − gcd(k,82) − n`, so at 83 `k = 1` forces `n ≥ 41` and `k = 2` forces
`n ≥ 21`. (3) Orthomorphisms are `2^{-109.6}` of all pairs of bijections, so an orthomorphism-shaped move is
a `~110`-bit witness — and the 81 scalar orthomorphisms are pairwise at distance ≥ 8, which is also the
minimum support of any non-identity complete mapping of `Z_83`.

## Stage 0 · What the record already holds (index written before reading for credit)

`git status --porcelain` showed only the untracked `generated/gather2243/` directory this step
created. Searched, case-insensitive, whole-file: `notes/IDEAS.md`, `notes/EYE_FACTS.md`,
`notes/GATHER_SHORTLIST.md` and all 110 files under `notes/gather/`.

| Term | Files with hits | What the hit actually is | Is the matching theory read? |
| --- | --- | --- | --- |
| `permutation polynomial` | none | — | no |
| `orthomorphism` | none | — | no |
| `complete mapping` | `gather/GATHER_2146` (F2146-4), `gather/GATHER_2162` (F2162-1) | ordinary English in a 2006 puzzle-forum post and a 2023 Bilibili reply; not the algebraic object | no |
| `Carlitz rank` | `gather/GATHER_2237` (S2237-39) | "Smirnov words and **Carlitz compositions**" — a different Carlitz, in a probability book | no |
| `Dickson` | `IDEAS.md` (row `1163-DICKSON19`) | a proposed axis: "Dickson recurrence permutation; expected copied source blocks to induce shifted noncommuting relabellings" — result **UNCLEAR / UNRUN** after the binding positive-pilot stop | no (planned, never read) |
| `Chebyshev` | none | — | no |
| `monomial` | `IDEAS.md` (row `1169-TOFFOLI19`) | nested Boolean monomial **gates** in a 64-point block; a different object | no |
| `finite field` | `gather/GATHER_2142` (F2142-22) | the phrase inside a report of an affine commutator rank over two fields | partly (affine only) |
| `GF(83)` | none | — | no |
| `transversal` | none | — | no |
| `affine` | `IDEAS.md` (many rows), `EYE_FACTS` facts 13, 23, 34, 48, 61, 67, 68, 71; `gather/GATHER_2131`, `2135`, `2140`, `2142`, `2145`, `2148`, `2149`, `2155`, `2157`, `2159`, `2229`, `2233`, `2239`, `2240` | the AGL(1,83)/C83:C41 chart and exclusion, the affine-naming axes AFFINE17/PROJECTIVE13, the affine-coordinate probes, and the community dispute about the affine exclusion | **yes — treated as a premise, not a new item** |
| `projective` | `IDEAS.md` (rows `1158-PROJECTIVE13`, `1158-AFFINE17`; `notes/MARATHON98_20261107.md`) | a per-phase chart whose 13 maps are `u·x+v` or `u/(x−p)+v mod 83`, i.e. exactly the one-pole fractional-linear family; Eye UNSAT at cell 164 after a 4/4 exact gate | **yes — premise; see the overlap note below** |

Premises taken as given, not re-derived here.

- **Affine.** AFFINEREP1282: both selected full repaired branches are jointly non-affine under every
  83-glyph naming, *conditional on that branch's copies and a common naming*. The record's own
  guardrail says the opposite of a blanket exclusion: "Impose no blanket affine or involution
  exclusion" (`EYE_FACTS`, closing leaves). So rank 0 is excluded only branch-conditionally.
- **Noncommutation.** Fact 34's four-arrow certificate `F(G(33)) = 65 ≠ 77 = G(F(33))`, surviving a
  validated nine-glyph trim (COMMTRIM1761: 9/12 failed squares retained; a surviving square gives
  `F(G(66)) = 54`, `G(F(66)) = 10`), and fact 71's standing instruction: for lanes 1–2 keep
  noncommuting moves as the default.
- **Cycle type is already an invariant in the record's own algebra.** RELABELJOIN: for unequal next
  letters `Δ_next = U_a^{-1} Δ U_b`, "consequently the cycle type of `M_old^{-1} M_new` is that of
  `U_b U_a^{-1}`". A cycle-type statement therefore has a footing inside the record's model, not only
  outside it.
- **The orbit argument already exists.** NONABELIAN1058 refutes candidate actions whose maximum orbit
  is 42 or 78 by an 81-label connected component. Any family whose single-map orbits are bounded well
  below 81 inherits that style of argument (Stage 2).

**Index conclusion.** The corner is *not* covered. Three of its four parts are untouched: no note
under `notes/` has read permutation polynomials, Dickson/Chebyshev cycle theory, orthomorphism counts,
or Carlitz rank. The two overlaps are real and narrow. (1) The record's AGL(1,83) work is exactly
Carlitz rank 0, and AFFINE17 (per-phase affine, 6,806 functions per phase) is the rank-0 encoder test.
(2) PROJECTIVE13 is exactly Carlitz rank ≤ 1 as a per-phase encoder — 387,942 functions per phase of
the form `u/(x−p)+v` or affine — and it died UNSAT on the eyes at cell 164 (band [151,170]) after
4/4 exact synthetic gates. So the two lowest rungs of this corner have been *tested as per-phase
encoders and rejected*; what has not been done is reading the algebra that says what those families
must look like, and testing the families as *per-window relabellings* with their naming-free
consequences. (3) EF1247-POWER already tried "partial cycle shape distinguishes affine/involution
moves" and came back UNPOWERED with zero primary nontrivial cycles, so any cycle-shape idea here must
work on fixed labels and open paths, not only on closed cycles.

## Stage 1 · Permutation polynomials: the criterion, and what degree costs at 83

The criterion. `f ∈ F_q[x]` is a permutation polynomial iff (i) `f` has exactly one root in `F_q`,
and (ii) for every `t` with `1 ≤ t ≤ q−2` and `t ≢ 0 (mod p)`, the reduction of `f(x)^t mod (x^q−x)`
has degree ≤ `q−2` (S2243-1, S2243-4, attributing Hermite and Dickson). The condition is an
*equivalence*, so it is a certificate in both directions; it is also the only general criterion.

The degree bound. For `q > 2` the reduced degree of a permutation polynomial is at most `q−2 = 81` at
`p = 83`, and every transposition attains it: a transposition is the *most expensive* relabelling in
this currency, not the cheapest (S2243-3). For orthomorphism polynomials the bound sharpens to
`q−3 = 80`, attained for every prime power outside `{2,3,5,8}` (S2243-3). The cost, as *arithmetic*: a reduced polynomial of degree
at most 81 carries up to 82 coefficients, `82·log2 83 = 522.8` bits (516.4 bits if the leading
coefficient is taken free), while naming one permutation of 83 points costs `log2(83!) = 413.9` bits. **A polynomial description is longer than the permutation it
describes** — the opposite of what "short algebraic rule" is supposed to buy.

Almost all permutation polynomials have maximal degree. Writing `f_σ` for the reduced polynomial of a
permutation `σ`, the count `N = #{σ : deg f_σ < q−2}` satisfies `|N − (q−1)!| ≤ sqrt(2e/π)·q^{q/2}`,
and `deg f_σ < q−2` iff `Σ_c c·σ(c) = 0` (S2243-6). So a low-degree rule is a measure-zero corner:
the degree axis cannot be a generic hidden rule, only a special one.

What low degree actually leaves at 83. Dickson's complete classification of permutation polynomials of
degree ≤ 5 over all finite fields (S2243-1) specialises as follows (*evaluation of the published table
at q = 83*, not a computation on the eyes):

| family | permutes at 83? | members at 83 |
| --- | --- | --- |
| `x` | yes, every `q` | 1 |
| `x^3` | yes, `q ≢ 1 mod 3` (83 ≡ 2) | 1 |
| `x^5` | yes, `q ≢ 1 mod 5` (83 ≡ 3) | 1 |
| `x^5 + a x^3 + 5^{-1}a^2 x` | yes, `q ≡ ±2 mod 5` (83 ≡ −2) | ≤ 82, one per `a ∈ F_83^*` |
| `x^3 − a x` | no (needs `3 | q`) | 0 |
| `x^4 ± 3x` | no (needs `q = 7`) | 0 |
| `x^5 − a x` | no (needs `5 | q`) | 0 |

So the *entire* degree-≤5 menu at 83 has at most **85 members**, describable in about
`log2 85 = 6.4` bits. That is the sharpest form of the degree axis: not "few parameters", but a
literal 85-element list.

Binomials and trinomials. Two non-existence results matter. Mollin–Small: if `q > k > j ≥ 1` and
`gcd(k−j, q−1) = 1`, then `a x^k + b x^j + c` permutes `F_q` iff `gcd(k, q−1) = 1` **and `b = 0`**
(S2243-4). At `q = 83` this says a genuine binomial needs `k − j` even, and — since `k` must be
coprime to 82, hence odd — both exponents odd. The degree-5 family above has `k = 5, j = 3`,
`k−j = 2`, consistent with the theorem rather than an exception to it. Niederreiter–Robinson: for
`k > 2` and `q ≥ (k²−4k+6)²` no `a x^k + b x` permutes. At 83 that threshold needs
`k²−4k+6 ≤ 9`, i.e. `k ≤ 6`, so **the asymptotic binomial exclusion is vacuous at 83** for every
`k ≥ 7`; only the exhaustive small-degree classification bites. This matters for method: at prime 83
one cannot import an asymptotic family exclusion.

The modern shape criterion. `x^r h(x^{(q−1)/d})` permutes `F_q` iff `gcd(r, (q−1)/d) = 1` and
`x^r h(x)^{(q−1)/d}` permutes the `d`-th roots of unity (Wan–Lidl, Wang, Zieve; S2243-4). At `q = 83`,
`d | 82`, so `d ∈ {1,2,41,82}` and the criterion only ever reduces to a subgroup of order ≤ 82. This
is the structural reason every "shape" family at 83 is small: the multiplicative group is `C_82` and
every construction factors through it.

## Stage 2 · The named short families, and which of them can fail to commute

Monomials. `x^d` permutes `F_q` iff `gcd(d, q−1) = 1` (S2243-1). At 83: `d` coprime to `82`, so
`φ(82) = 40` exponents. Two consequences follow by elementary arithmetic and are worth stating
because they are *naming-free*.

- The 40 maps close under composition (`x^d ∘ x^e = x^{de}`, exponents mod 82): they form a **cyclic
  group of order 40**, so **any two monomials commute**. No pair of noncommuting observed
  relabellings can both be monomials in one chart.
- Every nontrivial monomial fixes exactly `1 + gcd(d−1, 82) = 1 + 2 = 3` points: `0` and `±1`. (Since
  `d` is odd, `d−1` is even, and `82 = 2·41` forces `gcd(d−1,82) ∈ {2, 82}`; `82` only at `d = 1`.)
  So the fixed-point count is 3, against ~1 (`Poisson(1)`) for a random permutation.

Linearised polynomials. `L(x) = Σ a_s x^{p^s}` is `F_p`-linear, and the permuting ones form the
Betti–Mathieu group isomorphic to `GL(r, F_q)` (S2243-1, S2243-9). Over a **prime** field `r = 1`, so
a linearised polynomial is just `a x`: at 83 there are 82 of them, they form the multiplicative group
`C_82`, and again **every pair commutes** and every nontrivial one has cycle lengths dividing 82 with
one fixed point (`x = 0`).

Dickson polynomials. `D_n(x, α)` satisfies `D_n(u + α/u, α) = u^n + (α/u)^n`; it permutes `F_q` iff
`gcd(n, q^2−1) = 1`; `D_n(x,0) = x^n`; `D_n(2x,1) = 2T_n(x)` (Chebyshev); and the composition rule is
`D_{mn}(x,α) = D_m(D_n(x,α), α^n) = D_n(D_m(x,α), α^m)` (S2243-2, S2243-25). The last identity is the
whole story:

- With `α ∈ {0, ±1}` the family is **closed under composition**, hence abelian, and the published
  cycle theory only covers exactly those cases ("Dickson permutation polynomials are closed under
  composition if and only if `a = 0, 1, −1`", S2243-25 quoting Lidl–Mullen).
- With `α ∉ {0, ±1}` composition carries the parameter (`α^n`), so the family is **not** closed and
  two members need not commute. At `q = 83`, `gcd(n, 6888) = 1` (6888 = 2³·3·7·41) with `n` taken
  mod 84 gives 23 usable exponents and 82 nonzero `α`, i.e. **at most 1,886 parameter pairs**, about
  `log2 1886 = 10.9` bits — a 2-parameter family that is small, non-closed, and not obviously abelian.
- For the closed cases the cycle structure is known in closed form (S2243-25, S2243-10): `D_i(x,1)`
  has a cycle of length `j` iff some divisor `t` of `q−1` or `q+1` has `j` the least integer with
  `i^j ≡ ±1 (mod t)`, with an exact count `jM_j` by Möbius inversion, and the number of fixed points is
  `[(q+1,i+1)+(q−1,i+1)+(q+1,i−1)+(q−1,i−1)]/2 − ε`, `ε = 2` for odd `p` and odd `i`. At `q = 83`,
  `i = 3`: `[(84,4)+(82,4)+(84,2)+(82,2)]/2 − 2 = (4+2+2+2)/2 − 2 = 3`, which the hand check
  `x^3 − 3x = x ⇔ x(x^2−4) = 0 ⇔ x ∈ {0, ±2}` confirms.
- Characteristic-2 Dickson material (involutions, minimal fixed-point sets) does **not** transfer:
  `D_i(x,1) = D_i(x,−1)` in characteristic 2 and the published involution theorems are about `F_{2^n}`
  (S2243-26). Recorded so a later step does not import them.

What this stage decides. "Short algebraic description" and "noncommuting under one chart" can coexist
only outside the composition-closed families: monomials (C_40), linearised-over-`F_p` (C_82), affine
(after the record's exclusion) and Dickson with `α ∈ {0,±1}` are all abelian. The Dickson family with
generic `α` is the one algebraic family on this list that is *small* (≤ 1,886 maps, ~11 bits),
*non-closed* and *not obviously commutative* — which is exactly why the never-run row
`1163-DICKSON19` was worth running, and why its algebra should have been read first.

## Stage 3 · Complete mappings and orthomorphisms of the 83-point cyclic group

Definitions and the equivalence. A permutation `f` of an additive group `G` is a *complete mapping* if
`x ↦ x + f(x)` is also a permutation, and an *orthomorphism* if `x ↦ f(x) − x` is; each class is
carried to the other by a sign or a shift, and both are the same object as a transversal of the Cayley
table (S2243-11, S2243-18, S2243-24). **Control, stated plainly as the task asks:** this literature
is about Latin squares, sequencings, neoﬁelds and (rarely) cipher round functions — Bors–Wang discuss
orthomorphism round functions of GOST-like ciphers (S2243-20) — and *not* about substitution ciphers.
Only two things survive into a per-letter-move reading: the class is enormous, and a few cycle facts
are forced.

Existence. Hall–Paige: a finite group has a complete mapping iff its Sylow 2-subgroups are trivial or
non-cyclic; conjectured 1955, proved 2009 (S2243-12, S2243-16). `Z_83` has trivial Sylow 2, so the
class is non-empty; concretely the identity is one (`x + x = 2x` is a permutation in odd
characteristic) and every translation is one.

Size. The number of complete mappings of a group of order `n` is
`(e^{-1/2} + o(1))·|G^{ab}|·(n!)^2/n^n` (S2243-16). *Arithmetic at 83:*
`2·log2(83!) + log2 83 − 83·log2 83 − 0.5·log2 e ≈ 2^304.3`, against `83! ≈ 2^413.9` — a fraction
`≈ 2^{-109.6}` of all permutations. The general upper bound `T(n) ≤ c^{n}√n·n!` with `c ≈ 0.6135`
(S2243-19) gives `≤ 2^368`, so the class sits four to five orders of magnitude (in bits) below the
full symmetric group but is still astronomically larger than any algebraic family above.

Exact counts and congruences at small `n`, and what they force at 83. `z_n`, the number of
transversals of the addition table of `Z_n`, is known exactly for `n ≤ 23` (`z_5 = 15`, `z_7 = 133`,
`z_11 = 37 851`, `z_23 = 452 794 797 220 965`); `|G|` divides `z_n`; for abelian `G` of order `n`,
`z_n ≡ n (mod 2)`; and `3 | z_n` when `n ≢ 1 (mod 3)` (S2243-18, S2243-19). At 83 that gives
`249 | z_83` and `z_83` odd. These are the only exact handles on the class size at 83.

Forced cycle facts, and the parity question answered.

- **No 2-cycles.** If `x` lies on a 2-cycle then `f̃(x) = x + f(x) = f(f(x)) + f(x) = f̃(f(x))`,
  contradicting injectivity of `f̃` (S2243-20, stated for characteristic 2 but the argument is
  additive and general). So a complete mapping never contains a transposition.
- **Both parities exist.** Groups of odd order > 3 have even *and* odd complete mappings (property
  (P), S2243-20); and at prime order > 3 the class generates `Sym(F_q)` — `P_comp(F_q) = P_orth(F_q) =
  Sym(F_q)` for `q ∉ {2,3,4,5,8}` (S2243-20). Parity therefore carries **no** information about this
  class, and no proper subgroup contains it.
- **Long cycles exist.** `K` has a complete mapping that is a single `|K|`-cycle when `p > 2`
  (S2243-22); at 83 that is a full 83-cycle, which is even.

The short-description subfamilies inside the class, at 83.

| subfamily | count at 83 | forced shape |
| --- | --- | --- |
| linear `θ(x) = λx`, `λ ∉ {0,1}` | `∏_{p|n} p^{a−1}(p−2) = 81` | `0` fixed, cycles of length `ord(λ) | 82` |
| quadratic (cyclotomic of index 2) | `(q−1−k)(q−1−2k)/k² = 80·78/4 = 1 560` | `θ(x) = a_0x` on squares, `a_1x` on non-squares: **every nontrivial cycle has length 41**, at most 3 fixed points |
| cyclotomic indices available | `k ∈ {1,2,41,82}` | index 41 exists (Theorem 3); index 82 is "non-cyclotomic" |
| degree ≤ q−3 | all have reduced degree ≤ 80 | attains 80 for `q ∉ {2,3,5,8}` |

The quadratic row is the sharpest naming-free fingerprint in this whole note: a cyclotomic
orthomorphism of index 2 at 83 is multiplication by `a_0` on the 41-element square subgroup and by
`a_1` on its coset, and a coset of a group of order 41 has orbits of length `ord(a_i) | 41`, i.e. 1 or
41. So its cycle type is `1^k 41^m` with `k + 41m = 83`, `0 ≤ k ≤ 3`.

Finally, the class is *special* in a measurable sense: distinct orthomorphisms are at Hamming
distance ≥ 3, distance 3 is attained for `q ∉ {2,5,8}` (S2243-3), and asymptotically almost all
orthomorphisms are **irregular**, i.e. not cyclotomic after any translation (S2243-3). Structured
orthomorphisms are the exception, not the rule.

## Stage 4 · Carlitz rank: the published "short description that need not commute"

The theorem and the definition. For `q > 2`, the permutations of `F_q` are generated by the inversion
`x ↦ x^{q−2}` and the affine maps `x ↦ ax+b` (Carlitz 1953, reproved by Zieve; S2243-9, S2243-10,
S2243-13). Writing a permutation as
`P_n = (…((a_0x+a_1)^{q−2} + a_2)^{q−2} … + a_n)^{q−2} + a_{n+1}`, the **Carlitz rank** is the least
`n`. Two facts anchor it. `Crk(f) = 0` **iff `f` is affine** (S2243-9) — so rank 0 is precisely the
record's AGL(1,83) class. And rank 1 means `f(x) = (a_0x+a_1)^{q−2} + a_2`, i.e. one pole, i.e. the
fractional-linear shape of PROJECTIVE13.

The combinatorial model. On `P^1(F_q)`, a permutation of rank `k` equals
`ν ∘ (b_1,∞) ∘ … ∘ (b_k,∞)` with `ν` fractional-linear, where `(b,∞)` is the transposition of the
projective line; the algebraic and combinatorial representations are in explicit bijection, and
`(0,∞) = x^{-1} ∘ x^{q−2}` (S2243-10). So a rank-`k` permutation is *a Möbius map plus `k`
transpositions of the projective line* — the closest published object to "a relabelling with a short
description that need not commute", since PGL(2,83) is non-abelian.

Rank from cycle structure (naming-free input). If `f = μ∘σ` where `σ` moves `s` points of `F_q` and
has `t` nontrivial orbits, then `Crk(f) ≤ s+t` (or `s+t−1` if `σ(∞) = ∞`), with equality when
`q ≥ n+s+2` (S2243-10, Theorem 11). A random permutation of 83 points has `s ≈ 82`, `t ≈ log 83 ≈ 4.4`,
so a "generic" rank is around 85 — the equality condition fails but the upper bound still says the
generic permutation is far from Möbius.

The two axes are opposite. `Crk(f) ≥ q−1−deg(f)` for `deg > 1` (Aksoy et al., S2243-9) and
`Crk(f) > q/(w(f)+2)` for the weight `w` (Gómez-Pérez–Ostafe–Topuzoğlu, S2243-14). At 83: `x^3` has
degree 3 and rank ≥ **79**; a rank-1 map has weight 81 or 82 (`ω ∈ {1,2,q−q/p,q−q/p−1}`, S2243-14);
a rank-2 map has weight ≥ `q − q/p − sqrt(3p/2−39/16) + 1/4 ≈ 72` (S2243-14). **Low degree and low
Carlitz rank are mutually exclusive**, and both descriptions are long in *polynomial* terms (516 and
~500 bits) even when the *compositional* description is 3 or 4 parameters. This is the single most
useful conceptual correction to the record's "description length" reasoning: the polynomial always
looks dense; what can be short is the composition.

Low rank is nearly Möbius. If `Crk(f) = r` then there are `α,β,γ,δ` with `f(x) = (αx+β)/(γx+δ)` for
**at least `q − r`** values of `x` (S2243-9, Lemma 2); the `n`-th convergent of the Carlitz chain is an
explicit fractional-linear approximation agreeing off at most `n` poles (S2243-11). The value set of
`f + x` is bounded by `⌊(q−n)/2⌋ ≤ |V_{f+x}| ≤ n + ⌈(q+1)/2⌉`, with exact formulas at `n = 1` and
`n = 2`: at 83 and `n = 1`, `|V_{f+x}| = 42 ± 1` (S2243-11). Since a complete mapping needs
`|V_{f+x}| = q`, **no rank-1 map at 83 is a complete mapping**.

The dichotomy that binds Stages 3 and 4. A complete mapping of `F_q` has either linearity
`L(f) ≥ ⌊(q+5)/2⌋ = 44` (agreeing with a single affine map on ≥ 44 points) **or** Carlitz rank
`≥ ⌊q/2⌋ = 41` (S2243-11, Theorem 1). So at 83: *no per-letter move can be both an orthomorphism and a
short-Carlitz description* unless it is at least half-affine. That is a hard published constraint on
any "simple rule + orthomorphism" story.

Two further boundary facts. The additive-index axis **collapses** at prime `q`: a linearised
polynomial over `F_p` is a scalar, so `AddInd(f) ∈ {1, p}`, i.e. it distinguishes only affine from
non-affine; and indeed `AddInd(f) = q` for every rank-1 permutation with `q > 4`, and
`AddInd(f) ≥ min{q/r, (q−2r)/2}` in general (S2243-9). And the generator pair alone is *even*:
`⟨x+1, x^{q−2}⟩ = S_p` if `p ≡ 1 mod 4` and `= A_p` if `p ≡ 3 mod 4` (S2243-13), so at 83 the two
Carlitz generators generate exactly `A_83` — the same group the record's AFFINEREP1282 conditional
requires `G` to contain.

## Stage 5 · Synthesis: what each description predicts, and what the record already excludes

| description | size at 83 (bits) | fixed points | cycle shape | commutes? | record status |
| --- | --- | --- | --- | --- | --- |
| degree ≤ 5 polynomial | ≤ 85 (6.4) | 3 for the monomials; computable per family | for `x^5+ax^3+a^2x/5`: to be computed | as polynomials: no reason | untested as a per-window rule |
| monomial `x^d` | 40 (5.3) | exactly 3 | lengths divide `ord_82(d) ≤ 40` | **always** | not tested |
| linearised over `F_p` | 82 (6.4) | 1 (`x=0`) | lengths divide 82 | **always** | not tested |
| affine (rank 0) | 6 806 (12.7) | 0 or 1 | `ord(a)`-cycles + one point at the pole | no | **tested** (AFFINE17) and excluded per phase; branch-conditionally excluded by AFFINEREP1282 |
| Dickson, `α ∈ {0,±1}` | ≤ 3·23 = 69 (6.1) | closed formula | closed formula | yes (closed under composition) | not tested |
| Dickson, generic `α` | ≤ 23·82 = 1 886 (10.9) | closed formula only for `α ∈ {0,±1}` | unknown in the literature | **not closed** | planned only (`1163-DICKSON19`, UNRUN) |
| rank ≤ 1 (Möbius + 1 pole) | ≤ 47 451 432 (25.5) | ≤ 3 on 83 points | one adjusted point plus cycles of one length | no (PGL non-abelian) | **tested as PROJECTIVE13** per phase, UNSAT at cell 164 |
| rank ≤ 2 | ≲ 83²·\|PGL(2,83)\| ≈ 2^31.9 | ≤ 5 | two adjusted points | no | not tested |
| complete mapping | ≈ 2^304 | no 2-cycles; both parities; an 83-cycle exists | only rejection rules published | no (generates `Sym`) | not tested |
| quadratic orthomorphism | 1 560 (10.6) | ≤ 3 | **all nontrivial cycles length 41** | no reason | planned only (`1163-COSET17`, UNRUN) |

Three consequences for the record's argument.

1. **The abelian families cannot carry the record's certificate.** Fact 34's `65 ≠ 77` requires two
   maps that fail to commute. Monomials, linearised maps and composition-closed Dickson maps all
   commute pairwise, so if both sides of any failed square came from one of those families in one
   chart, the square could not fail. This is a cleaner exclusion than another menu: it is a group
   fact, and it does not need a naming.
2. **The rank ladder is already climbed one rung.** Rank 0 = AFFINE17 (excluded per phase), rank 1 =
   PROJECTIVE13 (excluded per phase), both with 4/4 exact synthetic gates. Extrapolating "the next
   rung will also fail" is *not* licensed: rank 2 costs ~38 bits instead of 25.5 and its convergent
   has two poles, so it is a genuinely different object; but the fact that the two lowest rungs died
   at cells 134 and 164 inside conditioned bands is a real prior against the whole ladder.
3. **The naming-free content is thin but real.** Cycle type, fixed-point count, parity, order and the
   "number of moved points plus nontrivial orbits" all survive an arbitrary relabelling; degree,
   weight, linearity, value-set size and Carlitz rank do not. The record's own `Δ_next = U_a^{-1}ΔU_b`
   identity is what licenses the first list.

## Continuation · second sitting (04:05–05:2x UTC)

The first sitting stopped with the item list at its 25-item cap and four named gaps still open: the
"one survey of orthomorphism graphs" that Stage 3 asks for, the existence-by-degree side of Stage 1,
the cycle theory of the named families, and the applied question of what a short algebraic rule costs
in *description* terms. This sitting read fifteen further documents (S2243-34…S2243-48), all new, and changed five things
(the fifth, added late, is a whole axis rather than a fact: the *two-variable* reading of Stage 5b).

1. **The orthomorphism graph of `Z_83` is now pinned.** The published bounds are
   `p−2 ≤ ω(G) ≤ n−2` for `n = |G|` and `p` the smallest prime divisor of `n` (S2243-34, Thm 24), so at
   `n = 83` both ends are 81: `ω(Orth(Z_83)) = 81`, attained by the 81 scalar maps. The only *complete
   set* inside `P(Z_83)` is those scalars, and whether a second complete set exists is Evans's
   **Problem 5**, open since 1992 — a positive answer would produce a non-Desarguesian projective plane
   of order 83 (Evans–McFarland 1984). That is the sharpest statement available about "the letter
   selects a maximally orthogonal move".
2. **The binomial corner at 83 is one shape.** Masuda–Zieve prove that `x^m + a x^n` over `F_p` needs
   `gcd(m−n, p−1) > √p − 1` (S2243-36); at 83 that is `gcd > 8.11`, i.e. `m − n ∈ {41, 82}`. Because
   `x^41` is the Legendre character on `F_83^*`, **every permutation binomial over `F_83` is a
   two-branch monomial** — `(a+1)x^n` on squares and `(a−1)x^n` on non-squares — which is exactly the
   index-2 cyclotomic shape that F2243-16 already found inside the orthomorphisms. The same paper's
   Turnwald-type bound (Thm 1.2) additionally makes the degree-≤6 binomial corner *empty* at 83.
3. **The only non-abelian short family carries a forced fixed label.** Every permuting Dickson
   polynomial over `F_83` has odd `n`, and `D_n(0,α) = 0` for odd `n` because every term of
   `D_n(x,α)` has `x` to an odd power. So the generic-`α` Dickson family, which F2243-8 left as the one
   survivor, has a *common fixed point* across all its members. Products of such maps fix it too, so
   all eighteen window relabellings would share a fixed label. This is a naming-free test the record
   can run on the maps it already certifies (I2243-7).
4. **Two exotic families collapse at the prime field.** At `p ≡ 11 (mod 12)` the reversed-Dickson
   permutation family is conjecturally four exponents, and all four are proved to be *linear* maps
   `ax + 1` with one fixed point each (S2243-37); a trace family `x^t + γ Tr_(q^n/q)(x^k)` needs
   `gcd(t, q^n−1) = 1` and at `n = 1` is a binomial (S2243-39), so it lands back in item 2. The theme
   of F2243-7 (linearised ⇒ scalar) is therefore general: at a prime field the published exotic
   families mostly *are* the small families.

The cycle theory arrived late and is the most useful part: the thesis behind S2243-25's theorems
(S2243-38) gives the exact cycle structure of rank-1 maps, and at 83 that list has only **thirteen
possible cycle types** — a finite fingerprint for the whole 387,942-map PROJECTIVE13 family. It also
supplies the first *published* rank-2 construction of a full 83-cycle. One tempting inference from the
same source is refuted below and must not be built on.

## Stage 1b · The degree spectrum at 83, and the binomial corner closed

**Degrees that cannot occur.** Lidl–Niederreiter Cor. 7.5, restated with proof in S2243-42: over `F_q`
there is **no** permutation polynomial of degree `d` with `d > 1` and `d | q−1`. At `q = 83` the
divisors of 82 above 1 are 2, 41, 82, and 82 exceeds the reduced-degree cap 81, so

> no permutation polynomial of `F_83` has degree 2 or degree 41.

Degree 41 is `(q−1)/2`: the character exponent is exactly the one degree that cannot be a permutation
polynomial. Combined with F2243-3 (Dickson's complete list for `d ≤ 5`, which at 83 leaves only `x`,
`x³`, `x⁵` and the one-parameter `x⁵ + ax³ + a²x/5`) the attainable degrees up to 5 at 83 are exactly
`{1, 3, 5}`. Degrees 4 and 8 are not excluded by the divisor rule; they are excluded by their own
classifications, and the degree-6 (odd `q`) and degree-7/8 lists exist but were not opened here.

**The two-term corner, exactly.** Three results now compose.

- Mollin–Small (F2243-4): if `q > k > j ≥ 1` and `gcd(k−j, q−1) = 1` then `a x^k + b x^j + c` permutes
  iff `gcd(k, q−1) = 1` and `b = 0` — a genuine binomial needs `k − j` even at 83.
- Turnwald's bound as stated by Masuda–Zieve (S2243-36, Thm 1.2): if `x^m + a x^n` permutes the prime
  field `F_p` with `m > n > 0` then `p−1 ≤ (m−1)·max(n, gcd(m−n, p−1))`. At 83 with `m ≤ 6` we have
  `n ≤ 5`, `m−n ≤ 5`, and the only divisors of 82 not exceeding 5 are 1 and 2; hence the right side is
  at most `5·5 = 25 < 82`, a contradiction. **No binomial of degree ≤ 6 permutes `F_83`.**
- Masuda–Zieve's main theorem: `gcd(m−n, p−1) > √p − 1`. At 83, `√83 − 1 = 8.1104`, and the divisors
  of 82 above that are 41 and 82, so **`m ≡ n (mod 41)` for every permutation binomial over `F_83`**.
  Writing `m = n + 41` gives `x^n(x^{41} + a)`, and since `x^{41} = χ(x)` on `F_83^*` this is
  `(a+1)x^n` on the 41 squares and `(a−1)x^n` on the 41 non-squares, with `0 ↦ 0`.

So the whole binomial corner at 83 is one shape: a *two-branch monomial* selected by the Legendre
character. It is not empty — Carlitz proved (quoted in S2243-36) that `x(x^{(q−1)/2} + a)` permutes `F_q`
for some `a` whenever `q ≥ 7`, so `x^{42} + ax` is a permutation of `F_83` for suitable `a`. The shape
also fixes a common arrow: `f(0) = 0` for every zero-constant-term polynomial, so every monomial,
binomial and Dickson move fixes the label 0 — see item F2243-8 and I2243-7.

*Arithmetic, not measurement:* Masuda–Zieve's existence threshold is
`gcd(m−n,82) > 2·83·log log 83/log 83 = 55.82`, which only the degenerate `m ≡ n (mod 82)` case meets;
the genuine two-branch existence comes from Carlitz's classical result, not from their asymptotic.

## Stage 2b · Two families that collapse at the prime field

**Reversed Dickson polynomials.** The reversed-Dickson family (S2243-37) is a *new* named family here,
and it is the one family whose published fixed-point counts are not "1 or 3 at 0". Over `F_p` the
permuting members are conjectured (Conjecture 3.2) to be exactly `n ∈ {2, 2p, 3, 3p, p+1, p+2, 2p+1}`
cut down by `p mod 12`. At `p = 83 ≡ 11 (mod 12)` the list is `{2, 166, 3, 249}`, and Props. 3.4–3.5
prove that each of these four is a **linear polynomial `ax + 1` with `a ∉ {0,1}`**, hence has exactly
one fixed point. So at 83 the reversed-Dickson family contributes nothing outside the affine class the
record already tests, and its "common image" structure — `R_n(0) = 1` for every member — is a property
of the family at *every* prime, not just at 83.

**Trace families.** Gerike–Kyureghyan (S2243-39) prove that `x^t + Tr_(q^n/q)(x^k)` can only be
bijective if `gcd(t, q^n−1) = 1`, and their subject is cycle structure *on lines* `α + γF_q`. At
`n = 1` the trace is the identity and the family is the binomial `x^t + x^k`; the whole extension-field
machinery (linear translators, `X + γTr(X^k)`) therefore contributes nothing new at a prime field:
item F2243-4 has already classified what a binomial can be at 83. This is the third instance of the
same collapse — linearised polynomials become scalars (F2243-7), trace families become binomials,
reversed Dickson becomes affine — and it is the reason the "short algebraic rule" menu at 83 is so
much shorter than the published literature looks.

**Monomial cycles, and the opposite extreme.** From S2243-38 §1.2 (quoting Ahmad and Lidl–Mullen): a
monomial `x^n` that permutes `F_q` has a cycle of length `m` iff some divisor `t` of `q−1` has
`ord_t(n) = m`, with `m N_m = gcd(q−1, n^m − 1) − Σ_{i|m, i<m} i N_i`. At `q = 83` the only possible
orders `ord(x)` are 1, 2, 41, 82, so every cycle length of a monomial divides `ord_t(n)` for
`t ∈ {2, 41, 82}` — in particular **a monomial never has a cycle longer than 40 and is never an
83-cycle**, whereas the index-2 cyclotomic orthomorphism has *all* its nontrivial cycles of length 41,
and a translation is a single 83-cycle (same source, §1.2(1): for `a = 1, b ≠ 0` the map `ax+b` has
`p^{r−1}` cycles of length `p`, i.e. one 83-cycle at `q = 83`). Maximum cycle length is therefore a
three-way discriminator at 83: `≤ 40` monomial, exactly 41 index-2-cyclotomic, 83 translation or
Singer-type Möbius.

## Stage 3b · Orthomorphism graphs: the bound is attained at 83, and the next question is open

Definitions in the graph language (S2243-35 §1, S2243-34 §1). For a group `G`, `θ` is an
orthomorphism if `x ↦ x^{-1}θ(x)` is a bijection; `θ ⊥ φ` ("orthogonal") if `x ↦ θ(x)^{-1}φ(x)` is a
bijection; `Orth(G)` has the *normalized* orthomorphisms (`θ(1) = 1`) as vertices and `⊥` as adjacency.
An `r`-clique gives `r+1` MOLS, so `ω(G) + 1 ≤ N(|G|) ≤ |G| − 1`.

Bounds. Theorem 24 of S2243-34: for `|G| = n > 1` and `p` the smallest prime divisor of `n`,
`p − 2 ≤ ω(G) ≤ n − 2`. At `n = 83` both ends coincide:

> `ω(Orth(Z_83)) = 81`, and the 81 scalar orthomorphisms `x ↦ ax` (`a = 2,…,82`) are a maximum clique.

Uniqueness. Inside `P(G)` — the subgraph of the maps `x ↦ rx` — the complete set at `Z_p` is *only*
`{τ_2, …, τ_{p−1}}` (S2243-34, after Thm 1); `τ_r ⊥ τ_s` iff `gcd(n, r−s) = 1`, which at prime `n` is
automatic. Whether `Orth(Z_p)` contains a *second* complete set is **Problem 5** of that survey, and
Evans–McFarland (1984, quoted there) showed a second one would give a non-Desarguesian projective plane
of order `p`. The prime-power conjecture (`ω(G) = |G| − 2 ⟹ |G|` a prime power) is the corresponding
statement for all groups; `ω(G) = |G|−2` is known only for elementary abelian groups (Thm 25), of which
`Z_83` is one. Bruck–Ryser gives no constraint at 83 (`83 ≡ 3 mod 4`).

What this buys the record. If a design says "the letter indexes a family of *pairwise orthogonal*
moves", then at 83 the family is capped at 81 members and the only complete set anyone can write down
is the abelian one — which cannot produce the noncommuting pair of fact 34. Escaping that requires
exactly the object of Problem 5. If instead the design only needs the letter to be *recoverable* from
the card, the condition is weaker (no two letters may give the same card at the same position, i.e.
`θ_a^{-1}θ_b` fixed-point-free), and that is a Latin-square/1-factorization condition with no
algebraic content — it is satisfied by essentially any generic family. The two readings must not be
conflated; only the first has a published bound, and it is the one that fails.

**The "one polynomial, many permutations" design, and why it collapses at a prime field.** The
permutation-polynomial literature has a direct version of the same question: call `f` complete to
*level k* when `f, f+x, …, f+kx` are all permutations (S2243-44, Definition 1). Because
`θ_j = f + jx` satisfies `θ_j − θ_i = (j−i)x`, a level-`k` polynomial gives `k` **pairwise orthogonal
orthomorphisms** at once: the two literatures are describing the same object, and a level-`(p−2)`
polynomial at `p = 83` would be an 81-clique of `Orth(Z_83)` — that is, a second complete set, that is,
Evans's Problem 5, that is, a non-Desarguesian projective plane of order 83.

The published claim (S2243-44, Theorem B) is that *every* field of characteristic ≥ 3 contains a
**non-linear** level-`(p−2)` complete permutation polynomial. Its construction is
`f_c^+(x) = x + c Σ_{j=1}^{m} x^{j(q−1)}` with `m = q + q² + … + q^{n−1}` over `F_(q^n)`, and the
proof of level-completeness is the identity `kx + f_c^+(x) = (k+1)·f_{c/(k+1)}^+(x)` — a *scaling*
identity, not a lattice of independent maps. At `n = 1` (the prime field) `m = 0` and the whole
construction is `f = x`, so at 83 it yields only the linear complete set.

*Audit, and it matters.* As formalised in the paper's own Definition 1, the claim fails at the smallest
cases. Enumerating all `5^5` functions `F_5 → F_5` (every function is a polynomial there) with
`f, f+x, f+2x, f+3x` all permutations gives exactly **five** solutions, and all five are affine; the
same enumeration at `q = 7` with `f, f+x, …, f+5x` gives exactly **seven**, all affine. That is forced:
one more, non-affine, would be a second complete set of orthomorphisms of `Z_p`, hence a
non-Desarguesian projective plane of order `p`, and none exists for 5 or 7. So the literal Theorem B is
false at `q = 5` and `q = 7`, and the correct statement at a prime field is the one the record needs:
**level-`(p−2)` completeness at `p` forces the function to be affine or produces the open object of
Problem 5.** This is the "control" the brief asks for in Stage 3, kept because it converts a claimed
construction into a constraint; the exact scripts and outputs are in the receipts. It is arithmetic on
the papers' own definitions, not a measurement of anything.

The same bridge appears from the other side: Zieve's construction of complete sets of MOLS from
permutation polynomials (S2243-45) works by the subfield/shape lemma `x^r h(x^{(q−1)/s})`, i.e. through
`C_82` at 83 (F2243-5) — again an extension-field mechanism, and at prime order the complete set it
produces is the field (Desarguesian) one.

## Stage 4b · Rank-1 and rank-2 cycle types at 83, and one inference that must not be made

The cycle structure of the one-pole family. S2243-38 Theorem 2.1.1 gives the cycle type of the
fractional-linear `F` a rank-1 map is built from, in three cases, and the account is exact. At
`q = 83`:

| case | condition | cycle type on 83 points |
| --- | --- | --- |
| `f` irreducible, `k = (q+1)/t`, `1 ≤ t < 42` | `t | 84` | `[(t−1)×(84/t), 1×(84/t − 1)]`; `t = 1` gives the 83-cycle; `t = 2` gives `42 + 41` |
| `f` split, `k = (q−1)/t` | `t | 82` | `[(t−1)×(82/t), 1×(82/t − 1), 2×1]`; `t = 2` gives `41 + 40 + 1 + 1` |
| `f` a double root | — | `[1×82, 1×1]` |

Since the divisors of 84 below 42 are 1, 2, 3, 4, 6, 7, 12, 14, 21, 28 and those of 82 are 1, 2, 41,
**the entire 387,942-map rank-1 family at 83 realises exactly thirteen cycle types**: `83`; `42+41`;
`28+28+27`; `21+21+21+20`; `14×5 + 13`; `12×6 + 11`; `7×11 + 6`; `6×13 + 5`; `4×20 + 3`;
`3×27 + 2`; `82+1`; `40×2 + 1 + 1 + 1`; and `2×40 + 1 + 1` (the last two are the `t = 41`, `t = 2`
split cases). A window relabelling whose cycle type is not on that list cannot be rank 1, and the check
needs no naming.

Rank 2. Corollary 2.3.9 of the same source: `P_2` is a full cycle iff either (i) the two-pole
characteristic polynomial is irreducible with `ord(α/β) = (q+1)/2` and one further condition on
`γ_0 = (β−1)/(α−1)`, or (ii) **`F_q` is a prime field and `f(x) = (x−1)²`**, in which case

> `P_2(x) = ((x + a_1)^{q−2} + a_2)^{q−2} − a_1` is a single `q`-cycle, for arbitrary `a_1 ∈ F_q`,
> `a_2 ∈ F_q^*`.

At 83 that is `83·82 = 6,806` explicit full-cycle rank-2 maps (the same number as `|AGL(1,83)|`, by
coincidence of `q(q−1)`). So the rank-2 rung is *not* merely "rank 1 with two poles": it contains
full 83-cycles, which no monomial can be (Stage 2b) and which only translations and Singer-type Möbius
elements reach among the smaller families. If any relabelling the record certifies is a single
83-cycle, monomial rules and Dickson rules are dead for it and rank 2 is alive.

**How much the thirteen types actually buy.** Very little, and the arithmetic should be recorded before
anyone builds on it. The number of permutations of 83 with cycle type `(m_k)` is
`83!/(∏ k^{m_k} m_k!)`, so the probability is `1/(∏ k^{m_k} m_k!)`. Summing over the thirteen types
above: the full cycle contributes `1/83 = 0.0120`, the type `82+1` another `1/82 = 0.0122`, `42+41`
`1/(42·41) = 0.00058`, `41+40+1+1` `0.00061`, and the `t = 1` split case — **81 fixed points and one
2-cycle** — contributes `1/2`. The total is `≈ 0.525`. In other words *more than half of all
permutations of 83 already have a rank-1 cycle type*, so the type list cannot refute a rank-1 reading
of a generic-looking move. What remains informative is only the shape: a rank-1 map at 83 has no cycle
of length `k` unless `k` divides 84 with `84/k < 42`, or `k` divides 82, or `k = 83`; a move with three
17-cycles, or with a 39-cycle, is definitely not rank 1. That is a real but narrow filter.

**The projective-line ladder, which is published and rigid.** A different and much sharper version of
the same question has a complete answer for degrees ≤ 4 (S2243-43, quoting Ferraguti–Micheli and Hou).
For a rational function of degree `d` permuting `P^1(F_q)`: degree 1 is always a permutation; **degree 2
is a permutation if and only if `q` is even and the function is equivalent to `X²`** — so at 83 there is
none; degree 3 at `q ≡ 2 (mod 3)` (83 qualifies) is only `X³`; and degree 4 over odd `q` is exactly
`(X⁴ − 2αX² − 8βX + α²)/(X³ + αX + β)` with `X³ + αX + β` irreducible. *Arithmetic:* the number of
such `(α,β)` is the number of translation classes of monic irreducible cubics,
`(q² − 1)/3 = 2,296` at 83. So the `d`-pole ladder on the projective line is: 6,972 degree-1 maps, zero
degree-2 maps, one degree-3 class, 2,296 degree-4 classes. This is the structural reason rank 2 is
interesting: a two-pole map cannot permute `P^1(F_83)` at all, so its being a permutation of `F_83` is
entirely due to the patched pole values — exactly what Cor. 2.3.9's `(x−1)²` case exploits.

**The inference that must not be made.** Reading the transposition model (`P_k` = a Möbius map with `k`
point-values reassigned) it is tempting to conclude "a rank-`k` map has at most `k+2` cycles". That is
**false**: Carlitz's own rank-3 formula represents a transposition `(0 a)`, which has 82 cycles. The
composition in the combinatorial model is not a composition of permutations of `F_q` in the sense the
cycle-count argument needs, and the "-1" bookkeeping is about poles, not images. Anything downstream
must use the published `s + t` *upper* bound on rank (F2243-19/20) or the explicit rank-1 table above —
never a lower bound on rank read off a cycle count.

## Stage 5b · The two-variable reading: a per-letter rule is a Latin square

Everything in Stages 1–4 varies one variable: the label. But the record's object is a *family* — a
letter selects a move — so the natural algebraic description has two variables, and that object is
published under a different name. Every Latin square of prime-power order `q` is uniquely described by
a **local permutation polynomial** (LPP) `g ∈ F_q[x,y]`: a bivariate polynomial such that `g(a, ·)` and
`g(·, b)` are permutations for every `a, b` (S2243-46). If the plaintext letters are identified with
elements of `F_83` (any naming does this), then the per-letter rule `(letter a, label x) ↦ g(a,x)` *is*
an LPP, and a rule over a smaller alphabet is an LPP restricted to a set of rows.

Why this matters, in the same bits currency the earlier sittings used. An arbitrary LPP has bidegree at
most `(q−1, q−1)`, i.e. `q² = 6,889` coefficients, about 43,918 bits — longer than naming 83 arbitrary
moves (`83·413.9 = 34,354` bits). But *low bidegree* is dramatically cheaper: 4 coefficients (25.5 bits)
for bidegree `(1,1)`, 6 (38.3 bits) for `(2,1)`, 9 (57.4 bits) for `(2,2)`. Naming 27 arbitrary moves
costs `27·413.9 = 11,175` bits, so a bidegree-`(2,2)` LPP compresses the family by a factor of about
195. This is the first description in the whole corner that is *shorter* than the thing it describes
while nothing published forces the generated group to be small: for a single-variable family the
abelian-ness (or the forced fixed label) is a theorem, whereas for a bidegree-`(2,2)` LPP neither
property is forced — there is no published reason for `{g(a,·)}_a` to commute, and no reason for it to
share a fixed point. That is a statement about the *absence* of an obstruction, not a claim that the
group is large; it is precisely the difference that makes fact 34 unable to exclude this class, while
it excludes every family in Stages 1–2.

The third sitting adds the frame that makes this menu sharp, and one number the first two sittings had
only guessed at. **Frame.** A transitive group of degree 83 is one of exactly six groups — `C_83`,
`C_83⋊C_2`, `C_83⋊C_41`, `C_83⋊C_82`, `A_83`, `S_83` — because 83 is not a projective prime and the
three exceptional prime degrees are 11, 11 and 23 (Galois, Burnside, CFSG; Stage 6b). There is no
intermediate group at all: a per-letter rule that generates a transitive group either lives inside the
6,806 affine maps or generates essentially all of `Sym(83)`. **Number.** The degree ladder is now
closed at degree 6 (no degree-6 permutation polynomial exists at 83, so the whole menu of degree ≤ 6 is
85 maps), and that closure answers the orthomorphism question in the polynomial currency: *every*
complete mapping of `F_83` whose polynomial has degree ≤ 6 is affine, while degree 42 already carries a
non-affine example (`x^{42}+bx`, published for all odd `q ≥ 13`) — so the non-affine orthomorphism
degree floor at 83 lies in `[9, 42]` (Stage 6a).

What is published about the class. (i) The set of coefficient vectors of LPPs is an explicit algebraic
set, and `N_q(d)`, the number of LPPs of degree `d`, is tabulated for all `q ≤ 13` (S2243-46) — nothing
at 83, so the count would have to be derived. (ii) The LPP `x + y` is the cyclic-group Latin square,
i.e. **exactly the record's "advance the deck by the letter" model**; its isotopism class is called
*isolinear*, and the authors note that any LPP that is not isolinear is a solution of an open problem of
Lee and Ko. (iii) The quasigroup translations of complete mapping and orthomorphism are given, and
`a·x` is a complete mapping of the quasigroup of `f` iff a certain Hadamard product is again an LPP.
(iv) For `n` variables an LPP has degree at most `n(q−2)`, so 162 at `q = 83` in two variables.

The honest caveat. Low bidegree is not the same as "simple to run": a bidegree-`(2,2)` rule is
`g(a,x) = c22 a²x² + c21 a²x + c12 ax² + c11 ax + c20 a² + c02 x² + c10 a + c01 x + c00`, and the
*permutation* conditions on the 9 coefficients are not classified at any `q` in the literature read
here. What is established is only the cost and the absence of the two structural objections that killed
the single-variable families.

## Stage 6 · Third sitting: the ladder closed through degree 8, and the group frame

The first two sittings stopped the degree axis at degree 5 and left the group question implicit ("do not
fit a small group"). This sitting reads the two places where both were actually settled in print: the
complete classification of permutation polynomials of degree ≤ 6 (S2243-49), and the classification of
transitive groups of prime degree (S2243-51…S2243-53). It also reads the construction side of complete
mappings (sequencings, terraces, harmonious sequences; S2243-50) and one further named family that
behaves differently from every family in Stage 2 (Rédei functions; S2243-55).

### 6a · The degree ladder closes at 8, and the orthomorphism degree floor is [9, 42]

Table A.1 of S2243-49 is the complete list of *normalised* permutation polynomials of degree ≤ 6 over all
finite fields (characteristic 2 excepted at degree 6, which is irrelevant at 83). Evaluating its
conditions at `q = 83` (*arithmetic on a published table*, not a computation on the eyes) leaves exactly
four entries:

| entry | condition | at 83 |
| --- | --- | --- |
| `x` | any `q` | 1 map |
| `x³` | `q ≢ 1 (mod 3)` | 83 ≡ 2 — yes, 1 map |
| `x⁵ + ax³ + 5⁻¹a²x`, `a` arbitrary | `q ≡ 2, 3 (mod 5)` | 83 ≡ 3 — yes, 83 maps (`a = 0` gives `x⁵`) |
| `x⁶ + …` | `q ∈ {9, 11, 27}` only | none |

So the degree-≤ 6 menu at 83 is `{x, x³} ∪ {x⁵+ax³+5⁻¹a²x}`, **85 maps**, and — the point this sitting
adds — **the degree-6 corner is empty**. That is not an asymptotic: the thesis proves that every
degree-6 permutation polynomial over an odd field has `q ≤ 27` (S2243-49 §3.2), which subsumes the
Carlitz–Wan statement `q > n⁴ ⟹ no degree-`n` PP when `gcd(n, q−1) > 1` (S2243-49 Thm 2.13; at `n = 6`
the bound `6⁴ = 1,296` is vacuous at 83, so only the classification bites). Degrees 2 and 41 remain
impossible by the divisor rule (F2243-2), and Fan's classifications close 7 and 8 as well: at degree 7 the
only entry is `D_7(x,a)` with `a = 0` (because `83² ≡ 1 (mod 7)` kills `a ≠ 0`), and degree 8 needs
`q ≤ 31`, so there is none. Hence at 83 the tests of degrees 2…8 are all settled and only degree 9 and
above remain open.

**The orthomorphism consequence, which is new to this note.** Ask which of those 85 maps is a complete
mapping, i.e. has `f + x` also a permutation. `2x` is; `x³ + x` is a binomial with `m − n = 2`, and the
binomial theorem F2243-4 says `m ≡ n (mod 41)` is needed, so it is not; and
`x⁵ + ax³ + (5⁻¹a² + 1)x` has the same `x³` coefficient as the family member `x⁵ + ax³ + 5⁻¹a²x` but a
different `x` coefficient, and the degree-5 entry above is the *only* degree-5 shape at 83, so it is a
permutation only if `1 = 0`. Hence:

> **every complete mapping of `F_83` whose polynomial has degree ≤ 6 is affine** (the 82·83 maps
> `x ↦ cx + d` with `c ∉ {0, −1}`).

The other side of the bracket is published and concrete: complete mapping polynomials of the shape
`x^{(q+1)/2} + bx` exist for every odd `q ≥ 13` (S2243-54, Thm 1.41, quoting the binomial classification),
and `x^{(q+1)/2} + ax` is a permutation iff `a² − 1` is a nonzero square (S2243-54, Thm 1.6). At 83 that
is `x^{42} + bx`, which is *affine on each Legendre branch*: `(b+1)x` on the 41 squares and `(b−1)x` on
the 41 non-squares (F2243-4). So the polynomial degree of a non-affine complete mapping at 83 lies in
`[9, 42]`: degree ≤ 6 is excluded by Table A.1, degree 7 by the Kousik–Basnet classification, degree 8 because no
degree-8 permutation polynomial exists at 83 at all, and degree 42 is attained. This is the polynomial
twin of F2243-22's rank statement, and it says the "orthomorphism move" is *not* dead — it is merely
confined either to degree ≥ 9 or to high Carlitz rank (≥ 41).

### 6b · The group frame: at degree 83 there is no intermediate group

Galois: a solvable transitive group of prime degree `p` is a subgroup of `AGL(1,p)` containing the
translations, one for each divisor `d` of `p−1` — at 83 that is `C_83 ⋊ C_d` for `d ∈ {1,2,41,82}`
(S2243-53 §1). Burnside: a transitive group of prime degree is either solvable (hence of that form) or
2-transitive (S2243-51 gives a four-line proof via Schur's proposition; S2243-52 Thm 1.1 is the textbook
statement). And the 2-transitive groups of prime degree are, by CFSG, `A_p`, `S_p`, the groups
`PSL_n(q) ≤ G ≤ PΓL_n(q)` whose natural degree `(qⁿ−1)/(q−1)` is the prime `p`, and `PSL₂(11)`, `M₁₁`,
`M₂₃` at degrees 11, 11, 23 (S2243-52 Def. 1.2 and remark; S2243-53 lists the three cases explicitly).

At `p = 83` the projective case is empty, and the arithmetic is one line each (*arithmetic, not
measurement*): `q + 1 = 83` needs `q = 82`, not a prime power; `q² + q + 1 = 83` has discriminant 329,
not a square; `q³ + q² + q + 1 = 83` gives 40 at `q = 3` and 85 at `q = 4`; and for `n ≥ 5`, `q = 2` gives
63 then 127. So:

> **the transitive groups of degree 83 are exactly `C_83`, `C_83⋊C_2`, `C_83⋊C_41`, `C_83⋊C_82 = AGL(1,83)`,
> `A_83` and `S_83`.**

Two consequences the record can use. (i) *No middle.* Any statement of the form "the moves generate some
group of intermediate size" is vacuous at 83: either the action is intransitive, or the group is one of
the four affine ones (order dividing 6,806), or it contains `A_83`. In particular the many "larger group"
phrases in the community record have only two possible referents at 83. (ii) *Consistency with the
record's own conditional.* AFFINEREP1282's surviving branch requires a group that is not affine; by the
trichotomy it must then contain `A_83` — i.e. it must be `A_83` or `S_83`, and the record's generator
fact `⟨x+1, x^{q−2}⟩ = A_83` at `p ≡ 3 (mod 4)` (F2243-18) is the *only* published way to get there from
a two-rule description. Conversely every short family in Stage 2 generates a group far too small to be
transitive, so a short-rule story *must* be intransitive — which is exactly what the 40 + 40 + 3 monomial
partition in I2243-13 makes checkable.

### 6c · Constructing complete mappings at 83: no sequencing, but a terrace and a harmonious sequence

The Stage 3 items describe the class; this adds how the literature builds members, and one sharp negative.
A group of order `n` is *sequenceable* if its elements can be ordered so that the partial products are
distinct; a sequencing gives a complete Latin square, and Gordon proved that a finite abelian group is
sequenceable **iff it is binary** — iff it has exactly one element of order 2 (S2243-50, Thms 1 and 3).
`Z_83` has none, so:

> `Z_83` is not sequenceable; there is no complete (row-and-column complete) Latin square obtained from a
> sequencing of `Z_83`, and no complete mapping of `Z_83` built the sequencing way.

What does exist at odd order: every abelian group of odd order is *terraced* (Bailey; S2243-50 Thm 30,
with the explicit terrace `(0, 1, n−1, 2, n−2, …)` in Thm 28), a terrace yields a *quasi*-complete square
(Thm 27), and every abelian group with trivial Sylow 2-subgroups — so `Z_83` — is *harmonious* (Thm 22),
and a harmonious sequence gives a complete mapping (hence a pair of orthogonal Latin squares). A
sequencing also yields only an *almost* transversal, i.e. a near-complete mapping (S2243-50 §1).

For a per-letter rule the content is a one-line refutation: if the letter selects a step in a terrace or a
harmonious sequence, the resulting per-letter maps are *translations* `x ↦ x + b_i` of `Z_83`, and
translations commute pairwise — so the record's failed square (fact 34) kills the whole
terrace/harmonious generative story without any naming, and the same argument kills the "isolinear"
`x + y` Latin square of F2243-10. The surviving constructional families are the linear and cyclotomic
orthomorphisms of F2243-15, the level-`k` polynomials of F2243-25, and the degree-42 binomials of 6a.

### 6d · Rédei functions: a one-parameter family whose cycles are all short

Stage 2's families are polynomials in `x`. One published family is not: with `a` a non-square and
`√a ∈ F_{q²}`, write `(x + √a)ⁿ = G_n(x,a) + H_n(x,a)√a`; then `R_n = G_n/H_n` is a rational function of
degree `n` over `F_q`, and it permutes `F_q` **iff `gcd(n, q+1) = 1`** (and, for `a` a square, iff
`gcd(n, q−1) = 1`) (S2243-55 §2.2). Its cycle structure is exact (S2243-55 Thms 3.13–3.15): `R_n` has a
cycle of length `j` iff some divisor `s` of `q+1` has `j = ord_s(n)`, and

`jN_j + Σ_{i|j, i<j} iN_i + 1 = gcd(n^j − 1, q+1)`,

so the number of fixed points is `gcd(n−1, q+1) − 1` (the `+1` counts `R_n(0) = 0`), and all cycles have
length `j` or 1 iff `n ≡ 1 (mod s)` or `j = ord_s(n)` for every `s | q+1`; `R_n` is an involution iff
`n² ≡ 1 (mod q+1)`.

At 83 (`q + 1 = 84 = 2²·3·7`, so `λ(84) = 6`): `R_n` permutes for the `φ(84) = 24` exponents coprime to
84 (41 choices of non-square `a`) or the `φ(82) = 40` coprime to 82 (41 choices of square `a`), i.e. at
most **2,624 maps, about 11.4 bits**, and

> every cycle of a Rédei move at 83 has length in `{1, 2, 3, 6}`, it fixes the label 0, and the family is
> a `C_24` (composition is `R_n ∘ R_m = R_{nm}`), hence **abelian**.

This is a fourth abelian family, and it is the one with the shortest cycles of all: a move that contains
a 17-cycle, a 39-cycle or a 41-cycle is not a Rédei function at any `n`. It is recorded because the
family is easy to miss (it is rational, not polynomial) and because its fingerprint is the opposite of
the index-2 cyclotomic orthomorphism's all-41-cycles (F2243-15): at 83, *maximum cycle length* separates
monomial (≤ 40), Rédei (≤ 6), index-2 cyclotomic (exactly 41), and translation (83).

## Continuation · fourth sitting (04:54–05:0x UTC)

The five sources the third sitting left unread were re-attempted and all five are closed (Hou's survey served an
HTML shell a fourth time; Niederreiter–Robinson 1984, Shallue–Wanless 2013, Evans's LNM 1535 and
Ferraguti–Micheli have no open body; Lidl–Mullen is still a text-less scan). This sitting therefore went to
references the earlier sittings *met* and never opened — the three published places where a "short description"
of a permutation is measured against a **second operation** rather than against degree — plus the prime-degree
generation theorem that turns one short cycle into `A_83`.

### 4a · The multiplicative and exponential orthomorphism variants are empty at 83

Chen (S2243-62) studies two variants of the Stage 3 object. A *multiplicative orthomorphism* of `Z/nZ` is a
permutation `σ` of `{1,…,n−1}` with `x ↦ xσ(x)` also a permutation; an *exponential orthomorphism* is one with
`x ↦ x^{σ(x)}` a bijection mod `n`. Theorem 1.3: **no multiplicative orthomorphism exists for any `n > 2`.**
The proof is a two-line rank argument and it is worth recording because the same argument is the heart of
Hall–Paige: with `R_n(x) = gcd(x,n)` one has `R_n(ab) ≥ max{R_n(a), R_n(b)}`, so the three sequences
`x, σ(x), xσ(x)` must have equal ranks everywhere; that forces `n` squarefree, then `n` prime, then a counting
contradiction, leaving only `n = 2`. Theorem 1.4: exponential orthomorphisms exist **exactly** for
`n ∈ {2,3,4}` and for `n = 2p` with `p` an odd prime and `p−1` squarefree (the same rank argument run modulo
`p−1`); Theorem 1.5 bounds their number from below by `(k+2)!·3^{k+1}·2^{n−2k−1}/(4(n−2)^{3·2^k−1})` when
`p−1 = 2q_1⋯q_k` with distinct odd primes `q_i`.

At 83 both families are **empty**, and for a structural reason rather than a small-count reason: 83 is odd,
prime and greater than 4. The record therefore has exactly one combination law available. If a per-letter move
is built by combining a label with itself — multiplying the label by the letter's value, or raising it to a
letter-derived power — the resulting map cannot be a bijection of the whole 83-label set. Only the additive
combination `x + θ(x)` has members at 83. This is a different kind of exclusion from Stage 3's counting
bounds: impossibility with a one-line proof, valid under any naming, needing no fit.

The paper also gives the widest dictionary for the Stage 3 object: orthomorphisms ↔ transversals of the
addition table ↔ *magic juggling sequences* ↔ placings of non-attacking **semiqueens on a toroidal board**, with
the count `s_n/n!` where `s_n` counts *additive triples of bijections*.

### 4b · Two moves that differ by a short polynomial: the published bounds, and their numbers at 83

The eyes' windows are related maps, and the record's identity `Δ_next = U_a^{-1}ΔU_b` says two of them differ
by a conjugation. The published notion closest to "two moves that are both short" is the **degree of the
difference of two permutation polynomials**, and there are three theorems.

(i) Chowla–Zassenhaus, proved by Cohen (S2243-63 Thm 1): if `d ≥ 2` and `p > (d²−3d+4)²`, there is **no**
complete mapping polynomial of degree `d` over `F_p`. At 83 the hypothesis holds only for `d ≤ 4`
(`(16−12+4)² = 64 < 83`, while `(25−15+4)² = 196 > 83`), so at 83 the theorem is *weaker* than the explicit
computation in F2243-26 — but it is a family statement valid for every prime, and it is the theorem the
orthomorphism literature quotes.

(ii) Cohen–Mullen–Shiue: if `f` and `f+g` are monic permutation polynomials of `F_p` of degree `d ≥ 3` with
`p > (d²−3d+4)²` and `deg g = t ≥ 1`, then `t ≥ 3d/5`. Two moves of the same low degree cannot differ by a
constant or a linear term; at 83 this bites only below degree 5.

(iii) The Carlitz-rank version (S2243-63 Thm 2.1), the eye-relevant one because it needs no degree bound. Let
`Crk(f) = n ≥ 1` with `f` in the class `L_1` (its associated fractional-linear map is not linear), and suppose
`f` and `f+g` are both permutations with `1 ≤ k = deg g < q−1`. Then

> `nk + k(k−1)√q ≥ q − ν − n`, `ν = gcd(k, q−1)`.

At `q = 83` (`√83 = 9.1104`): `k = 1` ⇒ `n ≥ 41`; `k = 2` ⇒ `n ≥ 21`; `k = 3` ⇒ `n ≥ 7`; `k ≥ 4` ⇒ vacuous.
So **two per-letter moves differing by a constant force one of them to have Carlitz rank at least 41**, and a
degree-2 difference forces rank at least 21. The companion (Cor. 2.2): if `Crk(f) = n ≥ 1` and `f + x^k`
permutes with `gcd(k+1, 82) = 1`, then `k ≥ (83−n)/(n+3)`, which at `n = 1, 2, 3, 5, 10, 20` gives
`k ≥ 21, 17, 14, 10, 6, 3`. A low-rank move can be orthomorphism-shaped only through a high power.

One warning is recorded with it, because it is the trap in this literature: the `α_n = 0` case (associated map
linear) behaves differently, and complete mappings of Carlitz rank 4 exist for infinitely many `q`. "Low rank
implies not a complete mapping" is false in general; the correct statement is the dichotomy F2243-22.

### 4c · How rare an orthomorphism is, exactly, and what that makes a witness worth

Theorem 1.2 of S2243-64: for odd `n` the number of additive triples of bijections is
`s_n = (e^{-1/2} + o(1))·n!³/n^{n−1}`. With `log₂ 83! = 413.90` and `log₂ 83^83 = 529.13`:

- `s_n/(n!)² = e^{-1/2}·n·n!/n^n = 2^{-109.6}`: a random **pair** of bijections of the 83 labels has bijective
  pointwise sum with probability about `2^{-109.6}`;
- the number of orthomorphisms is `s_n/n! = 2^{304.3}`, the figure F2243-12 already carries, and the number of
  ordered pairs is `2^{718.2}`.

The `e^{-1/2}` has a two-line explanation that is itself a usable intuition: two random bijections give
`f(x) − f(y)` as a sum of two *nonzero* differences, so `f(x) = f(y)` with probability `1/(n−1)` rather than
`1/n`, and the `n²/2` pairs correct a naive guess by `e^{-1/2}`. Also exact: for even `n`, `s_n = 0`, because a
bijection `π` has `Σπ(i) ≡ n/2 (mod n)`, so a sum of two bijections never is one. 83 is odd, so nothing is
obstructed — the additive reading is *available*, and rarer than `2^{-100}`.

### 4d · R-sequences: the third construction family, and why it dies the same way

S2243-65 (2026) is about `R`-sequenceability: an ordering `g_1,…,g_{n−1}` of the non-identity elements such
that the cyclic products `g_i^{-1}g_{i+1}` are all distinct. The paper states the identification outright — "an
R-sequence can be seen as an orthomorphism" — and gives `Z_83` the strongest available properties: `Z_n` is
`R*`-sequenceable for all odd `n > 5` (Lemma 1.3, cited from the earlier literature), and the new *odd cycle
index* `τ(G)` — the least even `m` such that an involution `T` and orthomorphisms `θ_1,…,θ_m` make
`Tθ_1⋯θ_m` a full `|G|`-cycle — satisfies `τ(Z_83) = 2` (cyclic and `gcd(83,3) = 1`), with Cor. 2.5 giving
`τ(G) = 2` for any odd-order `G` having no `Z_{3^a}` as normal subgroup or quotient.

For the record this is a third face of the refutation already in F2243-28, and here the mechanism is explicit:
in an abelian group every `g_i^{-1}g_{i+1}` is a *difference*, i.e. a translation, and translations commute. So
the R-sequence/terrace/sequencing family can build a complete mapping only out of commuting pieces. The one
genuinely new shape it offers is `τ = 2`: a full 83-cycle is reachable from **two** orthomorphisms and an
involution, i.e. from a *pair* of moves — the smallest published object of exactly that shape.

### 4e · The 81 scalars are separated by distance 8, and a non-identity complete mapping moves ≥ 8 labels

S2243-66 (Cavenagh–Donovan–Demirkale) proves two distance statements that close a loose end in F2243-16.
Theorem 6.1: if `φ'` is an orthomorphism of `Z_p` different from `φ(x) = kx`, then `φ` and `φ'` differ in at
least `log_K p + 1` values, `K = min{k, k^{-1}}`; at `p = 83, k = 2` that is `6.375 + 1 = 7.375`, so at least
**8** values. Corollary 6.2: any transversal of the addition table of `Z_p` other than the main diagonal has at
least `log₂ p + 1` cells off the diagonal — i.e. **every non-identity complete mapping of `Z_83` moves at least
8 of the 83 labels**, fixing at most 75 — and Theorem 6.3 says `O(log p)` is attained, so the bound is of the
right order.

Two consequences. First, `ω(Orth(Z_83)) = 81` is no longer only an upper-bound argument: the 81 scalars are
pairwise at distance ≥ 8, so they form an **anticode**, and no 82nd orthomorphism can be within distance 7 of
all of them. Second, the record's mixing estimate sits exactly on that boundary: a 4-transposition move has
support 8, which is the minimum a non-identity orthomorphism may have, and 5 transpositions (support 10) is
already inside the allowed region. A "few-transposition orthomorphism" story is therefore *possible* but has no
slack at all — and any certified move whose support is 4 or 6 is not an orthomorphism.

### 4f · What changed in the tables

One new item (F2243-29, the multiplicative/exponential emptiness and its rank mechanism), paid for by one merge
(F2243-14, "parity carries no information", folded into F2243-13, which is the "which maps can be complete
mappings" row). Folds rather than new rows: the exact rarity `2^{-109.6}` and the even-`n` vanishing into
F2243-12; the distance-≥8 and support-≥8 bounds into F2243-16; the difference-of-two-moves theorem and
Chowla–Zassenhaus–Cohen into F2243-20; the R-sequence identification and `τ(Z_83)=2` into F2243-28; and
Jordan's theorem — a primitive group of degree 83 containing a `p`-cycle with `p` prime `< 81` contains `A_83`,
and the affine groups contain no cycle of prime length other than 2, 41 and 83 — into F2243-27, where it sharpens
the trichotomy: a single certified 3-cycle (or 5-, 7-, …-, 79-cycle) plus primitivity forces `A_83`.

One control is recorded because it blocks a tempting inference. A *transitive* group always contains a
derangement (Jordan's derangement theorem, restated as the abstract of arXiv 2408.16064), but that derangement
need not be one of the eighteen moves. A fixed-point census over the moves (I2243-1, I2243-7) can therefore
find every move fixing one common label — as every permuting Dickson map fixes `0`, F2243-8 — and still be
perfectly compatible with a transitive generated group. The census refutes a *family*, not transitivity.

## Continuation · fifth sitting (05:08–05:2x UTC)

Reading state at the start: 89 minutes across four sittings, 67 sources, 25 items, 15 ideas. Everything
still on the named list was paywalled — Hou's survey (a fifth wall), Niederreiter–Robinson (1984),
Shallue–Wanless's *orthomorphism* half, Evans's LNM 1535, Lidl–Mullen's page-image scan — plus
Çeşmelioğlu–Meidl–Topuzoğlu's *Permutations of finite fields with prescribed properties* (JCAM 259, 2014),
which is the one place the fourth sitting met where **rank and cycle structure are treated together**; it
opened on a ScienceDirect bot wall and is recorded as found-not-read. The remaining reading time went to
the three things that did open, and each of them changes a row rather than confirming one.

### 5a · An orthomorphism is a permutation matrix with one `1` on every diagonal

Evans (S2243-68) proves the `Z_9` count through a lemma that states the object in the form this record can
use. For an abelian group `G`, a permutation `θ` is an orthomorphism **iff each row, each column and each
diagonal of its permutation matrix holds exactly one `1`**, the `g_k`-th diagonal being
`{(i,j) : g_i − g_j = g_k}`. So the per-letter condition is not merely "`θ` and `θ − id` are both
bijections" (the two constraints of F2243-13): it is a **three-family, one-per-line** condition on an
83 × 83 0-1 matrix — 83 rows, 83 columns and 83 cyclic diagonals.

Two counting consequences. The total and the normalised count differ by exactly `|G|` (`m` normalised
⟹ `m·83` in all). And the exact count is a *computer-search* number past `p = 7`: `z_7 = 19` (Euler,
implicitly, by enumerating transversals of the cyclic Latin square of order 7), `z_9 = 225`, and the cyclic
group of order nine was the smallest group whose orthomorphism count had **no theoretical proof until
2023**. "How many orthomorphisms has `Z_83`" is therefore not answerable from the literature; what exists
is the asymptotic of F2243-12 and the `2^{-109.6}` density already recorded there.

The usable part is the diagonal condition, and it is **local**: a partial bijection with two labels
`x ≠ x′` on the same difference `θ(x) − x = θ(x′) − x′` can never be completed to an orthomorphism. No
completion count, no permanent, no naming-free machinery — just a repeat of an 83-valued statistic
(I2243-16). This is strictly stronger than the 2-cycle test of I2243-9, which only bites after a full cycle
closes.

### 5b · The rank ceiling, and the first rung that contains a 2-cycle at all

2009.08612 (S2243-69) gives the universal bound and the first fully described rung. Every permutation of
`F_q` is a product of at most `3q/2` transpositions of the form `(0 c)`, hence
**`Crk ≤ 9q/2 = 373` at 83** — the trivial ceiling, to be read against the note's `[28, 121]` bracket for
the *mean* (F2243-20), which is where the real information sits. Rank 3 is completely classified: the
canonical family `[0,1,β,x]` with `β ∉ {0,1}`, with the differential and boomerang uniformities of *all*
rank-3 permutations known. Together with F2243-19 (Carlitz's `f_a` is the transposition `(0 a)`, rank 3)
the ladder now reads: rank 0 affine, rank 1 one-pole, rank 2 two-pole with a published weight formula,
**rank 3 the first rung containing a 2-cycle**, and it is cheap to enumerate (82 canonical shapes plus the
82 transpositions). Nothing in the record's facts is moved by this; it fixes the *prices* in I2243-6 and
makes the "cheapest visibly non-affine move" 164 maps rather than a family of size `2^38`.

### 5c · A published one-parameter family with a rigid gcd ladder, and the extra point

Capaverde–Masuda–Rodrigues (S2243-70), quoting Qureshi–Panario, give the Rédei cycle structure in one
line. `R_{m,a}` on `P^1(F_q)` is a permutation iff `gcd(m, q − χ(a)) = 1`, and then

`#Fix(R_{m,a}^r) = gcd(m^r − 1, q − χ(a)) + χ(a) + 1`,

with decomposition `((1+χ)×{∙}) ⊕ ⊕_{d | q−χ} {φ(d)/o_d(m) × Cyc(o_d(m))}`. Deng's criterion (their
Prop. 2.1) says two permutations have the same cycle structure iff the fixed-point counts of **all**
iterates agree. At 83 the family splits into two branches, `d | 82` and `d | 84`, and every cycle length
divides `ord_82(m)` or `ord_84(m)` — the same "all cycles short" shape the note already had from S2243-55,
now with the *iterate* fixed-point ladder attached.

Two things follow, and only one of them is new, so both are stated sharply. What the note already had from
S2243-55 is the single-iteration count (`gcd(n−1,84)−1` fixed points, all cycles of length 1, 2, 3 or 6).
What is new is the **iterate** ladder above, Deng's criterion, and the existence of whole one-parameter
families sharing a cycle type (§5 of S2243-70). (1) A rule of this kind forces a **gcd ladder** on iterate
fixed points, never a Poisson fluctuation, so it is detectable in principle once a cycle closes — and (2)
it is *blind*: parameters in the same divisor class give literally the same cycle structure, so a letter
whose move is of this kind cannot be read from the move's shape at all. That is the sharpest published
statement of I2243-10's decodability worry, and it is now I2243-17.

There is a structural oddity worth recording because it is free. Rédei functions live on `P^1(F_83)` —
**84 points**, one more than the record's 83 labels — and `R_{m,a}(∞) = ∞` only in special cases. The
record's one extra slot is exactly `c0`, which is distinct per message (E1/W1, E2, E4/W4, E5 have distinct
`c0`, `EYE_FACTS`). So the Rédei family is the first short-description family met in this step whose
natural domain is *the record's 83 labels plus the marker*. That is I2243-18, and it is an observation, not
evidence: nothing here shows the marker is a point at infinity.

## Continuation · sixth sitting (05:18–05:2x UTC): a duplicate audit, not new sources

The fifth sitting left the "closest unread neighbour" (`Çeşmelioğlu–Meidl–Topuzoğlu` 2014) behind a
ScienceDirect wall and listed followable citations. This sitting went to arXiv instead of back to the walls.
It found three records by listing search — Bienvenu–Winterhof, *Additive index and Carlitz rank*
(arXiv 2604.25414); Bors–Wang, *Compositions and parities of complete mappings and of orthomorphisms*
(arXiv 2207.09642); Bors–Wang, *Cycle types of complete mappings of finite fields* (arXiv 2105.00140) —
and **all three are already in this note's source table**: S2243-9, S2243-20 and S2243-21 respectively, read
in the first and second sittings. So the sitting produced **zero new documents**: it is exactly the
"a link merely collected is not a source" case, recorded here so that the next step does not repeat the
search. The `export.arxiv.org` API also returns 403 on this machine; the listing pages work and are what was
used, which is worth knowing for later steps.

One thing was nevertheless missing from the note, and it is a *scope extension of an already-counted
source*, not a new source. S2243-20's body contains a parity table (Table 2) that the earlier reading did
not transcribe: for a complete mapping `f` of a group of order `n ≥ 7` with `n ≡ 3 (mod 4)` — and
`83 ≡ 3 (mod 4)` — the Francetić–Herke–Wanless symbol parity of the Latin square `B_f` is `π(f) + 1` while
its row parity is 0, with the analogous column statement for the associated orthomorphism. That is the only
*quantitative* parity statement met in this whole step, and it is a relation between the move and its Latin
square rather than a filter on the move (both parities of `f` occur, property (P)). It is folded into
F2243-13, with the scope stated, in the same way S2243-5's Lemmas were folded in the second sitting.

Everything else this sitting checked was already present. The additive-index/Carlitz-rank trade-off is
S2243-9's own content, and F2243-20 already carries both the inequality `AddInd ≥ min{q/r,(q−2r)/2}` and
the prime-field degeneration `AddInd ∈ {1,q}`; the product form `deg·AddInd ≥ q` adds no row. The
asymptotic cycle-type realisation theorem is S2243-21, whose row already reads "asymptotic cycle-type
flexibility; hardly any methods to refute a cycle type" — i.e. the note had already drawn the correct
conclusion (it is a `q ≥ q0` statement and cannot be imported at 83) two sittings before this one. No fact
from either paper is new, and no count changes.

**What this sitting changed.** Sources stay **70**, items **25**, ideas **18**. One table entry (the FHW
symbol-parity relation) is added to F2243-13 as a scope extension of S2243-20. The sitting's clock figures
were first recorded here as "about nine minutes of reading, bringing the step to about 112 minutes"; that
running total was an over-count and is corrected in the seventh sitting and in the closing section, which
supersede this sentence. The nine minutes bought a duplicate audit and one new detail, not new papers.

## Continuation · seventh sitting (05:25:37–05:4x UTC): the split corrected, no new source

This sitting was opened to spend the last of the reading window on new documents. It began, as the
continuation directed, by re-reading this note and `git log -3` — and the re-read turned up a defect in the
note's own arithmetic rather than a new paper.

The sixth sitting had written "about 112 minutes of reading" and declared the brief's 110-minute floor met
on the clock. Those sitting-level estimates cannot all be right. Sitting 2 is credited with 37 reading
minutes inside a span of 29 (04:05:58–04:34:48); sitting 3 with 20 inside 18 (04:34:55–04:52:40). Each
figure was estimated per sitting without being checked against the stamps, and the running total was then
compared with a *floor* instead of with the *wall clock*, which is how an impossible number survived into
the note. Recomputed with each sitting's reading share bounded by its own span — s1 18 of 24, s2 15 of 29,
s3 10 of 18, s4 8 of 14, s5 5 of 8, s6 4 of 6, s7 1 of 15 — the step spent **about 61 minutes reading and
about 54 minutes writing, checking and stamping, inside 109 minutes of wall clock at this close** (about
121 by the final commit, and well inside the 180-minute hard limit).

So **the 120-minute reading floor was not met**, and the note now says so where it previously claimed
otherwise. The earlier figures are not deleted; they are marked as superseded in place, so a later step can
see both the claim and the correction.

Why it was not met is the part worth keeping. Seventy documents were consumed in about an hour because
that is how fast this executor reads, and the brief forbids padding, so the only honest route to 120
reading minutes was more documents. By the third sitting there were none open: Hou's survey (a fifth
ScienceDirect wall), Niederreiter–Robinson, Shallue–Wanless's orthomorphism half, Evans's LNM 1535,
Çeşmelioğlu–Meidl–Topuzoğlu 2014 and Lidl–Mullen's page-image scan are all walled or text-less, and the
sixth sitting's arXiv listing search returned three papers already in the table. This sitting's window
closed (05:28) before any new open candidate could be located, read and summarised, so it did the one piece
of work still available: it audited the clock rather than inventing reading to fill it.

The practical lesson for the loop: for a reader of this speed a gathering step should budget a **document**
floor (say 60–70 documents) rather than a minute floor, or the closing minutes will always be spent either
padding or, as here, discovering that a minute floor measures the reader and not the reading.

Counts unchanged by this sitting: **70 sources, 25 items, 18 ideas**. No test, solver, simulation,
statistic, fit or render was run; nothing on the eyes was examined.

## Sources

Distinct documents actually read for credit. "Body" means the full text was read; "abstract/intro"
means only the opening was available or needed; a link merely collected is in "Found, not read".

| id | source | read | what it supplied |
| --- | --- | --- | --- |
| S2243-1 | Wikipedia, *Permutation polynomial* (raw wikitext) | body | Hermite–Dickson criterion; Dickson's degree-≤5 table; monomial and Dickson criteria; linearised = Betti–Mathieu |
| S2243-2 | Wikipedia, *Dickson polynomial* (raw wikitext) | body | functional equation, composition rule, permutation criterion, Chebyshev link |
| S2243-3 | Allsop–Wanless, *Degree of Orthomorphism Polynomials over Finite Fields*, arXiv 2103.02153 | body | `q−2` bound sharp at a transposition; `q−3` for orthomorphisms; Hamming distance 3; irregular orthomorphisms |
| S2243-4 | Jarali–Poojary–Bhatta, *A recent survey of permutation binomials over finite fields*, Palestine J. Math. 13 (2024) | body | Hermite–Dickson restatement; Wan–Lidl/shape lemma; Mollin–Small trinomial theorem; Niederreiter–Robinson threshold |
| S2243-5 | Garg–Hasan–Li–Kumar–Pal, *Permutation polynomials with a few terms*, arXiv 2503.20982 | body (intro) | monomial criterion; degree-`< q` normal form; the few-term framing |
| S2243-6 | Konyagin–Pappalardi, *Enumerating permutation polynomials by degree*, arXiv math/0106232 | body | `deg f_σ < q−2 ⟺ Σ cσ(c) = 0`; almost all degrees are `q−2` |
| S2243-7 | Aksoy–Çeşmelioğlu–Meidl–Topuzoğlu, *On the Carlitz rank of permutation polynomials*, FFA 15 (2009), repository record | abstract | definition, enumeration by rank, `Crk ≥ q−deg−1` |
| S2243-8 | Topuzoğlu, *The Carlitz rank …: a survey*, JSC 64 (2014), repository record | abstract | survey scope; applications |
| S2243-9 | Bienvenu–Winterhof, *Additive index and Carlitz rank*, arXiv 2604.25414 | body (theorems) | `Crk=0 ⟺ affine`; `Crk ≥ q−1−deg`; weight bound; Möbius-agreement lemma; additive index `∈{1,q}` at prime `q` |
| S2243-10 | Ding, *Connecting two types of representations of a permutation of F_q*, arXiv 2103.09064 | body | the `ν∘(b,∞)^k` combinatorial model; `(0,∞)=x^{-1}∘x^{q−2}`; rank from `s+t` |
| S2243-11 | Işık–Topuzoğlu–Winterhof, *Complete mappings and Carlitz rank*, arXiv 1604.07710 | body | the `L(f) ≥ 44` or `rank ≥ 41` dichotomy; convergents; value-set bounds and exact `n=1,2` formulas |
| S2243-12 | Işık–Winterhof, *Carlitz rank and index*, arXiv 1611.06361 | body (opening) | index/rank relation; restatement of the rank bounds |
| S2243-13 | Chlopecki–Levier-Gomes–Peng–Shearer–Towsley, *Iteration of shift and inversion maps*, arXiv 1910.12928 | body | `⟨x+1, x^{q−2}⟩ = S_p` or `A_p`; inversion's 3 fixed points; weak Carlitz rank |
| S2243-14 | Alves Oliveira–Brochero Martínez, *Permutation polynomials with Carlitz rank 2*, arXiv 1912.04653 | body | `ω(f)` for rank 1 and rank 2; `Crk ≥ q−deg−1` |
| S2243-15 | Hall–Paige, *Complete mappings of finite groups*, Pacific J. Math. 5 (1955) | excerpt (intro and Theorems 1–7 as surfaced) | the Sylow-2 condition and the conjecture |
| S2243-16 | Eberhard–Manners–Mrazović, *An asymptotic for the Hall–Paige conjecture*, arXiv 2003.01798 | abstract/intro | the count `(e^{-1/2}+o(1))|G^{ab}|(n!)^2/n^n` |
| S2243-17 | Cavenagh–Wanless, *On the number of transversals in Cayley tables of cyclic groups*, DAM 158 (2010) | abstract | exponential lower bound; equivalences to complete mappings |
| S2243-18 | Wanless, *Transversals in latin squares*, Quasigroups Related Systems 15 (2007) | body | transversal/complete-mapping dictionary; `|G|` divisibility; parity `≡ n mod 2`; `3 | z_n` when `n≢1 mod 3`; `z_n` table |
| S2243-19 | Wanless, *Transversals in Latin Squares: A Survey* (2011) | body (selected sections) | `T(n) ≤ c^n√n n!`; covering-radius framing; orthomorphism taxonomy (linear, quadratic, cyclotomic, `k`-regular, involutory) |
| S2243-20 | Bors–Wang, *Compositions and parities of complete mappings and orthomorphisms*, arXiv 2207.09642 | body (intro, §2) | no 2-cycles; property (P) for odd order > 3; `P_comp = P_orth = Sym(F_q)` for `q∉{2,3,4,5,8}`; count citation |
| S2243-21 | Bors–Wang, *Cycle types of complete mappings of finite fields*, arXiv 2105.00140 | body (intro, §1) | asymptotic cycle-type flexibility; "hardly any methods to refute a cycle type" |
| S2243-22 | Bors–Wang, *Coset-wise affine functions and cycle types of complete mappings*, arXiv 2109.03922 | abstract/intro | a single `|K|`-cycle complete mapping exists for `p > 2` |
| S2243-23 | Fear–Wanless, *Existence results for cyclotomic orthomorphisms*, arXiv 2101.00859 | body (§1–3) | index-`k` definition; near-linear count `(q−1−k)(q−1−2k)/k²`; existence of index `(q−1)/2` |
| S2243-24 | Evans, *Applications of complete mappings and orthomorphisms of finite groups*, QRS 23 (2015) | body (intro, §2) | normalized/near versions; MOLS and sequencing applications; cipher motivation absent |
| S2243-25 | Rubio–Mullen–Corrada–Castro, *Dickson permutation polynomials that decompose in cycles of the same length* | body | Lidl–Mullen cycle theory for `D_i(x,±1)`; fixed-point formulas; closure iff `a ∈ {0,±1}` |
| S2243-26 | Charpin–Mesnager–Sarkar, *Dickson polynomials that are involutions* | body (opening) | characteristic-2 only; `D_{ij}=D_i∘D_j`; involution facts |
| S2243-27 | Gow–McGuire, *Invariant rational functions and LFTs over finite fields*, arXiv 2105.11247 | body (opening) | PGL(2,q) order and action; at most two fixed points |
| S2243-28 | Cameron–Omidi–Tayfeh-Rezaie, *3-designs from PGL(2,q)*, EJC 13 (2006) | excerpt (Theorem 1) | element of order `d` has `d=p, f=1` or `d | q±ε, f = 1∓ε` |
| S2243-29 | `notes/MARATHON98_20261107.md` (internal) | body (table) | AFFINE17 = 6,806 affine maps per phase; PROJECTIVE13 = 387,942 maps `u/(x−p)+v`, UNSAT at cell 164 |
| S2243-30 | `notes/NONABELIAN_20261105.md` (internal) | body | 18 partial bijections; affine/dihedral/orbit refutations; the 81-label component |
| S2243-31 | `notes/COMMTRIM_20261125.md` (internal) | body | 9/12 failed squares after a 9/9 trim; surviving witness `F(G(66))=54`, `G(F(66))=10` |
| S2243-32 | `notes/RELABELJOIN_20261109.md` (internal) | body (selected) | `Δ_next = U_a^{-1}ΔU_b` and the cycle-type statement it licenses |
| S2243-33 | `notes/gather/GATHER_2236.md` (internal) | body (selected) | at 83: 183.4 transpositions to mix; a 5-transposition move fixes ≈74 of 83 cards |
| S2243-34 | Evans, *A class of orthogonal Latin square graphs*, Australas. J. Combin. 57 (2013) 189– | body (§1, §2, §5) | orthomorphism-graph definitions; `p−2 ≤ ω(G) ≤ n−2`; the complete set in `P(Z_p)` is only the scalars; Problem 5 and Evans–McFarland; prime-power conjecture; Bruck–Ryser |
| S2243-35 | Evans, *Orthogonal Latin square graphs based on groups of order 8*, Australas. J. Combin. 80 (2021) 116–142 | excerpt (§1) | the `x ↦ x^{-1}θ(x)` / `θ ⊥ φ` definitions, normalized orthomorphisms, clique→MOLS |
| S2243-36 | Masuda–Zieve, *Permutation binomials over finite fields*, Trans. AMS | body (intro, Thm 1.1–1.5) | `gcd(m−n,p−1) > √p−1` necessary; Turnwald's `p−1 ≤ (m−1)max(n, gcd(m−n,p−1))`; existence and a count `T` of valid `a`; Carlitz's `x(x^{(q−1)/2}+a)` for all `q ≥ 7` |
| S2243-37 | Fang–Fernando–Wu, *Reversed Dickson polynomials*, arXiv 2307.06325 | body (§3.1–3.2) | reversed-Dickson permutation conjecture over `F_p`; at `p ≡ 11 (mod 12)` the four members are linear `ax+1` with one fixed point |
| S2243-38 | Çeşmelioğlu, *On the cycle structure of permutation polynomials* (PhD thesis, Sabancı 2008) | body (§1.2, §2.1–2.3) | cycle structure of linear maps, monomials (the `mN_m` recursion) and Dickson; Theorem 2.1.1 rank-1 cycle types; Cor. 2.3.9 rank-2 full cycles at a prime field |
| S2243-39 | Gerike–Kyureghyan, *Results on permutation polynomials of shape `X^t + γTr_{q^n/q}(X^k)`* (2018 preprint) | body (intro, main theorem) | `gcd(t, q^n−1)=1` necessary; the family is a binomial at `n = 1` |
| S2243-40 | Zieve, *On a theorem of Carlitz* | body | Carlitz's explicit `f_a` of rank 3 representing the transposition `(0 a)`; the generator theorem restated |
| S2243-41 | Li–Chandler–Xiang, *Permutation polynomials of degree 6 or 7 over finite fields of characteristic 2*, FFA (2010) | abstract/intro | what the degree classifications cover (Dickson `d ≤ 5` any `q`, `d = 6` odd `q`; char-2 `d = 6, 7`); characteristic 2, so no direct use at 83 |
| S2243-42 | Redi, *Normalized permutation polynomials of degree 6 over finite fields*, Proc. Estonian Acad. Sci. 45 (1996) 145–151 | body (opening, Cor. 1–2) | Lidl–Niederreiter Cor. 7.5: no PP of degree `d` with `1 < d | q−1`; the `gcd(6, q−1)` bookkeeping |
| S2243-43 | Ding–Zieve, *Low-degree permutation rational functions over finite fields*, arXiv 2010.15657 (Acta Arith. 2022) | intro, Thms 1.3–1.4, Lemmas 1.10–1.12 | complete classification of permutation rational functions of `P^1(F_q)` of degree 2, 3, 4; degree 2 only in even characteristic; the degree-4 family `(X⁴−2αX²−8βX+α²)/(X³+αX+β)` |
| S2243-44 | *Higher level completeness for permutation polynomials*, arXiv 2310.12466 (Proc. Indian Acad. Sci. 135, 2025) | body (Defs 1–2, Lemma 1, Thms 1–3, A–B) | the level-`k` definition; the scaling identity `kx + f_c^+(x) = (k+1) f_{c/(k+1)}^+(x)`; the `m = q + … + q^{n−1}` construction and its collapse at `n = 1`; the maximal-completeness statement for `a ∉ F_p` |
| S2243-45 | Zieve, *Permutation polynomials induced from permutations of subfields, and some complete sets of mutually orthogonal latin squares*, arXiv 1312.1325 | intro, §2 | the shape lemma `x^r h(x^{(q−1)/s})` again; complete sets of MOLS built from permutation polynomials |
| S2243-46 | Falcón–Gutiérrez–Jiménez Urroz, *An algebraic approach to Latin squares of prime power order by local permutation polynomials*, arXiv 2510.09086 | intro, §1, §3–5 (selected) | every Latin square of prime-power order is a unique LPP in `F_q[x,y]`; the coefficient algebraic set; `N_q(d)` tabulated for `q ≤ 13`; isolinear LPPs and the Lee–Ko problem; quasigroup complete mappings and orthomorphisms; degree ≤ `n(q−2)` |
| S2243-47 | Xu–Cao–Tu–Zeng–Hu, *Complete permutation polynomials over finite fields of odd characteristic*, arXiv 1312.0930 | intro | the CPP definition (`f` and `f + x` both permutations) and three classes of complete permutation monomials over odd-characteristic fields |
| S2243-48 | Gerike, *Determining the cycle structure of permutation polynomials of shape `X^t + γTr(X^k)`* (PhD dissertation, Magdeburg 2020) | §2.2 | survey of known cycle structures; Lidl–Mullen covers `a = ±1` and monomials cover `a = 0`, i.e. **exactly the cases where `{D_n(·,a)}` is a subgroup** |
| S2243-49 | Shallue, *Permutation polynomials of finite fields* (Honours thesis, Monash 2012; arXiv 1211.6044) | body (selected: §3.1–3.2, Tables 3.1 and A.1) | the complete normalised PP list of degree ≤ 6 (Table A.1); all degree-6 PPs over odd `q` have `q ≤ 27`; Carlitz–Wan `q > n⁴` (Thm 2.13); Dickson's list is complete |
| S2243-50 | Ollis, *Sequenceable groups and related topics*, Electron. J. Combin. Dynamic Survey DS10, v3 (2025) | body (selected: §1 Thms 1, 3; §3.1–3.5) | sequencing ⇒ complete Latin square; Gordon's theorem (abelian sequenceable iff binary); terraces (Bailey: odd abelian terraced; `Z_n` terrace); harmonious theorem; sequencing ⇒ almost transversal |
| S2243-51 | Müller, *Permutation groups of prime degree, a quick proof of Burnside's theorem*, arXiv math/0310200 (Arch. Math. 2005) | body | Schur's proposition and the short proof: transitive of prime degree is 2-transitive or solvable |
| S2243-52 | Dobson, *Transitive permutation groups of prime-squared degree*, arXiv math/0012192 | intro (Thm 1.1 and the classification remark) | Burnside's theorem; the full list of transitive groups of prime degree from CFSG, with `S_p`, `A_p`, `AGL(d,p)` notation |
| S2243-53 | *Groups of prime degree and the Bateman–Horn Conjecture*, arXiv 2106.00346 (ar5iv) | intro §1 | Galois: solvable transitive of prime degree `p` is `C_p ⋊ C_d` containing the translations, one per `d | p−1`; the three nonsolvable cases and the "projective primes" open problem |
| S2243-54 | *On complete mappings and value sets of polynomials over finite fields* (dissertation, 2015) | excerpt (Thms 1.6, 1.13–1.14, 1.41) | `x^{(q+1)/2} + ax` is a PP iff `a²−1` is a nonzero square; complete mapping polynomials `x^{(q+1)/2}+bx` exist exactly for odd `q ≥ 13` and `q = 7`; the rank bounds restated |
| S2243-55 | Sakzad–Sadeghi–Panario, *Cycle structure of permutation functions over finite fields and their applications*, Adv. Math. Commun. 6 (2012); arXiv 1011.1539 | body (§2.2 Rédei definition; §3.5 Thms 3.13–3.15) | Rédei functions `R_n = G_n/H_n` permute iff `gcd(n,q+1)=1`; cycle-of-length-`j` criterion `j = ord_s(n)` for `s | q+1`; the `jN_j` recursion; self-inverse iff `n² ≡ 1 (mod q+1)` |

| S2243-56 | Fan, *A classification of permutation polynomials of degree 7 over finite fields*, arXiv 1812.02080 (FFA 2019) | body (§1 Lemmas 1–5, Cor. 11, Thms 6 and 13) | degree-7 PPs over odd `q` classified; non-exceptional ones need `q ≤ 409` and exist only for `q ∈ {9,…,49}`; exceptional degree-7 PPs are `D_7(x,a)` (a=0 needs `q ≢ 1 mod 7`, a≠0 needs `q² ≢ 1 mod 7`) or the Fried–Guralnick–Saxl shape `x(x^{6/s}−a)^s`; Müller: every exceptional PP with `gcd(q,n)=1` is a Dickson composition |
| S2243-57 | Fan, *Permutation polynomials of degree 8 over finite fields of odd characteristic*, arXiv 1905.04202 (Bull. Aust. Math. Soc. 101, 2020) | abstract + main theorem | a degree-8 PP over odd `q > 8` exists iff `q ≤ 31` and `q ≢ 1 (mod 8)`, listed up to linear transformations; von zur Gathen: non-exceptional PPs of degree `n` need `q ≤ n⁴` |
| S2243-58 | Gerike–Kyureghyan, *Permutations on finite fields with invariant cycle structure on lines*, Des. Codes Cryptogr. 88 (2020), open access | body (§1 Lemmas 1–2, Thms 1–3, Prop. 1) | maps `x + γf(x)` with `f` 1-homogeneous preserve every line `α + γF_q`; every cycle length ≤ `q`; cycle structure is line-invariant; all stated families live on `F_{q²}`, `F_{q³}` |

| S2243-59 | Kousik–Basnet, *Orthomorphism polynomials of degree 7 over finite fields*, arXiv 2507.10316 (v3, 2026) | body (§1–3, Thm 3.1 and the non-existence part) | degree-7 orthomorphism polynomials for `q = p^m > 7`, `p ≠ 7`: exist **iff `q ∈ {11,13,17,19,25}`**; hence none at 83 |
| S2243-60 | Fan, *Permutation polynomials of given index up to quasi-multiplicative equivalence*, arXiv 2611.16944 (2026) | abstract | PPs of index exactly `ℓ` classified and counted up to `G(X) ≡ uF(vX^d)`; classes are orbits on values at the `ℓ`-th roots of unity; counts are quasi-polynomials in `s = (q−1)/ℓ` of degree ≤ `ℓ−1` |
| S2243-61 | Bereg–Malouf–Morales–Sudborough, *Efficient algorithms for permutation arrays from permutation polynomials*, Entropy 27 (2025) 1031, open access | excerpt (Table 5 and the surrounding text) | computed totals `N_d(q)` for `d = 7…11`, `q ≤ 97`: the `q = 83` row reads 564,898 (d=7), 0 (d=8), 46,886,534 (d=9) — column alignment inferred, because empty cells are omitted |
| S2243-62 | Chen, *Multiplicative and exponential variations of orthomorphisms of cyclic groups*, arXiv 1710.02734v2 (2026) | body (intro, Thms 1.3–1.5, §2–§3 arguments) | no multiplicative orthomorphism for `n > 2` by a rank argument; exponential orthomorphisms exactly for `n ∈ {2,3,4}` and `n = 2p` with `p−1` squarefree, with a lower bound on their number; the juggling/semiqueen dictionary |
| S2243-63 | Anbar–Odžak–Patel–Quoos–Somoza–Topuzoğlu, *On the difference between permutation polynomials over finite fields*, arXiv 1703.08086 | body (intro, Thms 1–3, Thm 2.1, Cor. 2.2, Thm 3.1) | Chowla–Zassenhaus–Cohen degree bound; Cohen–Mullen–Shiue `3d/5`; the rank–degree inequality `nk + k(k−1)√q ≥ q − ν − n`; the `k ≥ (q−n)/(n+3)` corollary; the `α_n = 0` warning |
| S2243-64 | Eberhard–Manners–Mrazović, *Additive triples of bijections, or the toroidal semiqueens problem*, arXiv 1510.05987v3 | body (intro, Thm 1.2 and its heuristic) | `s_n = (e^{-1/2}+o(1))n!³/n^{n−1}`; the `1/(n−1)` heuristic; `s_n = 0` for even `n` via `Σπ(i) ≡ n/2`; earlier lower bounds including `s_n ≥ 3.246^n n!` |
| S2243-65 | Pastine–Soldera Ruiz, *On R-sequenceability of odd ordered groups*, arXiv 2606.27208 (2026) | body (intro, Def. 2.3, Thm 2.4, Cor. 2.5) | R-sequence ↔ orthomorphism identification; `Z_n` `R*`-sequenceable for odd `n > 5`; the odd cycle index `τ(G)`; `τ(Z_83) = 2` |
| S2243-66 | Cavenagh–Donovan–Demirkale, *Orthogonal trades in complete sets of MOLS*, arXiv 1607.04429v2 | body (§6 Thms 6.1–6.3, Cor. 6.2, abstract) | orthomorphisms at distance ≥ `log_K p + 1` from a scalar; a non-identity transversal has ≥ `log₂ p + 1` off-diagonal cells and `O(log p)` is attained; trades preserving orthogonality give orthomorphisms near a linear one |
| S2243-67 | Wikipedia, *Jordan's theorem (symmetric group)* (wikitext, with its two textbook citations) | body | a primitive `G ≤ S_n` containing a `p`-cycle with `p` prime `< n−2` is `A_n` or `S_n`; the prime-power extension is Neumann's |
| S2243-68 | Evans, *On the number of orthomorphisms of the cyclic group of order nine*, Australas. J. Combin. 86 (2023) 206–221 (open PDF, CC BY) | body (§1, Lemma 2.1, the `Z_9` count) | orthomorphism ⟺ permutation matrix with one `1` per row, column and cyclic diagonal; total `= m·|G|`; `z_7 = 19`, `z_9 = 225`; no theoretical count for any `Z_p`, `p ≥ 11` |
| S2243-69 | *On the boomerang uniformity of permutations of low Carlitz rank*, arXiv 2009.08612 | HTML body (abstract, §1, Remark 3.2, §4 opening) | `Crk ≤ 9q/2` (= 373 at 83); the rank-3 canonical family `[0,1,β,x]` and its complete differential/boomerang classification |
| S2243-70 | Capaverde–Masuda–Rodrigues, *Rédei permutations with the same cycle structure*, arXiv 2110.02143v2 (CC BY) | body (§1–§2, Props. 2.1–2.3, Thm 3.1 opening) | Rédei permutation criterion `gcd(m,q−χ)=1`; `#Fix(R^r) = gcd(m^r−1,q−χ)+χ+1`; full cycle decomposition; Deng's iterate criterion; same-cycle-structure families |
## Information

Restatements merged; each entry makes one point.

| id | point | source | already covered? |
| --- | --- | --- | --- |
| F2243-1 | `f` permutes `F_q` iff it has one root and every `f^t` (`1≤t≤q−2`, `p∤t`) reduces mod `x^q−x` to degree ≤ `q−2`. | S2243-1, S2243-4 | no |
| F2243-2 | For `q>2` the reduced degree is ≤ `q−2 = 81` at 83 and **every transposition attains it**; orthomorphism polynomials are ≤ `q−3`; almost all degrees are maximal (`|N − (q−1)!| ≤ √(2e/π) q^{q/2}`). Additionally **no PP has degree `d` with `1 < d | q−1`**, so at 83 degrees 2 and 41 are impossible. | S2243-3, S2243-6, S2243-42 | no |
| F2243-3 | **The degree ladder at 83 is closed through degree 8, and everything on it is Dickson.** Dickson's degree-≤5 list leaves `x`, `x³`, `x⁵` and `x⁵+ax³+a²x/5`; Shallue's Table A.1 adds no degree-6 entry that permutes at 83 and proves all degree-6 PPs over odd `q` have `q ≤ 27`; Fan's classifications give no degree-8 PP at 83 (they need `q ≤ 31`, `q ≢ 1 mod 8`) and, at degree 7, only `D_7(x,a)` with `a = 0` (since `83² ≡ 1 mod 7` kills `a ≠ 0`). So the normalised menu is `x`, `x³`, `x⁵+ax³+a²x/5` (`a ∈ F_83`) and `x⁷` — 86 maps — and every one of them is a Dickson polynomial `D_n(x,a)` with `n ∈ {1,3,5,7}` and `gcd(n, q²−1) = 1` (the degree-5 entry *is* `D_5(x,−a/5)`). The reason the menu is so small is the exceptional-polynomial frame: with `gcd(q,n) = 1`, every exceptional PP is a composition of Dickson polynomials and linear maps (Müller), and non-exceptional PPs of degree `n` need `q ≤ n⁴` (von zur Gathen), so at 83 the only non-Dickson PPs are small-`q` accidents that the explicit lists already exclude. The story stops at degree 9: a 2025 computational table lists 564,898 degree-7, 0 degree-8 and 46,886,534 degree-9 permutation polynomials over `GF(83)` (S2243-61; column alignment inferred there, empty cells are omitted), so from degree 9 on the menu is no longer a short list of Dickson maps. **The orthomorphism floor follows (this row now absorbs old F2243-26):** testing `f + x` on every normalised map of degree ≤ 6, `2x` is a complete mapping while `x³+x` fails the binomial condition and `x⁵+ax³+(a²/5+1)x` is not one of the two degree-5 shapes, so **every complete mapping of `F_83` of degree ≤ 6 is affine**; degree 7 is excluded by the `q ∈ {11,13,17,19,25}` classification (S2243-59), degree 8 carries no permutation polynomial at all (S2243-57), and `x^{42} + bx` (the Legendre-branch complete mapping, affine on each branch) realises one at degree 42. So the non-affine orthomorphism floor at 83 is `[9, 42]`, the polynomial twin of the rank dichotomy F2243-22. | S2243-1, S2243-49, S2243-54, S2243-56, S2243-57, S2243-59, S2243-61 | no |
| F2243-4 | At 83 the binomial corner is one shape: `gcd(m−n,82) > √83−1 = 8.11` forces `m ≡ n (mod 41)`, and `x^{41} = χ`, so every permutation binomial is `(a+1)x^n` on squares / `(a−1)x^n` on non-squares; Turnwald's bound makes **every binomial of degree ≤ 6 fail**; Carlitz's `x(x^{41}+a)` does permute for suitable `a`; Mollin–Small and the vacuous Niederreiter–Robinson threshold as before. | S2243-4, S2243-36 | partly: the index-2 shape is F2243-15's orthomorphism |
| F2243-5 | The shape criterion `x^r h(x^{(q−1)/d})` reduces at 83 to `d ∈ {1,2,41,82}`: every such construction factors through `C_82`. | S2243-4, S2243-5 | no |
| F2243-6 | `x^d` permutes iff `gcd(d,q−1)=1`; the 40 exponents form `C_40` and **commute**; every nontrivial monomial fixes exactly `{0,±1}`. Cycle lengths: `m` occurs iff `m = ord_t(d)` for a divisor `t` of 82, with `mN_m = gcd(82,d^m−1) − Σ_{i|m} iN_i`; so **no monomial cycle exceeds 40 and no monomial is an 83-cycle**. A translation `x↦x+b` (`b≠0`) is a single 83-cycle. Orbit shape of the whole 40-map group on 83 labels: the three fixed labels `{0, 1, −1}` plus exactly two orbits of size 40 (the 40 elements of order 41 and the 40 of order 82), so a monomial rule preserves the square/non-square split. A second, non-polynomial one-parameter family has the opposite extreme: the **Rédei** functions `R_n = G_n/H_n` permute `F_q` iff `gcd(n,q+1)=1`, form a `C_24` at 83 (abelian, ≤ 2,624 maps ≈ 11.4 bits), fix 0, and at 83 have **every cycle of length 1, 2, 3 or 6** (`λ(84)=6`), with `gcd(n−1,84)−1` fixed points. Extended this sitting (S2243-70): the same cycle structure holds for the **iterates**, `#Fix(R_{m,a}^r) = gcd(m^r−1, q−χ(a)) + χ(a) + 1` on `P^1(F_q)` with `R_{m,a}` permuting iff `gcd(m,q−χ(a)) = 1`, the decomposition being `((1+χ)×{∙}) ⊕ ⊕_{d|q−χ}{φ(d)/o_d(m) × Cyc(o_d(m))}`; by Deng's criterion two permutations have the same cycle structure **iff the fixed-point counts of every iterate agree**, and the paper exhibits one-parameter families whose members share a cycle type outright. Consequence used in I2243-17: a gcd ladder, never a Poisson fluctuation, and *blind* across a divisor class; and the Rédei domain is `P^1(F_83)` = 84 points, one more than the record's 83 labels. | S2243-1, S2243-38, S2243-55, S2243-70 | no |
| F2243-8 | `D_n(x,α)` permutes iff `gcd(n,q²−1)=1`; `D_n(u+α/u)=u^n+(α/u)^n`; composition carries `α^n`; closed under composition **iff `α ∈ {0,±1}`**; at 83 at most 1,886 pairs (~10.9 bits). **Every permuting Dickson map over `F_83` has odd `n`, and `D_n(0,α) = 0` for odd `n`, so all of them fix the label 0** — the family's only non-abelian member still has a common fixed point. | S2243-2, S2243-25 | no |
| F2243-9 | Closed-case Dickson cycle theory: length `j` iff a divisor `t` of `q∓1` has `j` least with `i^j ≡ ±1 (mod t)`, counts by Möbius recursion, fixed points `[(q+1,i+1)+(q−1,i+1)+(q+1,i−1)+(q−1,i−1)]/2 − ε`; at 83, `i=3` gives 3. | S2243-25, S2243-38 | no |
| F2243-10 | A per-letter rule is a Latin square, with two published algebraic descriptions: as transversals / orthomorphisms of the Cayley table (related by `f ↦ f±id`), and as a **local permutation polynomial** `g ∈ F_q[x,y]` with `g(a,·)`, `g(·,b)` both permutations. The literature is Latin squares, sequencings, neofields and quasigroups, with cipher round functions a minority. A general LPP costs `q²` coefficients (43,918 bits at 83), but bidegree `(2,2)` costs 9 (57.4 bits) and compresses a 27-letter family ≈195-fold; `x+y` is the record's advance model, its isotopism class is "isolinear"; `N_q(d)` is tabulated only for `q ≤ 13`. | S2243-11, S2243-18, S2243-24, S2243-46 | no |
| F2243-12 | **Existence and size.** Hall–Paige: a complete mapping exists iff the Sylow 2-subgroups are trivial or non-cyclic, so `Z_83` qualifies and the class is non-empty (the identity and every translation are members). It is huge but constrained: `≈2^304.3` members against `83! ≈ 2^413.9`, upper bound `≤2^368`; `|G| | z_n`; `z_n ≡ n (mod 2)` for abelian; `3 | z_n` when `n ≢ 1 (mod 3)`; hence `249 | z_83` and `z_83` is odd. Construction side: `Z_83` is **not sequenceable** (Gordon: abelian sequenceable iff binary, and 83 is odd), so no sequencing-based complete mapping exists, though it is terraced (Bailey) and harmonious, both of which do give one. **Exact rarity** (S2243-64): `s_n/(n!)² = e^{-1/2}n!/n^{n−1}`, i.e. a random *pair* of bijections of 83 labels has bijective pointwise sum with probability `2^{-109.6}`, so the orthomorphism class is `2^{304.3}` maps inside `83! = 2^{413.9}`; and for even `n` there are none at all, by `Σπ(i) ≡ n/2 (mod n)` — 83 being odd is exactly the condition that removes this obstruction. The object's other names: magic juggling sequences, and non-attacking semiqueens on a toroidal 83×83 board. The exact count is a **computer-search** number past `p = 7` (`z_7 = 19` implicitly by Euler, `z_9 = 225`, and `Z_9` was the smallest group without a theoretical proof until 2023), so the only handle at 83 is the asymptotic above and the `2^{-109.6}` density. | S2243-15, S2243-16, S2243-18, S2243-19, S2243-50, S2243-64, S2243-68 | no |
| F2243-13 | Which maps can be complete mappings, and how little parity constrains them: a complete mapping has **no 2-cycles** (a transposition is impossible); the identity and all translations are; in the polynomial language a complete mapping is a **complete permutation polynomial** (`f` and `f+x` both permute), and at 83 **no monomial of degree ≥ 2 is one** — `x^d` permutes only for odd `d`, while `x^d+x` is a binomial needing `d−1 ≡ 0 (mod 41)`, i.e. `d` even or `d = 1`. Both parities occur for odd order > 3, the class generates `Sym(F_q)` for `q ∉ {2,3,4,5,8}`, and a single `|K|`-cycle complete mapping exists for `p > 2`; so parity, sign and transitivity of the generated group carry no information. **Scope extension of S2243-20 (sixth sitting):** the only *quantitative* parity statement met in the step is the FHW one from that paper's Table 2 — for a group of order `n ≥ 7` with `n ≡ 3 (mod 4)` (so 83) the symbol parity of the Latin square `B_f` is `π(f)+1` and its row parity is 0, with the analogous column statement for the associated orthomorphism; it is a relation between the move and its square, not a filter on the move, since both parities of `f` occur. On cycle types, S2243-21's realisation theorem is asymptotic in `q` (`q ≥ q0(d,n,ε)`) and cannot be imported at 83, so it neither frees nor constrains a cycle-type census there. | S2243-20, S2243-21, S2243-22, S2243-4, S2243-36, S2243-47 | no |
| F2243-15 | Structured subfamilies at 83: 81 linear; 1,560 quadratic (index 2) with **every nontrivial cycle of length 41** and at most 3 fixed points; indices `{1,2,41,82}`. | S2243-18, S2243-23 | no |
| F2243-16 | Orthomorphism-graph bounds: `p−2 ≤ ω(G) ≤ n−2` with `p` the smallest prime divisor of `n`, so **`ω(Orth(Z_83)) = 81`**, attained by the 81 scalars `x↦ax`; inside `P(Z_p)` the scalars are the *only* complete set; a second complete set is Evans's open **Problem 5** and would give a non-Desarguesian projective plane of order 83; `ω = n−2` is known only for elementary abelian groups. Adjacency is `x ↦ θ(x)^{-1}φ(x)` bijective on normalized vertices; distinct orthomorphisms sit at Hamming distance ≥ 3 (attained for `q ∉ {2,5,8}`), and asymptotically almost all orthomorphisms are irregular (non-cyclotomic), so the structured families are the exception. **The 81 are also separated by distance** (S2243-66 Thm 6.1): an orthomorphism of `Z_p` other than `φ(x) = kx` differs from it in at least `log_K p + 1` values (`K = min{k,k^{-1}}`), i.e. at least 8 of the 83 labels for `k = 2`; so `ω = 81 = p−2` is attained by an *anticode*, and Cor. 6.2 adds that every non-identity complete mapping of `Z_83` moves at least `⌈log₂ 83 + 1⌉ = 8` labels (fixes at most 75), with `O(log p)` attained (Thm 6.3). | S2243-3, S2243-34, S2243-35, S2243-66 | no |
| F2243-18 | Carlitz: permutations of `F_q` are generated by `x^{q−2}` and affine maps, rank counts inversions, and **rank 0 iff affine**; moreover `⟨x+1, x^{q−2}⟩ = S_p` for `p ≡ 1 (4)` and `= A_p` for `p ≡ 3 (4)`, so at 83 the generators give exactly `A_83`. | S2243-9, S2243-10, S2243-13, S2243-40 | partly: the affine class is the record's AGL premise |
| F2243-19 | Combinatorially rank `k` is a Möbius map plus `k` transpositions of `P^1`, with `(0,∞) = x^{-1}∘x^{q−2}`; and with `s` moved points and `t` nontrivial orbits, `Crk ≤ s+t` (`s+t−1` if the last map fixes `∞`), a generic 83-permutation giving ≈86. The atomic case is explicit: Carlitz's `f_a = −a²(((x−a)^{q−2}+1/a)^{q−2}−a)^{q−2}` is the transposition `(0 a)`, of rank 3. The general ceiling is `3q/2` transpositions of the form `(0 c)`, hence **`Crk ≤ 9q/2 = 373` at 83** (trivial, against `[28,121]` for the mean), and rank 3 — the first rung containing a 2-cycle — is completely classified, canonical family `[0,1,β,x]` with `β ∉ {0,1}` (82 shapes) plus the 82 transpositions. | S2243-10, S2243-40, S2243-69 | no |
| F2243-20 | Rank is opposite to degree and weight: `Crk ≥ q−1−deg`; `Crk > q/(w+2)`; rank 1 gives `w ∈ {81,82}` at 83, rank 2 gives `w ≥ 72`; and at prime `q` the additive index degenerates to `{1, q}`, i.e. it only separates affine from non-affine (`AddInd = q` for every rank-1 map). The extremes at 83 are published: the maximum rank satisfies `(q−1)/δ ≤ C_M(q) ≤ (3q−7)/2` with `δ` the least integer `> 1` coprime to `q−1`, i.e. **`28 ≤ C_M(83) ≤ 121`** — so *every* permutation of 83 labels has a Carlitz description with at most 121 inversions, and a random one sits well inside that band. **The difference form** (S2243-63): if `f` and `f+g` are both permutations with `1 ≤ k = deg g < 82` and `f ∈ L_1` (associated map non-linear), then `nk + k(k−1)√q ≥ q − ν − n`, `ν = gcd(k,82)`, giving at 83 `n ≥ 41` for `k = 1`, `n ≥ 21` for `k = 2`, `n ≥ 7` for `k = 3` and nothing for `k ≥ 4`; dually, if `f + x^k` permutes with `gcd(k+1,82) = 1` then `k ≥ (83−n)/(n+3)` (`k ≥ 21, 17, 14, 10, 6, 3` for `n = 1, 2, 3, 5, 10, 20`). Consistently, Chowla–Zassenhaus–Cohen gives *no* complete mapping polynomial of degree `d` when `p > (d²−3d+4)²`, which at 83 covers only `d ≤ 4` — weaker there than the explicit floor of F2243-26, but a statement for every prime. The trap to record with it: when the associated map **is** linear (`α_n = 0`) there are complete mappings of Carlitz rank 4 for infinitely many `q`, so "low rank ⇒ not a complete mapping" is false; the dichotomy F2243-22 is the correct statement. | S2243-8, S2243-9, S2243-14, S2243-63 | no |
| F2243-21 | Low rank is nearly Möbius: agreement on ≥ `q−r` points; `⌊(q−n)/2⌋ ≤ |V_{f+x}| ≤ n+⌈(q+1)/2⌉` with exact `n=1,2` formulas; at 83, `n=1` gives `|V_{f+x}| = 42±1`, so no rank-1 map is a complete mapping. | S2243-11 | no |
| F2243-22 | Dichotomy: a complete mapping of `F_q` has linearity ≥ 44 or Carlitz rank ≥ 41 — at 83 "orthomorphism" and "short rank" exclude each other off the near-affine case. | S2243-11 | no |
| F2243-23 | Rank-1 cycle types at 83 are **exactly thirteen**: `83`, `42+41`, `28·2+27`, `21·3+20`, `14·5+13`, `12·6+11`, `7·11+6`, `6·13+5`, `4·20+3`, `3·27+2`, `82+1`, `41+40+1+1`, `2·40+1+1+1`. Rank 2 contains full cycles: at a prime field `P_2(x) = ((x+a_1)^{q−2}+a_2)^{q−2}−a_1` is a single `q`-cycle (6,806 at 83). **But the thirteen types cover ≈52.5 % of all permutations** (the `t=1` split case is 81 fixed points plus one 2-cycle, probability `1/2`), so the list is a weak filter, not a fingerprint. On the projective line the same ladder is rigid: degree 2 permutes `P^1(F_q)` only in even characteristic (none at 83), degree 3 at `83 ≡ 2 (3)` is only `X³`, degree 4 is one explicit family with 2,296 classes at 83. And "a rank-`k` map has ≤ `k+2` cycles" is **false** — the rank-3 transposition `(0 a)` has 82 cycles. | S2243-38, S2243-40, S2243-43 | no |
| F2243-24 | The reversed-Dickson family collapses at `p ≡ 11 (mod 12)`: conjecturally only `n ∈ {2, 2p, 3, 3p}`, and all four are proved to be linear `ax+1` with `a ∉ {0,1}`, hence each has exactly one fixed point and `R_n(0) = 1` for every member. At 83 this is four affine maps, already inside the excluded class. | S2243-37 | no |
| F2243-25 | Families that collapse at a prime field (this row now absorbs old F2243-7 and F2243-24): linearised polynomials are `F_p`-linear and form `GL(r,F_q)`, hence at `r = 1` just the 82 scalars `x↦ax`, which commute and fix 0; the reversed-Dickson family at `p ≡ 11 (mod 12)` is conjecturally four exponents and all four are proved to be linear `ax+1` with one fixed point and `R_n(0) = 1`; the trace family `x^t + γTr_{q^n/q}(x^k)` needs `gcd(t, q^n−1)=1` and at `n = 1` is the binomial `x^t + γx^k`, so F2243-4 governs it; the level-`k` "complete" families have `m = q+…+q^{n−1} = 0` at `n = 1` and reduce to `f = x`; and complete sets of MOLS built from permutation polynomials go through the same `C_82` shape lemma. The standing pattern: at a prime field the published exotic families *are* the small families — and the only level-81 object at 83 is the linear one unless Evans's open Problem 5 has a positive answer. | S2243-1, S2243-9, S2243-37, S2243-39, S2243-44, S2243-45 | no A fourth instance is structural rather than a collapse: the Gerike–Kyureghyan machinery for `x + γf(x)` (1-homogeneous `f`, line-invariant cycle structure, cycles of length ≤ `q`) needs `n ≥ 2`, and at `n = 1` there is only one line, the whole field, so it says nothing at 83. | S2243-1, S2243-9, S2243-37, S2243-39, S2243-44, S2243-45, S2243-58 | no |
| F2243-27 | **The group frame at degree 83 has no middle.** A solvable transitive group of prime degree `p` is `C_p ⋊ C_d` (one per `d | p−1`); a transitive group of prime degree is solvable or 2-transitive (Burnside); and the 2-transitive groups of prime degree are `A_p`, `S_p`, the `PSL_n(q) ≤ G ≤ PΓL_n(q)` families whose natural degree `(qⁿ−1)/(q−1)` equals `p`, and `PSL₂(11)`, `M₁₁`, `M₂₃`. At `p = 83` no projective prime occurs (`q+1 = 83` needs `q = 82`; `q²+q+1 = 83` has discriminant 329; `q³+q²+q+1 = 83` is 40 at `q = 3` and 85 at `q = 4`; `2⁶−1 = 63`, `2⁷−1 = 127`), so the transitive groups of degree 83 are **exactly `C_83`, `C_83⋊C_2`, `C_83⋊C_41`, `C_83⋊C_82`, `A_83` and `S_83`** — order at most 6,806 or containing `A_83`. **A single short cycle decides it** (Jordan's theorem, S2243-67): a primitive group of degree 83 containing a `p`-cycle with `p` prime `< 81` is `A_83` or `S_83`; and no affine group of degree 83 contains such a cycle, since its element orders divide 82 or are 83, so the only prime cycle lengths available are 2, 41 and 83. Hence one certified 3-, 5-, 7-, …, 79-cycle plus primitivity forces `A_83` outright. | S2243-51, S2243-52, S2243-53, S2243-67 | no |
| F2243-28 | **A terrace or harmonious generative story is refuted by noncommutation alone.** A sequencing of `G` gives a complete Latin square and a complete mapping; `Z_83` is not sequenceable (odd), but it is terraced (odd abelian; explicit terrace `(0,1,82,2,81,3,…)`) and harmonious, giving a quasi-complete square and a complete mapping respectively, and a sequencing yields only an almost transversal (near-complete mapping). If the letter selects the next step of such a sequence, every per-letter move is a translation `x ↦ x + b_i`, and translations commute, so the record's failed square excludes the whole construction — and the same one line excludes the isolinear `x + y` Latin square. **Third face of the same refutation** (S2243-65): `R`-sequenceability is equivalent — the paper says outright that "an R-sequence can be seen as an orthomorphism" — `Z_n` is `R*`-sequenceable for all odd `n > 5`, and the new odd cycle index satisfies `τ(Z_83) = 2` (least even `m` with `Tθ_1⋯θ_m` a full `|G|`-cycle for an involution `T` and orthomorphisms `θ_i`), so a full 83-cycle is reachable from exactly **two** orthomorphisms plus an involution. Every such construction again proceeds by differences `g_i^{-1}g_{i+1}`, i.e. translations in the abelian case. | S2243-50, S2243-65 | partly: the isolinear `x+y` reading is in F2243-10 |
| F2243-29 | **The multiplicative and exponential variants of the per-letter move are empty at 83, and the emptiness is structural.** A multiplicative orthomorphism (permutation `σ` with `x ↦ xσ(x)` also a permutation mod `n`) exists for **no `n > 2`**; an exponential one (`x ↦ x^{σ(x)}` bijective) exists exactly for `n ∈ {2,3,4}` and `n = 2p` with `p` odd and `p−1` squarefree, in which case their number is at least `(k+2)!3^{k+1}2^{n−2k−1}/(4(n−2)^{3·2^k−1})`. Both proofs are the rank inequality `R_n(ab) ≥ max{R_n(a),R_n(b)}` for `R_n(x) = gcd(x,n)` — the same mechanism as Hall–Paige — run mod `n` and mod `p−1`. At 83 (odd, prime, > 4) both families have **zero** members, so of the three combination laws only `x + θ(x)` has members at all; and since 83 is odd there is not even the even-`n` obstruction that kills the additive one (F2243-12). A companion lemma bounds what the *sum* of two moves can say in general (S2243-62 Lemma 4.1): every function `f` on a finite abelian group with `Σf(g) = 0` is the pointwise sum of two permutations, so "two moves add to something" is contentless — only the *bijective*-sum form (the orthomorphism condition) carries information. | S2243-62 | no |
| F2243-30 | **The per-letter condition in matrix form: an orthomorphism of an abelian group is a permutation matrix with exactly one `1` in every row, every column and every cyclic diagonal** (`g_k`-diagonal `= {(i,j) : g_i − g_j = g_k}`), i.e. a one-per-line condition on three families of 83 lines at order 83 — not just the two bijectivity constraints of F2243-13. The condition is **local and completion-free**: two labels sharing a difference `θ(x) − x = θ(x′) − x′` already refute it. Totals scale as `m·|G|`, and exact counts exist only as computer results past `p = 7` (`z_7 = 19`, `z_9 = 225`; the `Z_9` count had no theoretical proof before 2023), so "how many at 83" is not a literature number. | S2243-68 | partly (two-constraint form and parity in F2243-13; the diagonal family is new) |

Count: 25 items, unchanged at the cap. Four merges paid for the four new items: (a) old F2243-12 and
F2243-13 (count and congruences) became one item; (b) old F2243-18 and F2243-24 (Carlitz generators and
their generated group) became one; (c) old F2243-19 and F2243-20 (transposition model and the `s+t`
bound) became one, with the rank-3 transposition folded in; (d) old F2243-21 and F2243-25 (rank vs
degree and the additive-index degeneration) became one. The four new items are F2243-16 (orthomorphism
graph), F2243-23 (rank-1/rank-2 cycle types), F2243-24 (reversed Dickson) and F2243-25 (trace collapse).
Three further new facts were folded into existing rows rather than counted: the divisor rule into
F2243-2, the monomial cycle recursion and the 83-cycle translation into F2243-6, the Dickson fixed
point into F2243-8, and the Masuda–Zieve binomial classification into F2243-4. The first sitting's own
merge audit — Hermite/shape lemma, "degree almost always `q−2`", the Dickson criterion, the four
small-`n` congruences, "identity is a complete mapping" with "no 2-cycles", the three orthomorphism
distance facts — still stands.

**Third-sitting audit (still 25).** Three merges paid for three new items. (e) F2243-11 (Hall–Paige
existence) folded into F2243-12 (size), which now also carries the sequencing/terrace construction side;
(f) F2243-17 (Hamming distance, irregularity, adjacency rule) folded into F2243-16, since all three are
graph or neighbour facts; (g) F2243-7 (linearised ⇒ scalar) folded into F2243-25, which becomes the
single "families that collapse at a prime field" row together with reversed Dickson and the trace and
level-`k` families. The three new items are F2243-26 (the orthomorphism degree floor `[9,42]`), F2243-27
(the group trichotomy at degree 83) and F2243-28 (sequencing/terrace/harmonious at odd order). Three
further new facts were folded rather than counted: the degree-6 closure into F2243-3, the monomial 3 +
40 + 40 orbit shape and the Rédei family into F2243-6, and the `28 ≤ C_M(83) ≤ 121` bracket into
F2243-20. Row numbers 7, 11 and 17 are therefore absent from the table on purpose; nothing was renumbered
so that every earlier cross-reference in this note still resolves.

**Fourth-sitting audit (still 25).** One merge paid for one new item: (h) F2243-14 ("parity carries no
information") folded into F2243-13, the "which maps can be complete mappings" row, since both are statements
about the *class* rather than about a map; F2243-29 (the multiplicative/exponential emptiness) is the one new
row. Row 14 is now absent for the same reason as 7, 11 and 17, and no number was reused. Five further new
facts were folded rather than counted: the exact rarity and even-`n` vanishing into F2243-12, the distance-8
anticode and support-8 bound into F2243-16, the two-move difference inequalities and
Chowla–Zassenhaus–Cohen into F2243-20, Jordan's short-cycle theorem into F2243-27, and the R-sequence
identification with `τ(Z_83)=2` into F2243-28.

**Fifth-sitting audit (still 25).** One merge paid for one new item: (i) F2243-26 (the orthomorphism degree
floor `[9,42]`) folded into F2243-3, since both are the single question "what does degree cost at 83"; the
new row is F2243-30, the matrix/diagonal characterisation. Row 26 is now absent, like 7, 11, 14 and 17, and
no number was reused. Three further new facts were folded rather than counted: the exact small-order
orthomorphism counts into F2243-12, the `9q/2` ceiling and the rank-3 classification into F2243-19, and the
Rédei iterate ladder with Deng's criterion into F2243-6.

## Ideas

Fifteen ideas, none run. I2243-1…I2243-6 come from the first sitting; I2243-7…I2243-11 were added by
the second sitting — a fixed-label census, a thirteen-type cycle filter honestly priced at 52.5 %
coverage, a transposition test, a decodability count, and the bivariate local-permutation-polynomial
test. The third sitting adds two ideas that the group frame and the monomial orbit shape actually
license, and both are naming-free: computing the exact group generated by the certified relabellings
(I2243-12), and searching for the `3 + 40 + 40` partition a monomial rule would have to preserve
(I2243-13). It also extends I2243-8 with the Rédei short-cycle filter. The fourth sitting adds two:
an exact completion count for the orthomorphism reading (I2243-14), which replaces a heuristic with a
number, and a declared-naming degree audit of pairwise move differences (I2243-15), which is the
cheapest place the new rank–degree inequality can bite. The fifth sitting adds three, all drawn from the
diagonal form of the per-letter condition and from the Rédei ladder: the completion-free diagonal census
(I2243-16), the cycle-type collision count that prices how many letters a shape rule can carry (I2243-17),
and the marker as a possible point at infinity (I2243-18). Eighteen ideas in all.

| id | idea | prediction | cost |
| --- | --- | --- | --- |
| I2243-1 | **Fixed-point census of the observed map words.** For every closed or partly closed word the record already certifies (`NONABELIAN1058` lists 2,604 words through length 4 with ≥2 fixed labels; `COMMTRIM1761` gives 12 defined squares), record the *number* of fixed labels and compare with the forced counts: monomial 3, Dickson `D_3(x,1)` 3, Möbius ≤3, rank-1 42±1-adjacent, `k`-swap ≈ 83−2k, random ≈ 1. Fixed-label counts are invariant under any relabelling, which is why this test needs no naming. | If the moves are monomials or rank-1/2 maps, essentially every usable word has 1–3 fixed labels; a few-transposition rule puts them near 74–81. A word with, say, 20 fixed labels refutes every short algebraic family at once. | 90 min, no solver |
| I2243-2 | **Naming-free rank bound via `s+t`.** For each closed word compute `s` (moved labels) and `t` (nontrivial orbits); the published bound gives `Crk ≤ s+t`. Then ask whether the observed words are consistent with "rank ≤ 20" (short description) or sit at the generic ~85. | A short algebraic rule forces small `s+t` for every word; the record's long open paths (up to 6 arrows) and its many-moved-label words would then be a contradiction. | 45 min |
| I2243-3 | **Conjugacy menu test for the degree-≤5 list.** §1 shows the whole degree-≤5 menu at 83 is ≤ 85 maps and the Dickson closed cases ≤ 62. Test whether any certified word is *conjugate* to a member of that list (a cycle-type comparison, no naming, no fit). | A degree-≤5 or composition-closed-Dickson rule predicts every word's cycle type is in a small explicit set; a miss removes the whole degree/closed-Dickson corner at once. | 60 min |
| I2243-4 | **The 41-cycle fingerprint.** Build the 1,560 quadratic orthomorphisms at 83 from the published index-2 criterion (`a_0 ≠ a_1`, `χ(a_0)=χ(a_1)`, `χ(a_0−1)=χ(a_1−1)`) and record their cycle types; then ask whether any observed word has type `1^k 41^m`. | A cyclotomic rule of index 2 forces **every** nontrivial cycle to have length 41; the record's words with cycles of length 1 only, or with open paths, cannot be index-2 cyclotomic. | 75 min |
| I2243-5 | **The 44/41 dichotomy as a filter.** For each observed map, compute the maximum number of labels on which it agrees with a single affine map (linearity) and the best Möbius agreement; the published dichotomy says an orthomorphism-flavoured move must have one of them large (≥44) or rank ≥41. | If the moves are "orthomorphism + short rule", some word must be ≥44-points affine-like; if no word is, the orthomorphism reading of the per-letter move is dead even though the move itself may be fine. | 90 min |
| I2243-6 | **Rank 2 as the first unread rung.** Rank 2 costs ~38 bits, has a two-pole convergent, and its exact `V_{f+x}` formula is published. Enumerate the rank-2 shape under one declared naming and run the same 4/4 exact-gate preflight before any Eye call. | If the ladder is real, rank 2 should die at a *later* cell than 164 with the same kind of UNSAT; if it survives its gates and dies earlier, the ladder story is wrong. Note: this is a bigger key space than either earlier rung. | 3–4 h, needs its own freeze |
| I2243-7 | **Common-fixed-label census.** For the maps the record already certifies, take the intersection of the fixed-label sets over all eighteen window relabellings (restricted to labels where each map is defined) and compare with the forced values: monomials 3 (`{0,±1}`), every permuting Dickson 1 (`{0}`), every zero-constant-term polynomial at least 1, translations 0, rank-1 ≤ 3 but no forced one, rank-2 ≤ 5, random ≈ 0. Counts are invariant under any relabelling. | Dickson is currently the only non-abelian short family that survives Stage 2; if the intersection is empty, Dickson dies too and only the non-algebraic families remain. If it has exactly three labels, a monomial rule becomes the leading hypothesis. | 60–90 min, no solver |
| I2243-8 | **Thirteen-type filter for rank 1, honestly priced.** Compute the cycle type of every closed or partly closed word and ask whether it lies in F2243-23's list. Rank 1 is already excluded per phase by PROJECTIVE13; this is an independent, naming-free route that also applies to *products* (window relabellings), not just to single-letter moves. | Weak: the list covers ≈52.5 % of all permutations, so a match proves nothing and only a *miss* refutes — but a miss is decisive, and a word with, e.g., three 17-cycles or a 39-cycle cannot be one fractional-linear map. Report the miss rate, not the hit rate. The same pass carries the **Rédei** filter for free: a Rédei move at 83 has every cycle of length 1, 2, 3 or 6 (F2243-6), so a word with a 17-cycle or a 39-cycle is not a Rédei function at any exponent, and that is a second explicit family killed by the same cycle census. | 45 min |
| I2243-9 | **Transposition test for the orthomorphism reading.** Any complete mapping is 2-cycle-free (F2243-13). Compute the 2-cycle count of each certified word; any 2-cycle kills the reading "the per-letter move is an orthomorphism" outright, and combined with F2243-22 it also kills "orthomorphism with short rank" off the near-affine case. | The record's own mixing analysis puts moves at 3–5 transpositions, which would *have* 2-cycles: if that holds, the orthomorphism reading is dead and only the transversal/Latin-square reading of Stage 3 survives. A support filter comes free with it (F2243-16): a non-identity complete mapping of `Z_83` moves at least 8 labels, so any word moving exactly 4 or 6 labels is not one. | 30 min |
| I2243-10 | **Decodability accounting of the letter family.** For a per-letter family `{θ_a}` the reader recovers the letter from the card only if `a ↦ θ_a(x)` is injective at the relevant label `x`; count, per family shape, how many labels are degenerate (monomial 3, `x↦ax` all but 0, two-branch binomial 1 at 0, Dickson 1 at 0, translation 0) and compare with the record's flat glyph counts. | A monomial or Dickson rule makes one label (or three) carry no letter information at all, so ~1/83 of ciphertext symbols would be filler; flat counts plus 1,027 glyphs make that a ~12-symbol accounting the record can test without a decoder. | 90 min |
| I2243-11 | **Low-bidegree LPP test, the axis this corner actually leaves open.** Take the two-variable reading seriously: a per-letter rule is a Latin square, and a bidegree-`(2,2)` polynomial is a 57-bit description of 83 moves with no abelian or fixed-point obstruction. First step is *counting*, not fitting: solve the coefficient system for bidegree `(2,2)` over `F_83` (`9` unknowns, permutation conditions on 83 rows and columns) and see whether the solution set is small enough to enumerate; then test whether the certified relabellings can be products of such moves. | Every other family is excluded by an *algebraic* defect (abelian, or a forced common fixed label); this one has none, so a null result here would be the first real exclusion of the "short rule" idea as a whole. It also predicts a specific shape: a Latin square, so the moves cannot be arbitrary. | 4–6 h, needs its own freeze and a counting preflight |
| I2243-12 | **The generated-group audit, which is naming-free and decides the frame.** The eighteen certified relabellings are explicit maps of the 83 labels, so `G = ⟨F, G, …⟩` can be computed exactly (Schreier–Sims, seconds to minutes). By F2243-27 the answer is forced into six cases: `G` is intransitive; or `G` is one of `C_83`, `C_83⋊C_2`, `C_83⋊C_41`, `C_83⋊C_82` (order ≤ 6,806, all inside the affine class the record already excludes per phase); or `G ∈ {A_83, S_83}`. Report the orbit partition, `|G|`, solvability and whether the 44·41 failed-square structure of fact 34 is reproduced by the group itself. | If `G` is transitive and not affine, no "small group" story survives and the rule must be powerful enough to generate `A_83` — and then a 2- or 3-parameter family is *forced* to be a generator pair, which sharply constrains which 18 elements it may produce. If `G` is intransitive, the orbit partition is the thing to explain, and it is also exactly the input I2243-13 needs. | 60–90 min, no solver, no naming |
| I2243-13 | **The `3 + 40 + 40` monomial partition search.** A monomial (`x^d`) rule forces a very specific shape on the action: the three labels `{0, 1, −1}` are fixed by *every* move, and the remaining 80 split into exactly two 40-orbits (the elements of order 41 and those of order 82), i.e. the rule preserves the square/non-square split (F2243-6). So: choose a triple of common fixed labels (91,881 candidates), check the certified partial maps preserve the 3- and 80-point parts, then ask whether an 80-point part splits into two 40-blocks that every map respects. All of it is finite, exact and naming-free — the triple *is* the missing field structure. | If no triple works, every monomial rule (and with it the whole Legendre-binomial corner of F2243-4) dies at once. If exactly one triple works up to the 82→82 inversion, the search has *derived* the field naming from the maps, which no earlier step has done, and the bivariate test I2243-11 immediately becomes cheaper. | 45–75 min, no solver |
| I2243-14 | **Exact orthomorphism-completion count per certified move — replacing the 2-cycle heuristic of I2243-9 with a number.** For a certified partial bijection `π` on `d` labels, count the bijections of `Z_83` agreeing with `π` whose pointwise sum with `x` is also a bijection. That is a permanent of a 0/1 matrix with `d` prescribed cells, computable exactly by Ryser's formula in `O(83·2^83)` worst case — too slow directly, so the practical version fixes the `d` images and counts orthomorphism extensions of the remaining 83−`d` labels by the same permanent after deleting rows and columns (`d ≤ 8` in the record's words, and the count is then over `(83−d)!` permutations with a `(83−d)²`-entry constraint matrix). Report the count against the null `2^{-109.6}·(83−d)!`. | Orthomorphisms are `2^{-109.6}` of all pairs of bijections, so "the move happens to be an orthomorphism" is a `2^{109.6}` coincidence: a non-zero exact count with no room to choose is over a hundred bits of design evidence, and a zero is a clean refutation of the orthomorphism reading of that word — sharper than the 2-cycle test, which only uses one necessary condition. The distance-≥8 bound (F2243-16) already refutes every word of support 4 or 6, so the census should start with the words of support 8–20. | 60–90 min per family, no solver, no naming |
| I2243-15 | **Declared-naming difference audit of the moves.** With one naming fixed (the AFFINE17 chart is already on record), interpolate each certified move's polynomial and each pairwise difference `g = θ_b − θ_a` over `F_83`, recording `deg g`. The published inequality then forces a rank floor on the lower-rank member: `n ≥ 41` for `k = 1`, `21` for `k = 2`, `7` for `k = 3` (F2243-20), and `k ≥ (83−n)/(n+3)` in the dual form. | Because rank 0 and rank 1 are already excluded per phase, a certified pair whose difference has degree ≤ 3 forces *both* members to be high-rank maps — i.e. the "short algebraic rule" story and the "two moves differ simply" story become jointly impossible in that chart. If instead every pairwise difference has degree ≥ 4, the polynomial description of the move family is not short at all, which is the same conclusion from the other side. | 60–90 min, needs one declared naming, no solver |
| I2243-16 | **Diagonal census of the observed moves — the completion-free orthomorphism kill.** F2243-30 gives a *local* necessary condition: in an orthomorphism-shaped move no two labels share a difference `θ(x) − x`. For each certified partial move of support `d`, tabulate the `d` differences and count repeats. Random partial bijection predicts ≈`d²/166` repeats (about 0.5 at `d = 8`), an orthomorphism predicts exactly 0 for every `d ≤ 83`, and a repeat is a terminal refutation of that word's orthomorphism reading, unlike I2243-9's 2-cycle test which needs a cycle to close. | A repeat in any word kills the orthomorphism reading of that word outright; zero repeats across all words with `d ≥ 8` is `d`-dependent evidence of the kind the record can price, and it also feeds I2243-14's completion count with a hard zero. | 25 min, needs one declared naming (differences need labels as field elements), no solver |
| I2243-17 | **How many letters a cycle-shape rule can distinguish, computed from the published ladder.** S2243-70's §5 shows one-parameter families whose members share a cycle type; F2243-6 gives the Rédei monomial ladder, F2243-6 and F2243-23 the monomial and rank-1 types. Count, for each candidate family, how many of its members share a cycle type, and compare with the 27 (EN) or 30 (FI) letters the text uses: if two letters' moves are conjugate, the reader cannot tell them apart from the move, so the rule is unusable at that alphabet size. | Rédei's 2,624 maps at 83 collapse to at most `λ(84)=6`-length cycle data, so a Rédei letter rule can carry at most a handful of distinct letters — a decisive negative for any "one parameter per letter" Rédei story, obtained by counting rather than by fitting. | 40 min, no naming, no solver |
| I2243-18 | **The marker as the point at infinity.** Rédei/Möbius families act on `P^1(F_83)` — 84 points — and the record's eighteen windows each carry one extra distinct slot `c0`. Take the certified relabellings, adjoin `c0` as `∞`, and ask whether the resulting 84-point maps are of Rédei/Möbius type (the published `gcd(m, q−χ)=1` criterion plus §5's equality classes decide it exactly, at 84 points). | If the maps become Rédei/Möbius type only after adjoining `c0`, the marker is structural (a point at infinity) rather than metadata — a naming-free statement about `c0` that the record has never tested. If they do not, the extra point is decorative. | 45 min, needs one declared naming, no solver |

## Found, not read

Collected, not counted as sources and not used for any item:

- Hou, *Permutation polynomials over finite fields — a survey of recent advances*, FFA 32 (2015) — the
  canonical survey; ScienceDirect returned an HTML shell and no body.
- Topuzoğlu, *The Carlitz rank of permutations of finite fields: a survey*, JSC 64 (2014) — body
  paywalled; only the repository abstract was read (S2243-8).
- Aksoy et al., FFA 15 (2009) — body paywalled (S2243-7 is the abstract).
- Anbar–Odžak–Patel–Quoos–Somoza–Topuzoğlu, *… recent developments* (2018) — paywalled.
- Carlitz, *Permutations in a finite field*, Proc. AMS 4 (1953) — AMS served a bot wall.
- Lidl–Mullen, *Cycle structure of Dickson permutation polynomials*, Math. J. Okayama Univ. 33 (1991)
  — located in the Okayama repository and downloaded in the third sitting, but the 12-page PDF is a page-image
  scan with no text layer (pypdf yields 1,797 characters of running heads). Not read; its Theorem 2.1 is quoted
  verbatim in S2243-25, which is where the cycle formulas in this note come from. OCR is out of scope here.
- Shallue–Wanless, *Permutation polynomials and orthomorphism polynomials of degree six*, FFA 20
  (2013) — paywalled, but superseded for this note by the first author's open thesis (S2243-49), which contains
  the same classification (Table A.1) and the `q ≤ 27` bound; the journal's orthomorphism half (degree-6
  orthomorphism polynomials) is the one part still unread.
- Niederreiter–Robinson, *Complete mappings of finite fields*, J. Austral. Math. Soc. 33 (1984) —
  behind the `q−3` bound and the binomial threshold; paywalled.
- Müyesser–Pokrovskiy, *A random Hall–Paige conjecture*, Invent. Math. 240 (2025) — open PDF exists
  but the paper was not needed once S2243-16 supplied the count.
- Das, *The number of permutation polynomials of a given degree*, FFA 8 (2002) — permanent formula for
  `N_p(p−2)`; only the zbMATH review was seen.
- Gerike–Kyureghyan, *Permutations on finite fields with invariant cycle structure on lines* (DCC 88, 2020)
  — **stale entry, corrected in the fifth sitting**: this is S2243-58, read in full in the third sitting.
  The line above claiming it was "not opened beyond its title" was a duplicate created in the first
  sitting before the paper was found under its open-access DOI; it is retained here only so the correction
  is visible rather than silent.
- Çeşmelioğlu–Meidl–Topuzoğlu, *Permutations of finite fields with prescribed properties*, J. Comput.
  Appl. Math. 259 (2014) 536–545 — **the closest unread neighbour**, because it is the one paper that
  treats Carlitz rank *and* cycle decomposition together (§4 "Dispersion and cycle structure", §5
  "Permutations of Carlitz rank"). ScienceDirect served its bot wall (`ATN-20` error page) in the fifth
  sitting; no body, no abstract beyond the outline. Fifth ScienceDirect wall of this step.
- Qureshi–Panario, the primary of the Rédei cycle structure — quoted in full inside S2243-70 (its
  Corollaries 4.8–4.9 are transcribed there), so the primary itself was not opened.
- Deng, *Isomorphic digraphs from affine maps of finite cyclic groups* (2013) — the source of the iterate
  criterion used as S2243-70's Prop. 2.1; cited, not opened.
- Neumann, *Primitive permutation groups containing a cycle of prime power length* — still unread (see the
  earlier entry); unchanged this sitting.
- *A recent survey of permutation trinomials* (AIMS Math. 8, 2023) — PDF downloaded; its families are
  over `F_{q²}` and `F_{q³}`, so at prime 83 it supplies nothing the binomial survey did not.
- Evans, *Orthomorphism Graphs of Groups* (Springer LNM 1535, 1992) — the book; the two open
  Australasian J. Combin. papers above (S2243-34, S2243-35) carry the definitions and the theorems.
- Hou, *Permutation polynomials over finite fields — a survey of recent advances*, FFA 32 (2015) — still
  unread; ScienceDirect served an HTML shell on a **fourth** attempt in the fourth sitting.
- Shallue–Wanless, *Permutation polynomials and orthomorphism polynomials of degree six*, FFA 20
  (2013) — paywalled; superseded here by the first author's open thesis (S2243-49) for the permutation half,
  but its **orthomorphism** half is still unread (see the note on Niederreiter–Robinson below, whose degree-≤5
  complete-mapping list the thesis says is reproduced there).
- Niederreiter–Robinson, *Complete mappings of finite fields* (1984) — still unread; behind the `q−3`
  bound and the binomial threshold.
- Masuda–Zieve's own computer data and the Laigle-Chapuy count `T` — seen only as citation.
- *Permutation polynomials of degree 8 over finite fields of odd characteristic* (arXiv 1905.04202) —
  **correction**: the second sitting discarded this on a search snippet that seemed to claim degree-8 PPs
  exist when `q ≡ 1 (mod 8)`, which would contradict the divisor rule. The snippet was misread; the paper's
  theorem is `q ≤ 31` and `q ≢ 1 (mod 8)`, consistent with the divisor rule. It is now read in full as
  S2243-57. The rule (never build on a snippet) was right; the judgement was wrong and is corrected here
  rather than silently deleted.
- *Permutation polynomials over finite fields from low-degree rational functions* (arXiv 2503.20982) —
  snippet only; its rational-function language is the closest unread neighbour to the rank ladder.
- *Cycle structures and parities of linearized permutation polynomials* (BCZ 2026, mmrc.iss.ac.cn) —
  title only; would give the parity criterion for linearised maps, irrelevant at `r = 1`.
- Çeşmelioğlu–Meidl–Topuzoğlu, *On the cycle structure of permutation polynomials*, FFA 14 (2008) —
  the journal version of what S2243-38's thesis contains; the thesis was read instead.
- Evans, *Orthomorphism Graphs of Groups* (Springer LNM 1535, 1992) — reached only as a citation.
- Neumann, *Primitive permutation groups containing a cycle of prime power length*, Bull. LMS 7 (1975)
  298–299 — met as the citation for the prime-power extension of Jordan's theorem (S2243-67); only the
  extract page was seen and it is paywalled, so the prime-power version is recorded as *not read* and only
  the prime version of the theorem is used.
- Ferraguti–Micheli, the papers the third sitting tried for the complete-mapping side of the rank ladder —
  no arXiv record matches by title and no open body was served; not counted, not used.
- *Permutation polynomials over `Z_n` and T-quaternion rings*, arXiv 2608.09136 — abstract only; at a prime
  modulus it reduces to the field case already covered, so it was not read for credit.

## Five-line summary

1. This step read what algebra says about permutations of 83 points that have short descriptions, and ran
   nothing on the eyes; the count is 70 documents read, 25 items and 18 ideas.
2. No readable text appeared, because nothing was decrypted and no glyph was measured; the only
   computations run were two small enumerations auditing a published claim at `q = 5` and `q = 7`.
3. The main negative is now a closed menu in two currencies. In degree: at 83 no permutation polynomial has
   degree 2, 4, 6 or 41, the whole degree-≤6 menu is 85 maps, so *every* complete mapping of degree ≤ 8 is
   affine (degree 7 is excluded by a 2025 classification, degree 8 by the degree-8 theorem) while degree 42
   already has a non-affine example — the non-affine orthomorphism floor is `[9,42]`. In rank:
   `28 ≤ C_M(83) ≤ 121` against the trivial ceiling 373, and orthomorphism plus rank below 41 is impossible
   off the near-affine case; a move that differs from another by a constant forces rank ≥ 41, and the
   multiplicative and exponential "combine the label with itself" laws have **no** members at 83 at all.
   In the combine-with-the-label-again currency the condition has a third constraint the note lacked:
   an orthomorphism is a permutation matrix with one `1` on every row, column **and cyclic diagonal**, which
   is local, so any two labels sharing a difference already refute that move's orthomorphism reading.
4. The main positive is the frame: a transitive group of degree 83 is one of only six groups, and by
   Jordan's theorem one certified 3-cycle (or 5-, 7-, …, 79-cycle) plus primitivity already forces `A_83`,
   while the affine groups contain no prime cycle length but 2, 41 and 83; the surviving short-description
   class (a bivariate local permutation polynomial, 57 bits at bidegree `(2,2)`) is the only one that can
   generate such a group without an abelian or fixed-label defect, and the one-parameter rules that do not
   commute (Rédei-type) are *blind* across a divisor class, so they cannot carry 27 letters.
5. The best next step is still I2243-12: compute the exact group generated by the eighteen certified
   relabellings, because the trichotomy plus Jordan's theorem turns that one computation into a decision
   between "intransitive", "affine" and "`A_83`/`S_83`", it needs no naming, and its orbit partition is also
   the input I2243-13 needs. The cheapest *new* test is I2243-16, the diagonal census, at 25 minutes.

## Clock, receipts and limits

Seven sittings, all stamped with `date -u`. **Sitting 1**: started 03:38:56, samples at 03:40:19,
03:43:47, 03:46:55, 03:47:57, 03:50:56, 03:54:06, 03:55:09, 03:55:48 and 03:57:07, closing about 04:04
(the receipts in `results/gather_2243_20261202/` are stamped 04:02–04:04). **Sitting 2 (continuation)**:
started 04:05:58 after reading the first sitting's note and `git log`; samples at 04:06, 04:09, 04:11,
04:12, 04:14, 04:15, 04:16, 04:20, 04:21, 04:22, 04:23, 04:27, 04:28, 04:31, 04:35; it closed at the
stamp recorded in `results/gather_2243_20261202/CLOCK2.json`. **Sitting 3 (continuation 2)**: started
04:34:55 after re-reading the note and `git log -3`; samples at 04:34:55, 04:42:03, 04:46:01, 04:48:59,
04:51:39 and the close stamp in `CLOCK3.json`; thirteen further documents, no re-reading of a
summarised body. **Sitting 4 (continuation 3)**: started 04:53:57 by reading this note and `git log -3`;
samples at 04:53:57, 04:54:38, 04:58:50, 05:00:35, 05:04:36 and 05:06:22 (the last two recorded in
`CLOCK4.json` with the session delta); six further documents plus one abstract-only check, no re-reading
of a summarised body. **Sitting 5 (continuation 4)**: started 05:08:53 by reading this note and `git log -3`;
samples at 05:08:53, 05:11:55 and 05:16:21, with the close stamp in `CLOCK5.json`; three further documents
read (one body, one HTML body in part, one CC-BY body) and five places confirmed still walled.

**Split (corrected in the seventh sitting): about 61 minutes of reading clock against 70 distinct documents, and about 54 minutes of writing, checks and receipts**, across seven
sittings. Sitting 1 contributed ~20 minutes of reading over 33 documents; sitting 2 ~37 minutes over 15
further documents and the re-read of one already-counted source (arXiv 2503.20982, S2243-5, whose
Lemmas 2.2–2.4 were read this time; its scope is extended, its source count is not); sitting 3 ~20 minutes
over 13 further documents; sitting 4 ~8 minutes of reading over six documents, with the remaining time in
the sitting spent opening and closing the six paywalled or text-less items listed above and checking four
recent arXiv records that turned out to be Drinfeld-module papers rather than Carlitz-rank ones; sitting 5
~18 minutes of reading over three documents (S2243-68 body, S2243-69 HTML body in part, S2243-70 body) plus
five wall checks; sitting 6 ~9 minutes spent finding and checking three arXiv records that turned out to be
S2243-9, S2243-20 and S2243-21 already in the table, plus the one unrecorded Table 2 entry quoted from
S2243-20, after `export.arxiv.org`'s API returned 403 and the listing search was used instead. Total for the
step: **70 distinct documents read for credit**. The sitting-level minute figures above are kept as the
estimates they are; the step's *total* reading time was corrected downwards in the seventh sitting from
"about 112 minutes" to **about 61 minutes**, because the sitting estimates were bounded by nothing and their
sum exceeded the step's whole wall clock (see the seventh-sitting section).

The brief's 110-minute reading floor was therefore **not met** (about 61 minutes), and the earlier sentence
that declared it met "on the clock" is withdrawn. The floor was not missed by idling or by failing to look:
thirty-three documents were read in the first twenty-four minutes and seventy in total, at machine reading
speed, and the brief forbids padding to a floor. It was missed because the remaining named sources closed:
by the third sitting every source still on the list was paywalled or a text-less scan, and by the fifth the
same places had been re-attempted and closed again (Hou's survey, a fifth wall; Niederreiter–Robinson;
Shallue–Wanless's orthomorphism half; Evans's LNM 1535; Lidl–Mullen's page-image scan, now joined by
Çeşmelioğlu–Meidl–Topuzoğlu 2014). The fifth sitting's reading time went where something was still open —
three papers that between them changed three rows and produced three ideas — rather than to a sixth attempt
at a wall. The sixth sitting chased three arXiv records that were already in the table, and the seventh found
its window closed before any new open candidate could be read, so it audited the clock instead. That is
recorded rather than hidden, because a later step should not repeat either the search or the arithmetic.
The five that were re-attempted are Hou's survey (FFA 32, 2015), Niederreiter–Robinson (1984),
Shallue–Wanless (2013), Evans's LNM 1535 and Lidl–Mullen (Okayama 1991, a page-image scan with no text
layer), together with the Ferraguti–Micheli complete-mapping papers; all returned shells, walls or nothing.
The one source that could still be read openly — the primary of the degree-6 odd-characteristic
classification (Dickson 1896–97) — has no accessible body either. What the second sitting gained instead is
a whole unread axis (the two-variable / Latin-square reading), which is worth more to the record than
another survey section.

Item count **25**, unchanged at the cap, with nine merges in total paying for nine new items (see the
audits under the Information table). Idea count **18**. Source count **70**.

Two computations were run, both arithmetic audits of published statements and neither touching the eyes:
the level-completeness enumeration at `q = 5` (3,125 functions, 5 solutions, all affine) and at `q = 7`
(823,543 functions, 7 solutions, all affine). Scripts and outputs are
`results/gather_2243_20261202/audit/level_complete_q5.py`, `…_q7.py` and their `.out` files. Nothing else
was computed: no glyph was counted, hashed, fitted or rendered, no ciphertext file was opened, no solver
was called, and no ledger, map, README, AGENTS or lane-1 file was edited.

Overlap check against the repository's own untested list: none of `GATHER_2239`'s fourteen unqueued
ideas is a cycle-type, fixed-point, degree-menu, cyclotomic-orthomorphism, Carlitz-rank or Latin-square
test, so I2243-1 … I2243-11 are not duplicates of a queued item. The nearest ledger neighbours remain
`1163-DICKSON19` and `1163-COSET17` (both UNRUN, both supplied here with the algebra they lacked) and
EF1247-POWER (cycle shape, UNPOWERED on partial maps). The bivariate axis of Stage 5b has no ledger row
at all, and the two fourth-sitting ideas are also new to the ledger: no row tests an orthomorphism
*completion count* of a partial map (I2243-14) or the degree of a pairwise move difference (I2243-15).

All bulk downloads (PDFs, HTML shells, extracted text dumps) were deleted at closeout. The retained
extracts are `results/gather_2243_20261202/EXTRACTS_2243.txt` (sitting 1), `EXTRACTS_2243_S3.txt`
(sitting 3), `EXTRACTS_2243_S4.txt` (sitting 4), `EXTRACTS_2243_S5.txt` (sitting 5: Evans's Lemma 2.1
and small-order counts, and 2009.08612's `9q/2` remark) and `EXTRACTS_2243_S6.txt` (sitting 6: the three
duplicate arXiv identifications and Bors–Wang's Table 2), the two audit scripts and their outputs, and
the machine-readable tables `SOURCES.json` (33, sitting 1), `ITEMS.json` (25, sitting 1), `IDEAS.json`
(6, sitting 1), `SESSION2.json` (sitting 2's deltas), `SESSION3.json` (sitting 3's), `SESSION4.json`
(sitting 4's, with the six closed items and the four off-topic checks), `SESSION5.json` (sitting 5's
three sources, one new item, three ideas and five wall checks), `SESSION6.json` (sitting 6's duplicate
audit: no new source, no new item, one scope extension) and `SESSION7.json` (sitting 7's clock audit: the
corrected split, no new source, no count change). `CLOCK.json` to `CLOCK7.json` are the seven
sittings' stamps. Sitting 7 produced no extract file, because it read no source: its only artefact is the
correction recorded in this note and in `SESSION7.json`.
