# Projective window coordinates with unseen slots

This speculative mechanism has no attribution to the Eye author. It is a
necessary-coordinate test, not a decoder or plaintext. It extends the affine
window model to PGL(2,F83) acting on84 slots and PGL(2,F101) acting on102 slots.
The83 observed ciphertext labels have one common injective coordinate map into
the projective line. The remaining1 or19 slots are free and unseen; no label,
fixed joker position, or prohibition on their movement is invented.

The registered windows now mean a weaker conditional action-suffix hypothesis:
for each L aligned ciphertext outputs, only the final L-1 plaintext actions
must match. Their first output is the preceding fixed-slot reference point for
that shared suffix; the actions producing the two first outputs may differ.
A common initial label lookup and fixed projective actions per plaintext
symbol make the relative state maps Möbius transformations. Different arbitrary
label/deck lookups per message fall outside this test. Only a common global
projective coordinate change is used as a gauge; the initial top coordinate is
unconstrained.

## Timing proof and corrected conditional scope

The mechanism acts on positions, then emits the card at one fixed slot `h`.
Let `A_t` send each old position to its new position. With a common initial
coordinate lookup `X`, the coordinate state `S_t` maps current positions to
initial positions, so

`S_t = S_(t-1) compose A_t^-1`, and `X(cipher_t) = S_t(h)`.

Consider an aligned output window starting at event `t`, with its first action
unconstrained. Set `T_ref=S_t_ref` and `T_other=S_t_other`, the states after
their respective entry actions. If the following L-1 actions match, let `Q_0`
be identity and `Q_j` the common inverse-action product for suffix steps1..j.
The two coordinate outputs at relative index `j` are

`T_ref(Q_j(h))` and `T_other(Q_j(h))`, for every `j=0..L-1`.

Thus the single map `F=T_other compose T_ref^-1` sends **all L original output
pairs**, including the first, to each other. It belongs to the same affine or
projective action group. The original14 coordinate partial maps, their indices,
all finite parameters, and every saved rejection trace therefore remain
unchanged. Only their plaintext hypothesis is weakened. The metadata records
the L-1 action suffix starting one event after each original ciphertext start.

If all L entry-and-suffix actions matched instead, states before entry would
give a single map also covering the external preceding output. The resulting
`[preceding ciphertext]+window` equality pattern is a generic fixed-slot GAK
invariant. Original late maps12/13 violate that stronger hypothesis: east4's
preceding26 recurs at relative22 and26, while west4's preceding26 and east5's
preceding54 do not recur in their aligned windows. That stronger hypothesis
is already impossible for any such GAK. The nontrivial affine/projective
exclusions reported here instead use the weaker suffix-only hypothesis above.

Four actual nine-stream controls verify this timing distinction independently:
affine and PGL actions over F83 and F101, with shuffled physical initial decks,
26 actions with unique fixed-slot preimages, nine distinct entry actions, and
only their following11 actions shared. Materialized decks and coordinate states
agree on516 total emitted cards. Both full-slot and83-label known-key decoders
replay516 plaintext actions. All384 aligned window-coordinate pairs satisfy
their predicted map, while all32 external preceding pairs fail that same map.
The controls explicitly relabel their observed cards into a common83-label
lookup, retaining the declared unseen slots. They do not recover an unknown
key or provide Eye plaintext.

## Exact finite parameters

Infinity is represented internally by the integer `q`; field entries are
`0..q-1`. A nonsingular matrix `(a,b;c,d)`, modulo nonzero scalar multiples,
acts by `(a*z+b)/(c*z+d)`. The program handles zero denominators and infinity
explicitly, canonicalizes matrices, and implements inverses and composition.

Original map12 contains the chain `79 -> 63 -> 31`. Normalize those three
distinct labels to `infinity -> 0 -> 1`. Its matrix must then be

`g = (0,1;c,1)`, or `g(z) = 1/(c*z+1)`, with `c != 0`.

All82 or100 nonzero choices of `c` are exhausted. Known coordinates propagate
along original edges in both directions, with immediate injection and value
checks. After reference propagation, map13 has two known source/target pairs.
Normalize each ordered coordinate pair to `(0,infinity)` using maps `L` and
`R`. Every map satisfying the two correspondences is exactly

`f = R^-1 compose (k*z) compose L`, with `k != 0`.

That family has exactly `q-1` choices. A third known correspondence determines
`k` uniquely by the ratio of the normalized target and source coordinates.
Thus any further action with three known pairs can be derived and propagated
without a guess. A stalled branch remains **underdetermined**.

The program has a separate signed event checker. It verifies every original
edge, every unique three-point action, every enumerated pair parameter, and
every terminal coordinate inconsistency or injection collision. It never
calls the propagation routine. Hidden coordinates used in controls enter only
post-inference assertions, not the inference engine.

## Two-parameter result and one bounded extension

Using maps12,13,6 gives the following exact first-stage outcomes. Extending
propagation to all14 original maps adds no further rejection at this stage.

| Field | Reference choices rejected | Enumerated `(c,k)` rejected | Underdetermined `(c,k)` |
| --- | ---: | ---: | ---: |
| F83 | 3 | 2855 | 3623 |
| F101 | 5 | 3523 | 5977 |

Every surviving branch has15 forced coordinates, only maps12 and13 known, and
exactly two known pairs for map6 and map11. Map11 has14 distinct pairs, more
than map6's9, so the next action is selected deterministically by highest
coverage. The separate third-parameter audit enumerates its82 or100 possible
pair-stabilizer parameters, then propagates all14 maps. It makes no fourth
guess and never branches recursively.

All **297086** F83 children and **597700** F101 children reject, with every
trace replayed. Together with the exhaustive earlier choices, this is an exact
conditional exclusion of the common projective window model in both fields.
The terminal edges use maps6,7,10,11,12,13; the reported proof scope is the
conjunction of all14 registered windows. It does not establish that any of
those windows actually contain equal plaintext, exclude a projective cipher
without those statements, or recover an Eye key.

Third-stage coverage explicitly retains reference cases that stalled before
two map13 pairs were available. Such cases prevent exclusion even if there
are no ready `(c,k)` children. The matched controls below exercise that guard;
Eye has zero omitted reference cases.

## Positive controls and independent checks

Primitive controls evaluate40 random nonsingular matrices at every projective
point in each field, using independent homogeneous-vector arithmetic. They
check inverse and composition at3360 F83 points and4080 F101 points, plus40
unique three-point recoveries per field, including infinity.

Dense controls use independently shuffled83-label physical coordinates, seeds
8316083 and8316101. They generate random projective actions, conditioned on an
observed reference component of at least8 labels and two map13 pairs inside
that component. This is explicitly stronger sampling than the Eye windows.
Training maps have sizes82/82/82 in F83 and66/67/69 in F101. Both recover all83
unknown coordinates up to the valid projective gauge, with one surviving key
branch. A wholly withheld random map verifies afterward on82 or67 observed
pairs respectively.

Sparse random PGL controls, seeds8317083 and8317101, sample25/25/9 true partial
edges. Their true branches survive; they are not called recovered or matched
plaintext controls. Separately, the audited full nine-message affine GAK
plants embed in PGL, with seeds8310183 and8310201 and all registered word
correspondences. Their true branches survive but remain incomplete, with81
and98 reference cases stalled before map13 respectively. Those real stalls
serve as regression controls for third-stage coverage. The F101 affine plant
observes50 labels in a multiplicative subgroup and is weaker than the random
projective controls.

Third-parameter positive controls, seeds8318083 and8318101, derive the true
`(c,k)` parent from unknown-coordinate12/12-edge partial maps, then enumerate
every third parameter for a dense map11. Only that planted true parent is
used for this calibration; it is not an exhaustive full-grid positive search.
F83 has one survivor recovering all83 hidden coordinates. F101 has one survivor
recovering80, correctly left underdetermined. All assigned coordinates match
the true hidden map. These controls distinguish parameter recovery from a
necessary-window pass and from plaintext recovery.

`mechanism_sources` independently exhausted PGL groups over F3,F5,F7: all
24/120/336 projective maps, 4180 ordered two-pair correspondences and1576
three-point correspondences, including infinity. The pair family covers
exactly every satisfying map; the triple action is unique; the reference
family covers exactly `infinity -> 0 -> 1`. Its review found the generic
omitted-reference coverage hazard above, which was fixed before stabilization.

## Deterministic artifacts

`python scripts/projective_coordinate_probe.py` regenerates the fast default
`results/projective_coordinate_probe.json` using only the standard library.
It contains first-stage certificates and controls and never reads a prior
result or optional audit. Its conclusions remain first-stage incomplete.

The complete third scan is separate:

`python scripts/projective_coordinate_probe.py --third-stage --third-output results/projective_coordinate_third.json`

It also regenerates the same default bytes. The optional audit stores complete
parameter coverage, exact outcomes, terminal-map counts, and per-parent SHA256
digests of ordered child parameters, new traces, failures, and coordinate
counts. Full child traces are checked in memory rather than saved hundreds of
megabytes. The digests alone are not standalone algebraic contradiction
certificates: verification requires the deterministic exhaustive rerun and
signed trace checks. Both artifacts have explicit LF newlines, no elapsed-time
or solver telemetry, and no external dependencies. Console progress is kept
out of the saved proof.
