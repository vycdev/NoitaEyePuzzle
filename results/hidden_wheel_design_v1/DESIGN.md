# Motif-free additive-walk constraint design

## Declared model

For modulus `m`, each observed ciphertext label is a vertex `v` with one static injective coordinate `x[v]` in `Z_m`. Every observed directed adjacent pair `u -> v` imposes `(x[v]-x[u]) mod m in Q`. Different bodies may begin at arbitrary states; their observed edges share coordinates but there is no constraint on their starting state. A translation of every coordinate preserves the model. Multiplication by a unit does not preserve a fixed `Q` unless `Q` is multiplied too.

The target screen model is `m=83`, `Q={0} union {33,...,58}`. The synthetic negative below uses unequal-edge transitions only (`33..58`), which is a stricter submodel. No actual data is read or tested here.

## Necessary graph constraints

For each directed pair `(u,v)`, let `D[u,v]` be the possible nonzero coordinate differences. For a fixed `Q`, an edge restricts `x[v]-x[u]` to `Q`; a reverse edge intersects it with `-Q`. More generally, common-neighbor counts are bounded by translated-set intersections: if `r` distinct vertices have pairwise distinct coordinates `a_i`, their common out-neighbors can number at most `max |intersection_i (a_i+Q)|` over distinct `a_i`. The analogous bound holds for common in-neighbors. These are necessary local graph tests, not sufficient decoding conditions.

For `P={33,...,58}` modulo 83, every directed 3-cycle has step sum in `[99,174]`, hence the sum is 166. Each of its three steps is at least 50. If `u<->v`, put `d=x[v]-x[u]`. A triangle `u->v->w->u` can exist only when `d=50`, and then its remaining steps are both 58, forcing `x[w]=x[v]+58`. Thus two distinct such `w` are impossible. The opposite-oriented triangle cannot coexist: it would require `-d=50`, incompatible with `d=50` modulo 83. This yields small, checkable contradiction certificates without plaintext alignment assumptions.

## Synthetic validation scope

The accompanying control script implements only finite-domain arc consistency and translation anchoring for tiny moduli, then compares whether it rejects against exhaustive injective assignments. Arc consistency is sound but incomplete. It also checks a planted Q=33..58 83-cycle assignment, the explicit mutual-edge/two-triangle contradiction, and computes Q autocorrelation bounds. Passing controls establish only these mathematical properties and source behavior. They do not establish that the constraint is useful on a real record or that a surviving graph has a valid full bijection.
