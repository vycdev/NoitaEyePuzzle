# A deck alone cannot carry a nontrivial label-only checksum

October 8, 2026. **A conditional family theorem, not an Eye decoder.**

The earlier [raw-label obstruction](../results/mod101_next_test_design_v1/GENERATOR_BOUNDARY.json)
left centering the labels (`c-41`) open. That escape fails for a branching deck
encoder under the same complete-state assumptions. More generally, **no fixed
nonconstant weighting of the 83 labels into F101 works**, even if the weighting
is nonlinear or many-to-one. This does not establish that the Eye checksums
must be deck-state potentials, and therefore does not reject deck ciphers.

## Model and exact conclusion

Positions and labels both have size 83. A deck `q` is a bijection from positions
to labels; composition means `(q T)(j) = q(T(j))`. Let a nonempty collection of
fixed plaintext actions `T` generate a transitive subgroup `H <= S83`. The full
state space is `Q = q0 H`, for arbitrary initial deck `q0`. Every action is legal
at every state. Fix a readout position `h`; after an action, emit `(q T)(h)`.

Let `lambda` be any one fixed function from the labels to F101, shared by all
states and actions. Ask for an arbitrary, possibly nonlinear, potential `F`
on the deck states satisfying, for every `q` and every allowed `T`,

```text
F(q T) - F(q) = lambda((q T)(h)).
```

There are exactly two ways this equation can hold:

1. `lambda` is identically zero (the trivial checksum).
2. `lambda` is nonconstant with total zero, and every allowed action is the
   **same single 83-cycle**. This has only one effective action, so it cannot
   distinguish two plaintext symbols by their emitted labels.

The quantifiers include every transitive subgroup, initial arrangement, hold,
action collection, common label weighting and nonlinear potential. This is a
proof over the family, rather than a search over keys or shuffles. A construction
meeting these premises with two distinct actions and a nonconstant potential
weight would falsify it.

## Proof

All following arithmetic is in F101 unless stated otherwise.

**1. The alphabet weight must sum to zero.** For any action, right multiplication
permutes `Q`, so the sum of the left side is zero. Transitivity makes each label
appear `|H|/83` times in the readout. Neither `|H|` nor `|H|/83` is divisible by
101, since `|H|` divides `83!`. Hence `sum(lambda)=0`. A constant weight must
therefore be zero. Below assume a nonconstant weight with total zero.

**2. Coordinate functions have only one linear dependency.** Put
`v_j(q)=lambda(q(j))` and `L(w)=sum_j w_j v_j`. Constant coefficient vectors are
in the kernel because the alphabet weight sums to zero. Let `V0` be the
82-dimensional coefficient subspace `sum_j w_j=0`. Since 83 is invertible,
coefficient space is the direct sum of `V0` and the constants.

Transitivity implies that 83 divides `|H|`. Cauchy's theorem supplies an element
of order 83, which on 83 positions is an 83-cycle. On `V0` its characteristic
polynomial is `Phi_83(X) = 1+X+...+X^82`. This polynomial is irreducible over
F101: Frobenius permutes the nontrivial 83rd roots by exponent 101, whose order
modulo 83 is 82. Explicitly, `101 mod 83 = 18`, `18^2 mod 83 = 75`, and
`18^41 mod 83 = 82`; the only prime divisors of 82 are 2 and 41.

Thus `V0` is irreducible even for that cyclic subgroup. The restriction of `L`
to `V0` is nonzero: choose positions `i,j` with different weights in `q0` and
evaluate `L(e_i-e_j)` there. Its invariant kernel must be zero. Consequently
the full kernel of `L` consists exactly of constant vectors. This argument
requires a nonconstant weight, not distinct numeric weights.

**3. A nonlinear potential can be replaced by a coordinate-linear one.** The
subspace `U = image(L)` of functions on `Q` is invariant under
`R_T f(q)=f(q T)`. As 101 does not divide `|H|`, it has an equivariant projection
`P` from the full function space. For completeness, take any projection `P0`
onto `U` and average `R_g P0 R_g^-1` over `g in H`, dividing by `|H|`.
The average fixes `U`, maps into `U`, and commutes with each `R_T`.

Apply `P` to `(R_T-I)F = v_T(h)`. Since the right side is in `U`, the projected
potential `P F = L(w)` satisfies every same equation. This is the standard
averaging proof of Maschke's theorem; no linearity of the original `F` was
assumed.

**4. One shared coefficient vector determines one action.** Comparing
coefficients, using the constant-vector kernel from step 2, gives

```text
w_(T^-1(k)) - w_k = 1_(k=T(h)) - 1/83,
or equivalently
w_(T(j)) = w_j + 1/83 - 1_(j=h).
```

The centering term is forced because the coefficient sum on the left is zero.
Any cycle of `T` avoiding `h`, with length `ell`, would give `ell/83=0` by
telescoping. This is impossible for `1 <= ell <= 82 < 101`. Thus `T` is one
83-cycle. Along that cycle, the coefficients relative to `w_h` are

```text
0, -82/83, -81/83, ..., -1/83.
```

All are distinct. For fixed `w,h`, the recurrence specifies a unique successor
of every position by its coefficient value. Every allowed action must
therefore be identical.

**5. The remaining case really works.** For one 83-cycle, define `w` by this
recurrence. Its total increment is `83/83-1=0`. For any total-zero `lambda`,
`F(q)=L(w)(q)` obeys the required potential equation. This proves the converse,
including arbitrary initial decks. The identically zero weight has a constant
potential for any action collection.

## Meaning for the investigation

Raw weights `lambda(c)=c` already fail their nonzero total. Centered weights
`c-41` have total zero, but fail the shared potential requirement as soon as
two distinct actions are available. So do **all** other nonconstant fixed
label-only reweightings. A separate checksum coordinate remains possible;
adding it does not explain the selected message boundaries or trie closure.

The proof assumes a checksum equation at **every** state and action, not merely
zero sums for selected texts. It does not cover state-dependent legality,
additional state, action-dependent weights, alternative output mechanisms, or
nontransitive action groups. It does not infer common plaintext from matching
ciphertext. No new Eye input, ninth-message test, planted-key recovery, or
stopped solver is used. The existing theorem's frozen record remains intact.

## Verification and sources

The proof was checked independently by `joint_finite_state_design` and
`crc_packing_relation_review`. The compact
[protocol](../results/deck_checksum_potential_v1/PROTOCOL.json),
[control result](../results/deck_checksum_potential_v1/RESULT.json), and
[review](../results/deck_checksum_potential_v1/REVIEW.json) bind the exact source.
Controls solve finite-state potential equations directly, including positive
one-action cases and noninjective weights; they are not the universal proof.

Regenerate using Python's standard library only:

```text
python scripts/deck_checksum_potential.py
```

The underlying tools are standard algebra. See Etingof et al.,
[Introduction to representation theory, section 3.1](https://math.mit.edu/~etingof/replect.pdf),
for the equivariant averaging argument, and Sharifi's
[field theory notes](https://math.ucla.edu/~sharifi/notes/algebra-ch06.html)
for finite fields and Frobenius. The earlier project proof and community-source
review are linked above; no community-first discovery is claimed here.
