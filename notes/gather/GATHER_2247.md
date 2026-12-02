# Step 2247 · Carlitz rank 2 and the one-variable primaries behind the short-description rungs

Reading only. Nothing was tested, measured, fitted or run; no glyph was counted and nothing on the eyes was
touched. The start was `2026-12-02T07:01:56Z` (`date -u`); the clock was checked before every stage.

**The headline is a record result, not a cipher result.** Step 2243 credited, as *bodies*, every primary this
step was sent to read: the rank-2 paper itself (S2243-14), the degree-7 classification (S2243-56), the Rédei
cycle-structure pair (S2243-55, S2243-70), the degree-8 classification (S2243-57) and the three prime-degree
group papers (S2243-51, -52, -53). Under this step's own rule — *a further section of a credited body is not a
source* — stages 1–4 could add no new source from those. Stage 0 therefore did not stop the step (the rank-2
primary's own reference [1], the enumeration paper, is still unreachable), but it did change what stages 1–4
could be: not first readings, but **verifications with arithmetic**, in four places where the record's own
numbers turn out to be miscounted or mis-scoped. Four corrections and one exact count came out of it:

1. **The rank-2 rung costs `2^25.47`, not `2^31.9`.** The parameter space of the published normal form is
   `(q−1)²q² = 46,321,636` at 83, and the parameter tuple is recoverable from the map, so that is the exact
   number of rank-2 permutations of `F_83` (arithmetic, §1.4). F2243's `2^31.9` is `q²·|PGL(2,83)|`, an
   upper bound that is loose by a factor 85.
2. **The degree-≤5 menu is 85 *polynomials*, not 85 moves.** Each contributes its linear-transformation
   orbit, and the group has order `46,321,636`; the 82 nonzero `a` fall into only two linear classes, so the
   degree-≤5 family at 83 is **five orbits totalling `48,016,330 ≈ 2^25.5`** permutations, and the "6.4 bits"
   row counts 85 polynomials of which 5 are linearly inequivalent (§3.3).
3. **The Rédei family is 2,624 maps exactly, in two different groups, and its cycles are not "all ≤ 6".**
   The square-`a` branch is a `C_40` whose cycle types *are* the monomial ones; only the non-square branch is
   the `C_24`-shaped family with cycle lengths in `{1,2,3,6}`. At 83 a Rédei move can have 8-cycles, 20-cycles
   or a 40-cycle (§2.3).
4. **"Every composition-closed short family is abelian" is not a theorem** — `PGL(2,83)` is composition-closed
   and non-abelian — and the record's failed-square certificate only bites families in which *all* pairs
   commute, which is a much smaller class than "short" (§4.3).

Nothing readable appeared, because nothing was decrypted.

## Stage 0 · the record check

Greps over `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md` and `notes/gather/*.md`:

| term | where it appears | held? |
| --- | --- | --- |
| `Carlitz` (rank) | only `GATHER_2243` (plus one unrelated "Carlitz compositions" row, S2237-39) | yes, 2243 |
| `two-pole`, `convergent` | only `GATHER_2243` (§4, F2243-19/20, I2243-6) | yes, 2243 |
| `Redei` / `Rédei` | only `GATHER_2243` (§6d, F2243-6, S2243-55, S2243-70) | yes, 2243 |
| `permutation polynomial` | only `GATHER_2243` (Stage 1–2, S2243-1…) | yes, 2243 |
| `permutation binomial` / `trinomial` | `GATHER_2243` (F2243-4) and `GATHER_2246` (S2246-29) | yes |
| `primitive group of degree 83` | only `GATHER_2243` (F2243-27, Stage 6b) | yes, 2243 |

So there is **no second note** on any of these axes: 2243 is the only place the record has looked, and it looked
properly. Reading S2243-14 in `GATHER_2243` gives the exact citation of the rank-2 primary:

> S2243-14 · Alves Oliveira–Brochero Martínez, *Permutation polynomials with Carlitz rank 2*, arXiv 1912.04653 ·
> body · `ω(f)` for rank 1 and rank 2; `Crk ≥ q−deg−1`.

Its own reference list (read this sitting) is [1] Aksoy–Çeşmelioğlu–Meidl–Topuzoğlu 2009, [2] Carlitz 1953,
[6] Dickson 1896, [8] Gómez-Pérez–Ostafe–Topuzoğlu 2014, [18] Topuzoğlu's survey. Of these, [1] is held only as
an **abstract** (S2243-7) and [18] only as an abstract (S2243-8); [2] and [6] are held only through secondary
bodies. Because [1] is the enumeration paper — the one place the exact rank-2 count could be published — the
stop condition ("stop if the rank-2 primary and all its references are already held") is **not** met, and
stage 1's counting question is genuinely open. It is also genuinely blocked: see "Found, not read".

## Stage 1 · the rank-2 primary

### 1.1 Normal form and the two-pole convergent

The representation (S2247-1, eq. (1)–(5)) is
`P_n = (…((a₀x+a₁)^{q−2}+a₂)^{q−2}…+a_n)^{q−2}+a_{n+1}` with `a₀,a₂,…≠0`; the polynomial is *also* the finite
continued fraction

```
            a_{n+1} + 1/(a_n + 1/(a_{n-1} + … + 1/(a_0 x + a_1)))
```

whose `n`-th convergent is the fractional-linear `R_n(x) = (α_{n+1}x+β_{n+1})/(α_n x+β_n)`, with
`α_k = α_{k−1}a_k + α_{k−2}`, `β_k = β_{k−1}a_k + β_{k−2}`, `α₀=0, α₁=a₀, β₀=1, β₁=a₁`. The **pole set** is
`O_n = {−β_i/α_i : i = 1…n} ⊂ P¹(F_q)`, and `f = R_n` off `O_n`. `n = 2` is therefore *two poles*: a
degree-2 fractional linear approximation with two patched values. The same construction, with the same
`α,β` recursion and the same convergent form, is set up independently for even characteristic in S2247-5 §2
(continued-fraction notation `[a_{m+1},…,a₁+a₀x]`, `R_k = (α_{k+1}x+β_{k+1})/(α_kx+β_k)`), so the two-pole
convergent is a property of the Carlitz form and not of odd characteristic. The explicit two-pole form (eq. (7), in the
chart `a₀ = 1`) is the cleanest statement in the paper:

```
g(x) = (x + a₁)/(a₂x + a₁a₂ + 1) + a₃          for x ∉ {−a₁, −a₁ − 1/a₂}
g(−a₁)               = 1/a₂ + a₃
g(−a₁ − 1/a₂)        = a₃
```

So a rank-2 permutation is a Möbius map with **exactly two** values changed — the second pole is turned into the
value `a₃`, and the point where the Möbius map takes the value `a₃` is turned into `1/a₂ + a₃` (the Möbius map's
value at infinity). The same picture in the cryptographic literature is "the inverse function with the images of
0 and 1 swapped" (S2247-5, even characteristic, rank 2), which is how the AES-adjacent work reads the class.

### 1.2 What the map remembers

Two distinct Möbius maps agree at at most 2 points, and `f` agrees with `R₂` on `q−2 = 81` points at 83, so the
Möbius part is unique; the deviation set is exactly `{−a₁, −a₁−1/a₂}`; the *second* of those two is the pole of
the Möbius part, so the pair is ordered; and `a₃`, `1/a₂`, `a₀` then follow from the two values and the pole
gap. **The tuple `(a₀,a₁,a₂,a₃)` is therefore recoverable from the permutation** (labelled *argument*, not a
source statement; it is what makes the next count exact rather than an upper bound). The argument needs
`q−2 > 2` common points, and it fails at `q = 5`, where the tuple count `(q−1)²q² = 400` exceeds `5! = 120` —
a small-field artefact, consistent with the proof needing `q ≥ 7`.

### 1.3 Cycle and fixed-point structure

* **Full 83-cycles exist.** Corollary 2.3.9 of the thesis behind S2243-38 (repeat of F2243-23): for a prime
  field, `((x+a₁)^{q−2}+a₂)^{q−2} − a₁` is a single `q`-cycle for arbitrary `a₁` and `a₂ ≠ 0`; at 83 that is
  `83·82 = 6,806` explicit full-cycle rank-2 maps. So the cycle-type filter that kills monomials (max 40) and
  the non-square Rédei branch (max 6) **cannot** kill rank 2.
* **At most 4 fixed labels** (*arithmetic*): on the 81 non-pole points `g(x) = x` is a quadratic, so at most 2
  fixed points there, plus at most the 2 poles. F2243's "≤ 5" and I2243-7's "rank-2 ≤ 5" are loose by one.
* Two deviations from a Möbius map is the only structure the class forces; there is no cycle-length bound.

### 1.4 The exact number of rank-2 permutations of `Z_83`

*Arithmetic on the published normal form, with §1.2 supplying injectivity.* Parameters: `a₀ ∈ F*` (82),
`a₁ ∈ F` (83), `a₂ ∈ F*` (82), `a₃ ∈ F` (83), and every tuple is a permutation because each step is a
bijection. So

> `N₂(83) = 82 · 83 · 82 · 83 = 82² · 83² = 6,724 · 6,889 = 46,321,636 ≈ 2^25.47`.

For comparison, the rank-≤1 class is `PGL(2,83)` exactly — every non-affine Möbius map has exactly one pole in
`F_83`, and patching it gives a rank-1 permutation — so

> `N₁(83) = 83 · (83²−1) = 83 · 6,888 = 571,704 ≈ 2^19.13`,  `N₁ + N₂ = 46,893,340 ≈ 2^25.48`.

Both are exact, and the two classes are disjoint (§1.2: rank 2 has two deviations, rank ≤1 has at most one).
F2243's table gives `rank ≤ 1 ≲ 47,451,432` (= `83 · |PGL|`) and `rank ≤ 2 ≲ 2^31.9` (= `83² · |PGL|`); the
true values are 83× and 85× smaller. The published enumeration (S2243-7's paper, by Stirling numbers of the
first kind) would confirm `N₂`; it could not be reached (see "Found, not read"), so the number above is
**derived here and not published**. A curious coincidence worth one line: `N₂` and the order of the group
`{x ↦ s·f(tx+u)+v}` of linear changes of variable are the same expression, `(q−1)²q²`.

**The class factors, and the factorisation is the useful form.** S2247-5 Prop. 3.2 shows that for rank
`m ≥ 2` every Carlitz-form permutation is *affine equivalent* to the normal form
`[0, b_m, …, b₃, 1, x]`, i.e. one may take `a_{m+1} = 0, a₂ = 1, a₁ = 0, a₀ = 1` and keep only `m−1`
parameters. At `m = 2` that is **one** parameter `b₂ ∈ F_q`. *If* distinct `b₂` give inequivalent forms — the paper
constructs the reduction but does not state that uniqueness — then (*arithmetic*) the 46,321,636 rank-2 maps
split into `q = 83` affine-equivalence classes of `46,321,636/83 = 558,092` maps each, with a stabiliser of
order 83. In that reading the rung is "83 shapes × 558,092 affine placements", not 46 million independent
keys, which is what would make I2243-6's enumeration affordable; the uniqueness of `b₂` is the step a later
step should verify before relying on it.

### 1.5 The weight bound, recomputed

Theorem 3.3 of S2247-1: for odd `p` and `Crk(f) = 2`,
`ω(f) ≥ q − q/p − √(3p/2 − 39/16) + 1/4`. At `q = p = 83` the radical is `√122.0625 = 11.0482`, so
`ω ≥ 82 − 11.0482 + 0.25 = 71.2018`, i.e. **`ω ≥ 72`** — F2243's "≈ 72" is right. The sharp form is Corollary
3.4: `ω ≥ q − q/p − 1 − ν_p` with
`ν_p = max_{γ∈F_p\{1}} #{1 ≤ i ≤ p−2 : γ^{i+1} = i(1−γ)+1}`, `0 ≤ ν_p ≤ √(3p/2−39/16) + 5/4`; the bound is
attained (Remark 3.5), and `ν_p` is **open**. At 83 that means the minimum weight is `81 − ν_83`, so
`ν_83 ∈ [0, 12]` by the general bound and `ν_83 ≤ 9` because `ω ≥ 72` is already proved. The extremal shape is
explicit for `p = 11` (Example 3.6): `f_n(x) ≡ ((2−x)^{11ⁿ−2}+1)^{11ⁿ−2} − 8`, weight `11ⁿ − 11^{n−1} − 4`,
`ν_11 = 3`. The rank-2 polynomial description is therefore dense: at most 10 zero coefficients of 81, about 460
bits — the same "the polynomial always looks dense" point F2243-20 makes, now with the exact slack named.

### 1.6 Which rank-2 facts can and cannot commute

`crk(f∘g) ≤ crk(f) + crk(g)` (compose the two representations), so the rank-≤2 class is **not** closed under
composition — a product of two rank-2 maps can need 4 inversions. It contains non-commuting pairs: the rank-1
subclass is the patched Möbius family, whose Möbius parts generate the non-abelian `PGL(2,83)` (order 571,704),
and two non-commuting Möbius maps still differ somewhere in `F_83` after patching (83 points vs at most 4
exception points). So rank 2 *can* carry the record's failure of commutation; the abelian families cannot.

## Stage 2 · Rédei functions

Everything 2243 states is confirmed; three of its sentences need correcting and one number becomes exact.
Sources: S2247-3 (repeat), S2247-4 (new), S2247-6 (new).

### 2.1 Definition, criterion, cycle formula (repeat, with the statements pinned)

For odd `q`, `a ∈ F_q`, write `(x+√a)^m = N(x,a) + D(x,a)√a` and set `R_{m,a} = N/D` on `P¹(F_q)`. Then
(S2247-4 §1, quoting S2247-4's reference [20]):

* `R_{m,a}` permutes `P¹(F_q)` **iff `gcd(m, q−χ(a)) = 1`**, where `χ(a)` is the quadratic character; the
  underlying theorem is the graph theorem for multiplication-by-`m` on `Z_{q−χ}`: with `q−χ = νω` the
  `m`-decomposition, the graph is `⊕_{d|ω} (φ(d)/o_d(m)) × Cyc(o_d(m), T_ν(m))`, so cycles come only from the
  `m`-coprime part and a permutation is the case `ν = 1` (S2247-9 Thm 1, quoting the 2015 paper);
* the decomposition is `((1+χ)×{•}) ⊕ ⊕_{d | q−χ} {φ(d)/o_d(m) × Cyc(o_d(m))}`;
* `#Fix(R_{m,a}) = gcd(m−1, q−χ) + χ + 1`; `0` and `∞` are always fixed, and for `χ = 1` so are `±√a`;
* the cycle structure depends only on `χ(a)` and `m`, never on `a` itself;
* **if `R_{m,a}` and `R_{m,b}` are permutations with `χ(a) = χ(b)`, they are distinct functions**;
* `R_{m,a} ∘ R_{n,a} = R_{mn,a}`, and `R_{m,a} = R_{n,a}` iff `m ≡ n (mod q−χ(a))` (S2247-3, Remark 3.5 —
  this is the one statement 2243's rows did not carry).

### 2.2 The exact size and the two slices

*Arithmetic.* At 83, `q−χ = 82 = 2·41` for squares and `84 = 2²·3·7` for non-squares, so `φ(82) = 40` and
`φ(84) = 24` exponents per `a`, times 41 square and 41 non-square values of `a`:

> `41·40 + 41·24 = 1,640 + 984 = 2,624` distinct Rédei permutations of `P¹(F_83)`, `≈ 2^11.36`.

F2243-6 says "at most 2,624"; with the two distinctness statements above it is **exactly** 2,624. The family is
not "a `C_24`": it is 41 copies of the cyclic group `(Z/82)* ≅ C_40` (squares) and 41 copies of the abelian
group `(Z/84)* ≅ C_2×C_2×C_6` of order 24 (non-squares). Composition is closed **within** a copy (fixed `a`);
across different `a` the published law says nothing and the composite is not of Rédei form.

### 2.3 The cycles at 83, and the correction

The cycle lengths are the orders `o_d(m)` for `d | q−χ`. For squares, `d | 82`, so every length divides
`λ(82) = 40`; for non-squares, `d | 84` and every length divides `λ(84) = 6`. Hence

> cycle lengths ⊆ `{1,2,4,5,8,10,20,40} ∪ {1,2,3,6}` = `{1,2,3,4,5,6,8,10,20,40}`, and the maximum is **40**.

F2243-6's "every cycle of a Rédei move at 83 has length in `{1,2,3,6}`" is true only of the non-square branch,
and its separator "Rédei ≤ 6" (Stage 6d) is therefore wrong. A concrete instance (*arithmetic on the published
formula*): `a = 1` is a square and `o_82(3) = 8` because `3⁴ = 81 ≡ −1 (mod 82)`, so

```
R_{3,1}(x) = (x³ + 3x)/(3x² + 1)   on F_83
```

has the cycle type `1 + 1 + 1 + 10×8` (three fixed labels, ten 8-cycles; `3 + 80 = 83`). The bounds are
attained, and the counts are published (S2247-4 Prop. 3): for a fixed `a` the number of Rédei permutations with
1-and-`p`-cycles is `M = p^r − 1` (or `p^{r+1} − 1` when `p² | q−χ`), `r = #{p′ prime : p′ ≡ 1 (mod p),
p′ | q−χ}`. At 83: `p = 5`, `χ = 1`, `r = 1` (only 41 divides 82 and is `≡1 mod 5`) gives 4 maps per square
`a`, i.e. 164 with 1-and-5-cycles; `p = 3`, `χ = −1`, `r = 1` (only 7) gives 2 per non-square `a`, i.e. 82
with 1-and-3-cycles. The upper end is attained too: an element of order 40 in `(Z/41)*` (16 of them) gives two
40-cycles plus three fixed labels. So 3-cycles and 5-cycles at 83 are not merely possible but counted. A move with an 8-cycle, a 5-cycle or a 40-cycle is therefore still a candidate Rédei
move; only lengths outside the union above (41, 83, 7, 9, 11, …) exclude it.

### 2.4 Cycle types, fixed labels, and how many letters a Rédei rule could carry

*Arithmetic.* For squares the type is determined by `t = o_41(m)`, which can be any divisor of 40, so **exactly
8** types in the square branch (with `φ(t)` maps of type `t`). For non-squares the type is determined by the
triple `(o_3, o_4, o_7) ∈ {1,2}×{1,2}×{1,2,3,6}`, all 16 triples are realisable by CRT, so **at most 16**
types. Total: **at most 24 distinct cycle types among the 2,624 maps** (8 of them exact) — three fewer than the
27-letter English alphabet and six fewer than the 30-letter Finnish one. A Rédei per-letter rule read off cycle
types alone therefore cannot carry the record's alphabet; this sharpens I2243-17's "at most `λ(84) = 6`-length
data".

Fixed labels on the 83 points (*arithmetic* from the published `#Fix`): square branch always exactly **3**
(`0, ±√a`); non-square branch `gcd(m−1,84) − 1`, which is odd and lies in `{1,3,5,11,13,27,41}`. So no Rédei
move at 83 fixes 0 or 2 labels, and the square branch is cycle-for-cycle the monomial family plus one fixed
point (the point at infinity) (S2247-4 §3 says exactly this: for `χ(a) = 1` the cycle structures of `x^m` and `R_{m,a}` are
"essentially the same"). Rédei therefore adds **no new cycle types** on the square side; the genuinely new
object is the 984-map non-square branch.

### 2.5 The structural reason, and a typo

S2247-6 §1 states the reason the slices are abelian: a Rédei function has the form `ρ(X) ∘ X^n ∘ η(X)` with
degree-one `ρ, η ∈ F_{q²}(X)`, and its proof writes `g = η ∘ X^n ∘ ρ` for degree-one maps with `μ_{q+1}`
mapped bijectively onto `P¹(F_q)`. Conjugates of one power map commute; that is the whole abelian story. The
same paper's Theorem 1.2 criterion is `gcd(r,q−1) = 1 = gcd(n,q+1)`, matching the classical square/non-square
dichotomy; its Theorem 1.1 proof prints `gcd(n,q−1) = 1` where the group is `μ_{q+1}` (order `q+1`) — recorded
as a **typographical inconsistency**, not a mathematical difference, because Theorems 1.1/1.2 themselves
distinguish the two moduli. §4 of the same paper is also a caution: it reports that two earlier papers on this
exact construction have **wrong admissibility conditions** and gives counterexamples to each, so a Rédei-derived
claim taken from a secondary source should be checked against Theorems 1.1/1.2 before it is used.

## Stage 3 · the degree-7/8 primaries

### 3.1 What Fan's paper adds beyond the survey count

S2247-2 is the primary (*repeat*, S2243-56), and this sitting read the branch 83 actually falls in. `83 ≡ 6
(mod 7)`, and §3.5 is exactly that branch. The Hermite conditions at exponents `k+1` and `k+2` give, for every
`q ≡ 6 (mod 7)`,
`a₅ = 0` and `7a₁a₄ + 7a₂a₃ − a₄³ = 0` in the normalized form `x⁷ + Σ_{i≤5} a_i x^i`; and Corollary 11(1)
then says that for `q ≡ 6 (mod 7)` **every exceptional degree-7 permutation polynomial is linearly related to
`x⁷`**. Theorem 6/13 lists the fields with non-exceptional degree-7 permutation polynomials: only
`q ∈ {9,11,13,17,19,23,25,27,31,49}`, with `q = 83` explicitly in the §3.5 candidate list and found to have
none.

> So at 83 the *complete* degree-7 list is `{x⁷}` up to linear transformation — not merely "the Dickson member
> with `a ≠ 0` dies because `83² ≡ 1 (mod 7)`", which is what 2243 argued.

That is the addition beyond the survey count: the exclusion is over **all** degree-7 polynomials, not just the
Dickson family, and it comes from the Hermite equalities of the very residue class 83 sits in. One qualifier
belongs with it: the branch argument is a hand theorem, but the exhaustion that rules out non-exceptional
degree-7 polynomials for the finite range `8 ≤ q ≤ 409` (which contains 83) is a **SageMath enumeration**
(§4.1's `PP7(q)`), justified by the paper's Lemma 2, which sharpens von zur Gathen's `q ≤ n⁴` to `q ≤ 409`
at degree 7. The exclusion at 83 is therefore computer-assisted;
2243's "Fan's classifications close 7 and 8" does not carry that qualifier. The degree-8 case
is S2243-57's (already held): a degree-8 permutation polynomial over odd `q > 8` needs `q ≤ 31`, so none at 83.

### 3.2 The menu after degree 7

`{x, x³} ∪ {x⁵ + ax³ + 5⁻¹a²x : a ∈ F_83} ∪ {x⁷}` = **86 normal forms**, i.e. F2243's 85 plus one. The
degree-6 corner stays empty (S2243-49: every degree-6 permutation polynomial over an odd field has `q ≤ 27`),
degrees 2 and 41 stay impossible by the divisor rule, and the degree-7 addition is a single shape.

### 3.3 The counting convention, which is the real problem with the 6.4-bit row

Fan's Proposition 7 is explicit that "normalized" means monic with no `x⁶` and no constant, and that two
normalized degree-7 polynomials are linearly related **iff** `g(x) = t⁻⁷f(tx)` for some `t ∈ F*`. The
linear-transformation group `{x ↦ s·f(tx+u)+v}` has order `(q−1)²q² = 46,321,636` at 83 (the same number as
`N₂`). An orbit therefore has size `46,321,636 / |Stab|`, and (*arithmetic*):

| shape | stabiliser | orbit at 83 |
| --- | --- | --- |
| `x` | `st = 1` (82) | 564,898 |
| `x³` | `s t³ = 1` (82) | 564,898 |
| `x⁵` | `s t⁵ = 1` (82) | 564,898 |
| `x⁵ + ax³ + a²x/5`, `a ≠ 0` | `t = ±1`, `s = t` (2) | 23,160,818 |
| `x⁷` | `s t⁷ = 1` (82) | 564,898 |

Because the `t`-action sends `a` to `a t⁻²`, the 82 nonzero `a` fall into only **two** linear classes (square
and non-square `a`), so the degree-≤5 family is **five orbits**: `x`, `x³`, `x⁵`, the square-`a` class and the
non-square-`a` class, totalling

> `3·564,898 + 2·23,160,818 = 48,016,330 ≈ 2^25.52` permutations,

and adding `x⁷` gives `48,581,228 ≈ 2^25.53`. So the one-variable algebraic corner through degree 7 is
**≈ 2^25.5 moves, the same order as the whole rank-≤2 family (`2^25.48`)**, and F2243's "85 maps,
`log₂ 85 = 6.4` bits" counts 85 *polynomials*, of which only **5** are inequivalent under a linear change of
variable. The orbit is not a naming gauge either: a linear change of variable is a specific algebraic map, not
an arbitrary relabelling. The record's table mixes units — `rank ≤ 1` (2^19.1) and `rank ≤ 2` (2^25.5) are map
counts, `degree ≤ 5` (6.4 bits) is a polynomial count, and `monomial` (40) is an exponent count — so the ladder
comparison in bits is not like-for-like. Corrected, at 83:

```
affine            6,806          2^12.7
monomial             40          2^5.3
degree ≤ 5    48,016,330         2^25.5
degree ≤ 7    48,581,228         2^25.5
rank ≤ 1         571,704         2^19.1
rank ≤ 2      46,321,636         2^25.5
Rédei              2,624         2^11.4
```

No exclusion changes: every exclusion in 2243 is a cycle-type or fixed-point argument, not a count. But the
ladder's *costs* are all ≈2^25.5 for the polynomial families, which is a fact a later step should carry before
proposing another rung on "cheapness" grounds.

## Stage 4 · the primitive/transitive groups of degree 83

### 4.1 What is a theorem

`83` is prime, so primitive = transitive. By Galois/Burnside (S2243-53, S2243-51, S2243-52, all repeat), a
transitive group of prime degree is solvable — hence `C_p ⋊ C_d` with `d | p−1`, one for each divisor, i.e.
`C_83, C_83⋊C_2 = D_166, C_83⋊C_41, C_83⋊C_82 = AGL(1,83)` (four) — or 2-transitive, and by CFSG the
2-transitive groups of prime degree are `A_p`, `S_p`, `PSL_n(q) ≤ G ≤ PΓL_n(q)` with `(qⁿ−1)/(q−1) = p`, and
`PSL₂(11), M₁₁, M₂₃`. At 83 the projective arithmetic is empty (`q+1 = 83` needs `q = 82`; `q²+q+1 = 83` has
discriminant 329; `q³+q²+q+1` is 40 at `q = 3` and 85 at `q = 4`; for `n ≥ 5`, `q = 2` gives 63 then 127). So the
six-group list is a **theorem**, conditional on CFSG, and the identification of the four affine groups is
elementary (subgroups of the cyclic point stabiliser `C_82`).

### 4.2 What is a database entry

`A000019(83) = 6` — OEIS, *number of primitive permutation groups of degree n*, b-file `n = 1..4095`
(S2247-7), with the program lines `List([2..2499], NrPrimitiveGroups)` (GAP) and
`[NumberOfPrimitiveGroups(i) : i in [1..4095]]` (Magma). This is a **database entry**, not a proof; it agrees
with 4.1, which is the cross-check this stage was for. Two caveats worth writing down: the transitive-group
sequence `A002106` has a b-file only to `n = 48`, so it cannot confirm 83 at all; and Hulpke's "transitive
groups of small degree" table (S2247-8) stops at degree 30, so it also cannot. The only machine-checkable
statements at 83 are the OEIS/GAP primitive count and, derivable from 4.1, `Length(AllTransitiveGroups(
NrMovedPoints, 83)) = 6`.

### 4.3 What the sources do not settle: "every composition-closed short family is abelian"

This sentence is not in any source; it is the record's synthesis, and its status is mixed:

* **True** for the five families that are closed under composition in the algebraic sense: affine maps,
  monomials (`C_40`), linearised-over-`F_p` maps (scalars, `C_82`), Dickson with `α ∈ {0,±1}`, and Rédei at
  fixed `a` (`C_40` or order-24 abelian). All abelian.
* **False** if `PGL(2,83)` counts as a short family: it is composition-closed, non-abelian, and of order
  571,704 as a group of permutations of `P¹(F_83)`. As *patched permutations of `F_83`* it is not
  composition-closed (the product of two rank-1 maps has two poles), which is why the ladder's ruler and the
  group are not the same object — a distinction the record's table blurs.
* **Unsettled as stated**, because "short family" has no definition. The honest form is: *the families that are
  closed under composition and generated by one power map are abelian*; composition-closure plus non-abelian
  requires a Möbius-type action, and that is exactly rank 1.

One consequence for the record's certificate: since a single non-affine `f` fails to commute with some
translation (`f(x+1) ≠ f(x)+1` unless `f` is affine), "the moves fail to commute" excludes only rules whose
**whole move set** commutes. That is the four abelian families, not "everything simple".

## Stage 5 · ledger fold (lane 1 only)

Folded into `notes/IDEAS.md`: the five 2243 rows missing from `notes/pending/step2243_IDEAS_ROWS.md`
(I2243-1…-5) and 2244's accepted rows (I2244-1…-12, -15, -16, -18), each with its note pointer, prediction and
cost. Struck rows stay out: I2243-9; I2244-13, -14, -17. `notes/GATHER_SHORTLIST.md` was refreshed with the
twenty best ideas, re-ranked with this step's corrections. Lanes 2245/2246 were not touched. The three older
pending files (2239, 2240, 2242) are left in place: their rows were not part of this step's quota and deleting
them unfoded would destroy content.

## Stage 6 · counts and close

* Sources: **9 rows**, of which **6 are new bodies or records actually read** this sitting (S2247-4, -5, -6,
  -7, -8, -9) and 3 are re-reads of already-credited bodies (S2247-1, -2, -3), marked as such and **not
  counted as new sources**.
* Information: **21 items**, each one passage-level point. Near-duplicates and repeats are marked in the table;
  three are corrections of the record and one is an exact count replacing a bound.
* Ideas: **6**, none run, each with a prediction about the published glyphs and a cost.
* "Found, not read": 6 rows, not counted.
* Time: reading ran **07:02–07:39 UTC**, 37 minutes of source text with the clock checked at each stage (the
  grep pass, the rank-2 paper, the Rédei cycle-structure pair, the graph-theorem paper, Fan's degree-7 paper,
  the two OEIS records and the record cross-check); writing and correction ran 07:20–07:50, about 20 minutes of
  it, interleaved with the reading. **The 120-minute reading floor was not met**; the reason is in the next
  bullet, and it is recorded rather than rounded up (step 2243's seventh sitting had to correct a similarly
  inflated claim from 112 minutes to 61, and step 2244's sittings reported 6–37 minute reading blocks).
* Why the floor was missed: five of the nine sources are **re-reads** of bodies 2243 already credited (by
  this step's own rule they are not sources), the two reference-chasing targets (Aksoy et al. 2009 and
  Topuzoğlu's survey) are paywalled at four routes each, and the remaining new material is three arXiv papers
  plus two database records — about 40 pages of which every section bearing on stages 1–4 was read. Padding the
  clock with re-reads would have produced a bigger number and a weaker record.
* No number above was produced by running anything: `N₂`, `N₁`, the orbit sizes, the Rédei counts and the type
  counts are hand arithmetic on published formulas, and each is marked.

## Sources

| ID | source | status | what was read | counted? |
| --- | --- | --- | --- | --- |
| S2247-1 | Alves Oliveira–Brochero Martínez, *Permutation polynomials with Carlitz rank 2*, arXiv 1912.04653v2 | **repeat** (S2243-14) | §1–§3: eqs. (1)–(9), Lemma 2.1, Remarks 2.2–2.3, Lemma 2.4–2.6, Thm 3.3, Cor 3.4, Remark 3.5, Example 3.6, references | no |
| S2247-2 | Xiang Fan, *A classification of permutation polynomials of degree 7 over finite fields*, arXiv 1812.02080 (FFA 59, 2019) | **repeat** (S2243-56) | §2 Prop. 7–8; §3.5 (q ≡ 6 mod 7); Lemmas 3–4; Thm 6; Cor 11; Thms 13; §4.3 | no |
| S2247-3 | Capaverde–Masuda–Rodrigues, *Rédei permutations with the same cycle structure*, arXiv 2110.02143v2 | **repeat** (S2243-70) | §2 Prop. 2.2; §3 Thm 3.3, Remarks 3.4–3.7; Example 3.8; §4 Prop. 4.1; §6 | no |
| S2247-4 | Capaverde–Masuda–Rodrigues, *Rédei permutations with cycles of the same length*, arXiv 2007.00123v2 | new body | §1, §2 Lemma 1–2 and Thm 1, §3 Prop. 4 and the involution paragraph, §5 tables | yes |
| S2247-5 | Jeong–Koo–Kwon, *On the boomerang uniformity of permutations of low Carlitz rank*, arXiv 2009.08612 | new body | §1 (the rank-2 = "inverse with 0 and 1 swapped" sentence), §2 (q = 2ⁿ setting) | yes |
| S2247-6 | Ding–Zieve, *Constructing permutation polynomials using generalized Rédei functions*, arXiv 2305.06322 | new body | §1 Thms 1.1–1.2, §2 Lemmas 2.1–2.3, §3 proofs | yes |
| S2247-7 | OEIS **A000019**, *number of primitive permutation groups of degree n*, entry + b-file to n = 4095 + GAP/Magma program lines; and **A002106** (transitive groups) entry | new database record | entry, b-file line `83 6`, program lines; A002106's b-file ends at n = 48 | yes |
| S2247-8 | Hulpke, *Transitive groups of small degree* (Colorado State page) | new page | the whole table: degrees 2–30 only | yes |
| S2247-9 | Qureshi–Panario, *The graph structure of Chebyshev polynomials over finite fields and applications*, arXiv 1803.06539 | new body | §I definitions (the `n`-decomposition, `rad(ν) | rad(n)`, `gcd(ω,n)=1`) and Theorem 1, which quotes the 2015 SIAM graph theorem | yes |

## Information

| ID | point | source(s) | status |
| --- | --- | --- | --- |
| F2247-1 | The record has exactly one note on this axis: 2243. Every primary this step was sent to read is already a credited body there, so stages 1–4 are verifications, not first readings; the one reference that is not held is the enumeration paper (Aksoy et al. 2009), which is paywalled. | record check, S2247-1 refs | new (record fact) |
| F2247-2 | Rank 2 has an explicit two-pole form (eq. (7)): `g = (x+a₁)/(a₂x+a₁a₂+1)+a₃` off `{−a₁, −a₁−1/a₂}`, with values `1/a₂+a₃` and `a₃` at the two poles. | S2247-1 | repeat, now with the formula pinned |
| F2247-3 | The continued-fraction/convergent construction: `P_n` is a finite continued fraction, `R_n = (α_{n+1}x+β_{n+1})/(α_nx+β_n)`, pole set `O_n = {−β_i/α_i}`, `f = R_n` off `O_n`; `n = 2` is two poles. | S2247-1 eqs. (1)–(5) | repeat/extension |
| F2247-4 | `N₂(83) = (q−1)²q² = 46,321,636 ≈ 2^25.47` **exactly**, and `N₁(83) = q(q²−1) = 571,704 ≈ 2^19.13`; the classes are disjoint, total `46,893,340 ≈ 2^25.48`. | S2247-1 + arithmetic + §1.2 | **correction** of F2243's `2^31.9`/`47,451,432` |
| F2247-5 | The tuple is recoverable from the map (unique Möbius part at `q ≥ 7`, ordered deviation pair), so the parameter count is exact rather than an upper bound; it fails only at `q = 5`, where 400 > 120. | argument, §1.2 | new (argument) |
| F2247-6 | A rank-2 map has **at most 4** fixed labels (quadratic off the poles + 2 poles). F2243 and I2243-7 say ≤ 5. | arithmetic | **correction** |
| F2247-7 | Weight: `ω ≥ 72` at 83 (71.20); sharp form `ω ≥ 81 − ν_83`, `ν_83` open with `0 ≤ ν_83 ≤ 12` and `ν_83 ≤ 9` from `ω ≥ 72`; extremal shape `((c−x)^{q−2}+1)^{q−2}+d`, `ν_11 = 3`. | S2247-1 Thm 3.3, Cor 3.4, Rems 3.5, Ex 3.6 | extension |
| F2247-8 | Rank 2 contains `q(q−1) = 6,806` full 83-cycles, so no cycle-type filter can exclude it; only the fixed-point bound (≤ 4) and the two-deviation structure remain. | S2243-38 (repeat) | repeat |
| F2247-9 | `crk(f∘g) ≤ crk f + crk g`, so rank ≤ 2 is not composition-closed; it contains non-commuting pairs (patched `PGL(2,83)`, order 571,704, non-abelian). Rank 2 **can** carry the record's failed square; the five abelian families cannot. | S2247-1 + group fact | new synthesis |
| F2247-10 | Rédei at 83 is **exactly 2,624** permutations: 41 square-`a` slices `≅ C_40` and 41 non-square slices `≅ C_2×C_2×C_6` (order 24). F2243's "at most 2,624" and "a `C_24`" are half-right. | S2247-4, S2247-3 | **correction** |
| F2247-11 | Rédei cycle lengths at 83 are divisors of 40 (squares) or of 6 (non-squares), so ⊆ `{1,2,3,4,5,6,8,10,20,40}` and max **40**, not 6; `R_{3,1} = (x³+3x)/(3x²+1)` has type `1+1+1+10×8`. | S2247-4 + arithmetic | **correction** |
| F2247-12 | Rédei fixed labels: square branch exactly 3 (`0, ±√a`); non-square branch `gcd(m−1,84)−1 ∈ {1,3,5,11,13,27,41}`. No Rédei move fixes 0 or 2 labels, and the square branch is the monomial family cycle-for-cycle plus a fixed point. | S2247-4 §1, §3 | new |
| F2247-13 | Rédei realises **at most 24 distinct cycle types** at 83 (8 square, exactly; at most 16 non-square) — fewer than 27 letters, so a Rédei rule cannot carry the alphabet on cycle types alone. | arithmetic, §2.4 | new |
| F2247-14 | Rédei is `ρ∘X^n∘η` with degree-one `ρ,η` (conjugates of one power map), which is why the slices are abelian; `R_{m,a} = R_{n,a}` iff `m ≡ n (mod q−χ)`, and distinct `a` of the same character give distinct functions. The same paper reports **wrong admissibility conditions in two earlier papers** on this construction, with counterexamples. | S2247-6 (§1, §3, §4), S2247-3 Rem 3.5, S2247-4 | new (the same-function criterion; a reliability caution) |
| F2247-15 | At 83 the **complete** degree-7 list is `{x⁷}` up to linear transformation: `83 ≡ 6 (mod 7)` puts it in Fan's §3.5 branch, whose Hermite equalities are `a₅ = 0`, `7a₁a₄+7a₂a₃−a₄³ = 0`, and Cor 11(1) then forces `x⁷`; non-exceptional degree-7 polynomials need `q ∈ {9,…,49}`. Stronger in scope than 2243's Dickson-only argument; the finite-range exhaustion is computer-assisted (SageMath), which 2243's rows do not say. | S2247-2 (§3.5, Cor 11(1), Thms 6/13, §4.1) | extension/correction of scope |
| F2247-16 | 85 polynomials ≠ 85 moves: the linear group has order `46,321,636`; the orbit sizes are `564,898` (`x`, `x³`, `x⁵`, `x⁷`) and `23,160,818` (each nonzero-`a` degree-5 class, since `a ↦ a t⁻²` leaves only a square and a non-square class). So degree ≤5 is exactly **five orbits, `48,016,330 ≈ 2^25.5` maps**, degree ≤7 adds `564,898` (`2^25.53`), and the "6.4 bits" counts 85 polynomials of which 5 are linearly inequivalent. | S2247-2 Prop. 7 + arithmetic | **correction** |
| F2247-17 | `A000019(83) = 6` (OEIS b-file; GAP `NrPrimitiveGroups`, Magma `NumberOfPrimitiveGroups`), agreeing with the theorem's six groups; `A002106`'s b-file stops at 48 and Hulpke's table at 30, so neither covers 83. | S2247-7, S2247-8 | new (database check) |
| F2247-18 | "Every composition-closed short family is abelian" is a record synthesis, not a source: true for affine/monomial/linearised/Dickson-`{0,±1}`/Rédei-slice, false for `PGL(2,83)` as a group on `P¹` (closed, non-abelian), and unsettled without a definition of "short". | S2247-7 §4 + record | new (status) |
| F2247-19 | The low-Carlitz-rank cryptographic literature reads rank 2 as "the inverse with the images of 0 and 1 swapped" and is entirely even-characteristic; it does not transfer to 83, but it is the same two-patch picture as F2247-2. | S2247-5 | new (out-of-scope but clarifying) |
| F2247-20 | The general Rédei/”multiplication-by-`n`” graph theorem: with `m = νω` the `n`-decomposition (`rad(ν) | rad(n)`, `gcd(ω,n) = 1`), the graph is `⊕_{d|ω} (φ(d)/o_d(n)) × Cyc(o_d(n), T_ν(n))` — cycles come only from the `n`-coprime part `ω`, each carrying a rooted tree `T_ν(n)` of `ν` vertices. A permutation is exactly the case `ν = 1`; at 83 that gives cycle lengths dividing `λ(82) = 40` or `λ(84) = 6`, which is the derivation behind F2247-11. | S2247-9 §I Thm 1 (quoting the 2015 SIAM paper) | new (the graph form) |
| F2247-21 | Up to affine equivalence the rank-`m` Carlitz class has `m−1` parameters (normal form `[0,b_m,…,b₃,1,x]`); at `m = 2` that is one parameter, so `N₂` factors as 83 classes × 558,092 affine placements. | S2247-5 Prop. 3.2 + arithmetic | new (factorisation) |

## Ideas

None run. Each names a prediction about the published glyphs and a rough cost.

| ID | idea | prediction | cost |
| --- | --- | --- | --- |
| I2247-1 | **Rank 2 with the corrected space.** Re-cost and then run the rank-2 rung under one declared naming: `2^25.47` descriptions (not `2^31.9`), the same 4/4 exact-gate preflight as AFFINE17 and PROJECTIVE13, and a fixed-point prefilter. | If the ladder story is right, rank 2 should die at a *later* cell than 164 with the same kind of UNSAT; a death at an earlier cell refutes the ladder, not just the rung. | 3–4 h, needs its own freeze |
| I2247-2 | **Fixed-label census with the rank-2 bound.** Count fixed labels per certified word; a rank-2 move has ≤ 4, a monomial exactly 3, a translation 0, a Rédei move 3 (square) or an odd number in `{1,…,41}`. Naming-free. | If the moves are rank-2 or monomial, no word exceeds 4 fixed labels; a single word with 20 fixed labels kills both at once. | 45 min |
| I2247-3 | **Two-deviation test.** With one declared naming, for each certified word compute the best Möbius agreement; rank 2 predicts agreement on exactly 81 of 83 labels, rank 1 on 82, rank 0 on 83. | Rank-2 moves should show 81/83 on every defined word; a word with best agreement ≤ 78 is not rank ≤ 2 at all. | 90 min, needs one declared naming |
| I2247-4 | **Rédei capacity test.** Use the 24 cycle types (8 square + 16 non-square) as a filter: match each certified word's cycle type against them. | At most a handful of the 18 window relabellings can be Rédei by cycle type, and no assignment can separate 27 letters, so a Rédei reading should fail on capacity, not on language. | 30 min, no naming |
| I2247-5 | **Degree-≤ 7 completion, priced as maps.** Build the six linear orbits (`x`, `x³`, `x⁵`, square-`a` degree 5, non-square-`a` degree 5, `x⁷`; `48,581,228 ≈ 2^25.5` maps), then ask which certified words are *linearly conjugate* to a member (a cycle-type comparison). | Monomial-type words will match `x`, `x³`, `x⁵`, `x⁷` orbits; a word whose cycle type is outside the union (no cycle length in the divisor sets) kills the whole one-variable algebraic corner. | 2 h, needs one declared naming |
| I2247-6 | **Rédei square-branch redundancy.** Since the square-`a` branch is cycle-for-cycle the monomial family, drop it from every future Rédei screen and keep only the 984-map non-square branch; re-run I2243-8's filter on that reduced set. | A word that matches a monomial type but not a non-square Rédei type is evidence *for* a monomial-type rule, which no earlier screen could state. | 45 min, no naming |

## Five-line summary

The step set out to read the primaries behind the one-variable short-description rungs, and found that the previous gathering step had already read all of them as full bodies, so this sitting became a check with arithmetic rather than a first reading.
Nothing was decrypted and nothing readable appeared, because nothing was run.
The main numbers are that Carlitz rank 2 at 83 has exactly 46,321,636 members (2^25.47, not the 2^31.9 the ledger had), rank ≤ 1 has 571,704, the Rédei family has exactly 2,624 members in two different abelian groups, and the degree-≤ 5 family is 48 million permutations in five linear classes.
Three ledger statements need correcting: rank-2 fixed points are at most 4, Rédei cycles at 83 can be as long as 40, and the "6.4 bits" degree row is a polynomial count compared against map counts.
The best next agent-only move is to run the rank-2 rung with the corrected space and a fixed-point prefilter.
