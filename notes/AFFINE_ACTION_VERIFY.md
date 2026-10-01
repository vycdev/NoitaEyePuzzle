# Independent affine-action formulation audit

The shared-coordinate probe is a valid necessary-condition test for the
affine-action GAK mechanism. Its current bounded word search reports no
contradiction over F83 or F101. This is **not** a coordinate recovery,
extendability proof, action key or plaintext.

## Connection to the complete decoder

For an identical plaintext word, let the states before its two occurrences
be `S_A(x)=u_A*x+v_A` and `S_B(x)=u_B*x+v_B`. Each emitted coordinate in the
second occurrence is related to the first by

```text
S_B o S_A^-1(x) = (u_B/u_A)*x + v_B-(u_B/u_A)*v_A
```

This is one affine map for the entire aligned word, with nonzero multiplier.
The probe's unknown injective coordinate lookup and one affine map per
registered window pair therefore preserve a necessary property of the full
decoder. The maps remain independent variables: the probe does not enforce
a shared plaintext action codebook, transitions between states, or common
reset evolution. Passing is consequently weaker than recovering a cipher.

## Exhaustive finite-group verification

The independent script enumerates all **6,806** affine permutations of F83
and **10,100** of F101. For every map it verifies permutation status and all
the group facts used by the bounded certificates:

- Two distinct input/output pairs determine its coefficients uniquely.
- Two fixed points force identity.
- A translation fixing any point is identity.
- All nontrivial orbits of one affine map have the same length.
- A nontrivial orbit has length q or a divisor of q−1.

The balanced-exponent word certificate also has a direct derivation. Taking
the multiplier is a homomorphism from the affine group into the abelian
multiplicative field group. A word whose signed exponent sum is zero for
each generator therefore has multiplier one. It is a translation, so it
cannot fix one observed point while moving another.

The verifier reconstructs all **14** observed partial maps directly from
the original corpus and reported registered contexts. It can independently
replay every signed word and check any reported finite certificate. At the
audited state both certificate fields are null; their bounded non-exclusion
status is preserved rather than promoted.

The final probe also saves ten tiny impossible-map verifier controls, one
of each certificate type for each field. The independent verifier rebuilds
their generator maps from the saved paths and checks all ten contradictions.
It records the probed LF artifact's SHA-256 to bind this audit to that exact
result snapshot.

Deduplicating partial map signatures can discard different formal words
having different generator exponent histories. That can lose a future
balanced-exponent certificate. It cannot invalidate a positive contradiction
certificate, and the probe already describes a bounded pass as incomplete.

## Unknown-coordinate SMT review

The BV formulation uses 83 distinct coordinates bounded in F83/F101,
nonzero window multipliers and bounded offsets. Multiplication and addition
are widened from seven to **14 bits before unsigned remainder**. The largest
possible product plus offset is **10,100**, below 16,384. The independent
script checks every bounded product/addition case; no wrap occurs before
the field reduction. The integer formulation uses bounded mathematical
integers with modular equations and likewise avoids machine overflow.

Normalizing two distinct label coordinates to zero and one is valid under
one global affine change of physical coordinates. It must not be described
as arbitrary permutation gauging. The actual solver chooses two inputs of
the largest partial map; it leaves the initial-top coordinate unconstrained.

Derived action aliases are valid: agreement on two distinct coordinates
forces equal affine maps. Two observed fixed points force an alias root to
be identity. These derivations use all registered map relations in the
solver's permanent background. A tracked-window UNSAT core would therefore
be relative to those background proofs, not by itself a standalone minimal
subset certificate. Independent exclusion would need those premises too.

## Independent control replay and conventions

The probe's stored calibration coefficients implement inverse physical
actions: its state update is `S_next=S_previous o (a*x+b)`. The complete
decoder applies the physical action first, so its coefficients are

```text
a_actual = 1/a_stored
r_actual = (a_stored-1)*top+b_stored
b_actual = -a_actual*r_actual
```

This distinction is harmless for group membership because affine maps are
closed under inversion. Translating physical top1 to top0 handles the F101
control without imposing a false fixed-top restriction.

The independent audit reconstructs the seed-selected plaintext and key,
applies full materialized decks, regenerates the shuffled labels and affine
normalization, and then replays every stream through the complete affine
GAK encoder and decoder. Both controls pass all nine messages and all
1,036 emitted symbols, as well as every registered window equation.

The F83 control uses generic affine actions and observes all 83 labels. The
F101 control uses a multiplicative square subgroup, observes only 50 labels,
and pads its injective lookup to 83 positions. It is a weaker subgroup
positive and does not calibrate generic simultaneous unknown-map recovery.
A fixed-coordinate SMT positive only verifies satisfiability with the
known map; it does not establish unknown-key recovery.

## Reproduction

```text
python scripts/affine_action_verify.py
```

The verifier imports the complete decoder but does not import or edit the
probed implementation. It writes deterministic LF bytes to
`results/affine_action_verify.json`. A future SAT coordinate candidate can
be checked with `validate_coordinate_candidate`; it must be injective and
replay every registered relation. Such validation still supplies no
legitimate Eye plaintext supervision for action-key recovery. This audit
does not manufacture a coded text from arbitrary fitted classes.
