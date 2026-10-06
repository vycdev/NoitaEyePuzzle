# Phase-clocked output rotor: exact constraint and synthetic gate

## Frozen model

For each independently reset body, positions start at `i=0`. A plaintext
symbol `p_i` has a shared injective code `q(p_i)` in `Q subset Z_83`,
`|Q| <= 30`. The output wheel is one 83-cycle. Write `x(c)` for the
position of ciphertext label `c` on that cycle, so the encoder is

`c_i = x^{-1}(i + q(p_i) mod 83)`.

Equivalently, for every observed label occurrence `c_i`,
`x(c_i)-i mod 83` belongs to `Q`. This requires one shared `x` and `Q`
across bodies and phase zero at each body boundary. This is not a claim that
the actual mechanism uses an 83-cycle or this codebook model.

## Ciphertext-only finite constraint

For each ciphertext label `a`, collect its body-relative occurrence phases
residuals `S_a = {-i mod 83 : a occurs at position i}`. Any valid key must
satisfy

`S_a + x(a) subset Q`.

This yields a direct ciphertext-only lower bound that eliminates `Q`. For
any three distinct observed labels `a,b,c`, their unknown coordinates are
distinct. Translating all coordinates so `x(a)=0`, enumerate the 83*82
choices of distinct relative coordinates `s=x(b)-x(a)` and
`t=x(c)-x(a)`. The exact minimum

`min_{s,t distinct, nonzero} |S_a union (S_b+s) union (S_c+t)|`

is a lower bound on `|Q|`. A protocol can choose the three labels with
largest `|S_a|`, breaking ties by ascending ciphertext label, before looking
at this bound. This is a necessary condition for arbitrary unknown bijective
`x`; it does not assume numeric-affine coordinates. For any proposed `Q`,
the earlier per-label domains are `D_a(Q) = {v : S_a+v subset Q}` and must
admit an injective assignment (bipartite matching). Labels never observed
have unconstrained coordinates. Plaintext equality can tighten the full
recovery CSP: same plaintext symbols must use the same residue in `Q`.

## Relation to bounded prior work

`notes/INVESTIGATION_LOG.md` line 44 reports exhaustive *straight numeric*
progressive-slope tests. Those test a restricted affine rule and do not
cover an unknown coordinate bijection `x`.

`results/hidden_wheel_graph_design_v1/DESIGN.md` studies a different relation,
`x(v)-x(u) in Q` on adjacent ciphertext pairs, and proves its graph
edge-color relaxation reduces to the existing maximum-degree bound. The
clocked occurrence relation instead anchors each occurrence to its body
position `i`, giving the translated phase domains above. It may use that
prior edge relation as a derived consequence, but does not replace or claim
to improve its degree result.

The periodic-rotor notes `results/periodic_rotor_gate_v2/DESIGN.md` and
`results/periodic_rotor_gate_v3/RECEIPT.md` validate broader arbitrary
permutations with short periods and reject static-map coloring as unsound.
The present hypothesis is narrower: one 83-cycle, phase `i mod 83`, and a
small codebook. Their controls do not establish this narrower CSP's recovery
performance.

## Bounded controls

`controls.py` exhaustively exercises all 120 coordinate bijections, all
15 nonempty codebooks of size at most two, and all 32 binary plaintext
strings at modulus five (57,600 combinations); for every generated stream,
all ten label triples' computed lower bounds are compared with literal
enumeration of distinct coordinate assignments. A separate deterministic
83-label plant uses eight independently reset 114-symbol bodies and a
27-code codebook; the frozen top-three bound is 25, below the planted 27.
The planted assignment is used only by the control checker, not by any search
or optimizer. Caps are fixed in the source: modulus 5 exhaustive control
and one 83-label plant. There is no actual-data search or solver-recovery
claim.
