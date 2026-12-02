# The bidegree-(2,2) collapse, written out for checking

This is the one piece of mathematics in `notes/gather/GATHER_2246.md` that is not a direct quotation, so
it is written out here in full. It uses no Eye data. Everything it needs is published:

* **MS87 (quadratic criterion).** R. A. Mollin and C. Small, *On permutation polynomials over finite fields*,
  Internat. J. Math. Math. Sci. 10(3) (1987) 535–544, §1: "in the quadratic case `f(x) = ax² + bx + c`
  (`a ≠ 0`), `f` is a permutation polynomial on `GF(q)` if and only if `b = 0` and char `GF(q) = 2`."
* **MS87 (cubic criterion).** Same paper, Corollary 2.9: with char `≠ 3`, `ax³ + bx² + cx + d` (`a ≠ 0`)
  permutes `GF(q)` if and only if `b² = 3ac` and `q ≡ 2 (mod 3)`.
* **M80 (degree `p−1`).** G. L. Mullen, *Local permutation polynomials over Z_p*, Fibonacci Quart. 18(2)
  (1980) 104–108: "no permutation over `Z_p` can have degree `p − 1`", used there as condition (C1).
* **M80 (the `Z_3` case).** Same paper, §3: over `Z_3` every LPP is `a₁₀x + a₀₁y + a₀₀` with
  `a₁₀, a₀₁ ∈ {1,2}`, and the derivation forces `a₁₁ = 0`.
* **Definition.** `f ∈ F_q[x,y]` is an LPP iff `f(x, a)` and `f(a, y)` are permutation polynomials for every
  `a ∈ F_q`; the representation has `deg_x f < q` and `deg_y f < q` and is unique as a function.

## Statement

Let `p` be an odd prime and `f ∈ F_p[x,y]` an LPP of bidegree at most `(2,2)`, i.e.
`f = Σ_{i,j ≤ 2} a_{ij} x^i y^j`. Then `f = a₁₀x + a₀₁y + a₀₀` with `a₁₀ · a₀₁ ≠ 0`. There are
`p(p−1)² = 558,092` such polynomials at `p = 83`.

## Proof

1. *Slice coefficients.* Fix `b ∈ F_p` and write the `x`-slice as a univariate polynomial:
   `f(x, b) = c₂(b) x² + c₁(b) x + c₀(b)` where
   `c₂(b) = a₂₀ + a₂₁b + a₂₂b²`, `c₁(b) = a₁₀ + a₁₁b`, `c₀(b) = a₀₀ + a₀₁b + a₀₂b²`.
2. *The `x²` coefficient vanishes identically.* By the LPP definition `f(x,b)` is a permutation polynomial
   for every `b`. By MS87's quadratic criterion (used in the contrapositive, since `p` is odd) a polynomial
   of degree 2 in `x` with non-zero leading coefficient is never a permutation. Hence `c₂(b) = 0` for every
   `b ∈ F_p`. The map `b ↦ c₂(b)` is a polynomial function of degree at most 2 on `F_p` with `p > 2` zeros,
   so all its coefficients vanish: `a₂₀ = a₂₁ = a₂₂ = 0`. (This is the same mechanism as Mullen's `Z_3`
   computation, which obtains `a₁₁ = 0` from his conditions, and as his (C1), which kills the top
   coefficient because no permutation has degree `p−1`.)
3. *Symmetrically in `y`.* Running the same argument on the `y`-slices kills `a₀₂ = a₁₂ = a₂₂ = 0`.
   So far `f = a₁₁xy + a₁₀x + a₀₁y + a₀₀`.
4. *The `xy` coefficient vanishes.* For every `b`, the `x`-slice is now the linear polynomial
   `(a₁₁b + a₁₀)x + (a₀₁b + a₀₀)`, which is a permutation iff its leading coefficient is non-zero. If
   `a₁₁ ≠ 0` then `b = −a₁₀/a₁₁` makes the coefficient zero (a valid `b` because `p` is odd and
   `a₁₁ ≠ 0`), and the slice is constant — not a permutation. Hence `a₁₁ = 0`.
5. *Count.* A linear `a₁₀x + a₀₁y + a₀₀` is an LPP iff `a₁₀ ≠ 0` and `a₀₁ ≠ 0`: the `x`-slice is
   `a₁₀x + (a₀₁b + a₀₀)` with non-zero slope, and symmetrically. So the count is
   `(p−1)·(p−1)·p`. At `p = 83`: `82·82·83 = 558,092` and `log₂ 558,092 = 19.09`. ∎

## Why this differs from the even-characteristic case

Step 2 uses "a quadratic over an odd field is never a permutation". Over a field of characteristic 2 that is
false, and there the literature does exhibit bidegree-(2,2) LPPs that are not affine: Diestelkamp–Hartke–
Kenney's example `x²y² + x²y + xy² + xy + x + y` over `F₄` (degree `4 = 2(q−2)`), and Falcón's census
`LPP(4) = S₁ ⊔ S₂` with `|S₁| = 144` isolinear and `|S₂| = 432` non-isolinear, all of `S₂` at characteristic
2. So the collapse is an *odd*-prime statement, and it does not contradict any published example.

## What follows for the record's moves

With `f = a₁₀x + a₀₁y + a₀₀`, the move for letter `b` is `M_b(s) = f(s, b) = a₁₀ s + (a₀₁ b + a₀₀)`, so

* `M_b M_{b'}(s) = a₁₀² s + a₁₀(a₀₁b' + a₀₀) + (a₀₁b + a₀₀)`, which is symmetric in `b, b'`: the moves
  **commute**;
* each move is an 83-cycle exactly when `a₁₀ = 1`, and otherwise has exactly one fixed label with the rest
  in cycles of length `ord(a₁₀) ∈ {2, 41, 82}` (because `82 = 2·41`);
* the square is `L[i,j] = a₁₀i + a₀₁j + a₀₀`, i.e. an isotope of the cyclic table, i.e. isolinear in the
  sense of Falcón–Gutiérrez–Jiménez Urroz's Lemma 4.2.

So the class is refuted by any pair of certified moves that fail to commute (`EYE_FACTS` 34: with literal
copies, `F(G(33)) = 65` while `G(F(33)) = 77`; `EYE_FACTS` 71 keeps a nine-glyph-trimmed version), and by any
certified move whose cycle type is not `1^a` plus cycles of length 2, 41, 82 or 83. No computation is needed.

## The one thing this proof does *not* say

It does not refute isotopy-to-a-group-table in general. An isolinear polynomial is
`f = h₃(h₁(x) + h₂(y))` with `h₁, h₂, h₃` arbitrary permutation polynomials, and then
`M_b = h₃ T_{c_b} h₁`, so `M_b M_{b'}⁻¹ = h₃ T_{c_b − c_{b'}} h₃⁻¹` is a conjugate translation (an 83-cycle)
while `M_b M_{b'} = h₃ T_{c_b} (h₁h₃) T_{c_{b'}} h₁` need not commute with its reverse. A worked case: for
`x³ + y³` (an LPP at 83 because `gcd(3, 82) = 1`), `M_bM_{b'}(s) = s⁹ + 3s⁶b'³ + 3s³b'⁶ + b'⁹ + b³`, which
is not symmetric in `b, b'`. The general class therefore survives noncommutation and is attacked only by the
weaker "no two moves agree anywhere" condition and by the *ratio* condition.
