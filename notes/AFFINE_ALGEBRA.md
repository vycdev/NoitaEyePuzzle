# Finite algebra for affine action coordinates

This lane independently tests the necessary shared-coordinate relations for an
affine GAK. It does not produce an Eye decoder or plaintext. The 14 registered
windows are conditional equal-plaintext correspondences; their equality cannot
be inferred just from the ciphertext motifs.

For an injective label-coordinate map `X` into the prime field F83 or F101,
each equal-word window has an unknown affine map
`X[target] = a_j X[source] + b_j`, with `a_j != 0`. F83 has all 83 coordinates;
F101 permits an arbitrary injective 83-coordinate subset. Only a global affine
change of coordinates is a valid normalization. No arbitrary label permutation
to the identity deck is used, and the initial top coordinate stays arbitrary.

## Translation equations from commutators

Signed words are applied from left to right. Since the multiplier homomorphism
from AGL(1,Fq) into Fq* is abelian, every word
`f, g, f^-1, g^-1` has multiplier one. It acts as a translation. For any two
known label paths of that word, from `u` to `v` and from `w` to `z`,

`X[v] - X[u] - X[z] + X[w] = 0`.

The program enumerates these signed four-action words on the original partial
maps, keeps exact path provenance, and reduces their homogeneous matrix over
the prime field. It uses no coefficient oracle, action aliases, or solver.
Distinct labels whose linear coordinate expressions are identical would violate
injectivity. A nullspace of dimension two, without forced collisions, determines
`X` up to global shift and scale; the candidate must then verify every original
affine map. Lower rank is an incomplete result, not evidence against the model.

The Eye commutator matrix has rank **4**, nullity **79**, in both fields. It
forces no label collision and recovers no coordinate map. The matched F83 plant
also has rank4. The matched F101 plant uses a multiplicative square subgroup,
so its commutators are identity and its rank is0. Two small impossible controls
exercise translation consequences: their commutators force labels0,1,2 to the
same coordinate, in both fields.

## Finite two-point propagation

Choose the moved original map12 edge `79 -> 63`. Injectivity allows the affine
gauge `X[79]=0`, `X[63]=1`, hence map12 is `x -> A*x+1`. Every possible nonzero
`A` is enumerated: 82 choices in F83, 100 in F101. No additional coordinate or
plaintext value is guessed.

For each branch, known coefficients propagate coordinates along original edges
in either direction. Two distinct source/target pairs with known coordinates
determine another action:

`a = (X[z]-X[v]) / (X[w]-X[u])`, `b = X[v]-a*X[u]`.

The denominator is nonzero by injectivity. This is also the affine three-point
cross-ratio law after eliminating the coefficients:

`(X[f(c)]-X[f(a)])*(X[b]-X[a])`
`= (X[f(b)]-X[f(a)])*(X[c]-X[a])`.

Every forced coordinate and derived action has a saved justification. A separate
trace checker replays those justifications from the original partial maps; it
does not call the propagation implementation. A stalled branch remains
**underdetermined**, even if its assignments happen to fit the known edges.
Only a complete injective map that verifies every active original action is
called recovered.

Using only original maps **6,12,13**, every Eye multiplier branch reaches an
exact injectivity collision, in both fields. All182 rejection traces replay
independently. No action alias or permanent background assumption is required.
Map12 and map13 are the east4 late window against west4 and east5 respectively;
map6 is the east4/east5 last-core window. This excludes those three conditional
equal-plaintext statements jointly with the shared affine-coordinate model.
It does not exclude an affine GAK without those statements, and does not choose
which conditional equality is false.

The independent implementation also replayed all saved82/100 cases from
`affine_coordinate_search.json` by translating their event schema to its own
trace checker. That external replay is a read-only cross-check; the algebra
producer's own result derives and saves its certificates directly from the
corpus and registered specifications.

## Calibration and held-out checks

The two matched unknown-X positive controls are the independently audited full
nine-message plants from `affine_action_probe.py`, seeds **8310183** and
**8310201**, with every actual message length and registered plaintext
correspondence. The true normalized multiplier survives, and every forced
coordinate and action matches the true hidden map. They do **not** recover a key:
F83 has81 surviving incomplete branches with3 forced coordinates each; F101
has97 with5 each. The F101 plant observes only50 labels and uses a multiplicative
subgroup to stay within83 labels, so it cannot calibrate general noncommuting
translation recovery.

Two separate dense controls exercise full unknown-coordinate recovery, and are
explicitly stronger than the Eye sampling. They choose independently shuffled
83-label coordinates, seeds **8310366** (F83) and **8310384** (F101), and sample
three maps with physical coefficients `(2,0)`, `(1,1)`, `(3,7)`. Only edges whose
endpoints lie in the chosen83 coordinates are exposed. F83 has three complete
83-pair maps and a full translation orbit. F101 has partial-map sizes67,69,68;
its18 unobserved coordinates are never assigned label variables.

For both fields the commutator matrix has rank81/nullity2 and recovers all83
hidden coordinates up to affine gauge. Finite propagation has exactly one
surviving branch and independently recovers the same true map. A fourth map,
with physical coefficients `(5,11)`, is wholly withheld from both recovery
methods and verifies afterward on all its observed pairs. The true coordinates
are used only for assertions after inference. These controls validate concrete
coordinate recovery under sufficient sampling, not recovery from the sparse
Eye-matched controls and not plaintext or per-letter action recovery.

Run `python scripts/affine_algebra_probe.py` to regenerate the result using only
the standard library. The output has explicit LF newlines and no timing,
runtime, or optional solver fields. The producer reads the stable source helper
only for corpus/spec loading and true planted ciphertext generation; its finite
enumeration, commutator construction, field reduction, and trace replay are
separate implementations.
