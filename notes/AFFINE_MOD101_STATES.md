# Can mod-101 closure come from differences of encoded states?

October 8, 2026. **Family tests, not a decoder.** These tests use the previously
examined first eight marker-omitted bodies. They read no ninth body and make
no holdout or community-first claim. The old checksum/trie observations already
used all nine messages.

Raw differences offer a concrete reason for a zero sum: summing differences
returns the final state minus the initial state. This avoids appending check
symbols, but it still needs an explanation of which message boundaries close
and why the prefix-trie sum closes. The tests below check what those states
could represent before attempting plaintext recovery.

## Arbitrary keyed units require a large inventory

Work in F101 and assume

```text
c_i = a (x_i - x_(i-1)) + b,
x_i = f(plaintext_unit_i),  a != 0.
```

The key `f` is any fixed deterministic mapping to field values. There is no fixed
ASCII alphabet, assumed phrase, or language score. The prior state `x_-1` is arbitrary;
it may lie inside or outside the text codebook and is not counted as an extra
plaintext unit. All scales, offsets, seeds and keyed mappings are quantified.

For each possible offset `b`, compute only the post-output residues

```text
R_i(b) = sum(c_0,...,c_i) - (i+1)b = a (x_i - x_-1).
```

Distinct residues require distinct plaintext units: for any deterministic map,
`|{R_i}| = |{f(unit_i)}| <= |{unit_i}|`. With an injective map, equal residues also
imply equal units; with a noninjective map they need not. Scale and seed cannot
change the number of distinct field states. Taking the minimum over all 101
offsets is the **exact smallest abstract unit inventory** for one body. The
converse is constructive: set scale 1, seed 0, and assign one unit to each
distinct residue; differencing reproduces every output. That attaining map is
injective, which remains an allowed special case when general maps are allowed.
Those abstract units are not recovered letters or meaningful text.

| Body | Minimum units over all offsets | Minimizing offsets |
| --- | ---: | --- |
| E1 | 55 | 73 |
| W1 | 56 | 88 |
| E2 | 60 | 33 |
| W2 | 54 | 80 |
| E3 | 67 | 53, 63 |
| W3 | 62 | 23 |
| E4 | 64 | 14, 25, 69 |
| W4 | 63 | 93, 98 |

The nested corpus bounds are:

- **67 units** with independent offsets, scales, seeds and unit mappings for
  each body. This is a minimum common abstract inventory size when each body
  may embed that inventory separately.
- **72 units** with one shared offset but separate embeddings. This is also
  a necessary bound for a stricter shared-codebook model with arbitrary resets.
- **100 units** with one shared scale, offset, post-marker reset and field
  codebook. Offsets 1, 20 and 39 attain that exact abstract minimum.
- **101 units** in the last model with zero offset, the direct raw-difference
  interpretation in which sums telescope without a length correction.

Thus no fixed unit inventory of at most 66 types fits even the relaxed per-body
model, including a many-to-one unit map. This does not exclude a language, a
larger token inventory, contextual unit encodings, nonlinear output relabeling,
or hidden state.
Markers are omitted throughout; the published full-message checksums include
markers, so their boundary interpretation is not silently imported here.

The [frozen protocol](../results/affine_difference_inventory_v1/PROTOCOL.json)
and [result](../results/affine_difference_inventory_v1/RESULT.json) retain every
body/offset count. Exhaustive forward encoding of small fields covers 84,534
encodings and all 1,143 resulting ciphertext words. Another 32 F101 plants
check 4,480 states and every offset's converse construction. An independent
implementation verifies all 808 actual counts and the cross-body vectors,
as recorded in the [review](../results/affine_difference_inventory_v1/REVIEW.json).
These are property controls, not blind key-recovery calibration.

**October 8 scope correction:** the original frozen protocol assumed injective
unit maps. An earlier version of this note incorrectly listed noninjective
unit maps as an escape from the inventory lower bound. The inequality above
removes that unnecessary assumption; all saved counts and the attainable
67/72/100/101 minima are unchanged. Two independent reviewers checked the
extension without reading the packet again. The
[correction receipt](../results/affine_difference_inventory_v1/UNIT_MAP_SCOPE_CORRECTION.json)
preserves the distinction from the later window and complete-state theorems,
where noninjectivity really does break the stated contradiction.

## A strict 83-output difference code needs restricted transitions

Let A be the used field-state set in E3. Every offset gives `|A|>=67` by the
verified census. For every displacement d, the sets A and A+d each have at least 67
elements in a field of size 101, so they intersect. Therefore `A-A=F101`.
If every ordered pair of those states is a legal transition, the affine
output `a(y-x)+b` takes every one of the 101 values, for every nonzero a and
every b. No codebook with unrestricted succession can both fit the verified
state count and guarantee a legal output alphabet of at most 83 labels.

This is a pigeonhole proof over every codebook, including images of many-to-one
unit maps; it needs no search or new raw-input run. It requires both unrestricted
succession and a **global** range rule. The observed 83 labels alone do not
establish the latter. A language or encoder may restrict which pairs are legal.
For example, an interval of 42 states has 83 possible differences, but its
state count is too small for the observed bodies under this raw-affine framing.
The numerical identity `83=2*42-1` does not supply a viable model.

## Overlapping groups fail for every fixed length of two or more

A larger inventory might mean that `x_i` represents a plaintext bigram, trigram,
or longer sliding window. Define that model precisely: one injective keyed
mapping sends every used window of one fixed length `L>=2` to F101; successive
outputs advance the window by exactly one underlying symbol. The underlying
alphabet is unrestricted. There are no internal resets or variable window
lengths. The initial pre-output state remains arbitrary.

For a candidate offset, integration again recovers window-state identities
up to a bijective affine relabeling. Give each observed state `r` two graph
vertices: `Left(r)` for its suffix and `Right(r)` for its prefix. An observed
adjacent state pair `u,v` supplies an edge `Left(u)--Right(v)`, expressing
equality of the two strings of length `L-1`. Include isolated endpoint copies
and never add an edge across a body boundary.

If different states `u,v` have connected left copies **and** connected right
copies, their suffixes and prefixes are both equal. Those two ranges cover
every character of the full windows for **all L>=2**. The windows must then
be equal, contradicting their different keyed states. This is an entire-family
certificate, not a search through a maximum window length or alphabet size.
For L=2 the converse also holds: a state's pair of component IDs supplies a
valid abstract bigram if all such pairs are distinct. That construction does
not guarantee a longer-window embedding or meaningful language.

All 101 offsets fail separately for **E2, E3, W3, E4 and W4**. E1 leaves offset
57; W1 leaves 80; W2 leaves 22, 31 and 91. Hence even unrelated offsets, scales,
seeds and injective window codebooks for every body cannot fit this family.
There is also no common-offset survivor and no pooled common-reset survivor.
Pooling is valid only with a common scale, offset, seed and codebook; it is
not used to strengthen the independent-reset claim.

A small illustration at E1, offset 1, uses distinct states 9 and 11:

```text
Left(9) -- Right(71) -- Left(11)
Right(9) -- Left(71) -- Right(11)
```

The four edges occur at within-body transition indices 26, 7, 25 and 8.
They force states 9 and 11 to encode the same window. That single example
does not rule out the other offsets; the complete certificates do.

The [overlap protocol](../results/affine_difference_inventory_v1/OVERLAP_PROTOCOL.json)
was frozen after the inventory result and before this new computation. Its
controls compare 363 three-state words against an independent exhaustive
character-equality-partition oracle, plus 56 valid sliding-window plants.
Independent BFS replay agrees on all **909 graphs** and verifies paths for
all **904 collision certificates**. See the
[result](../results/affine_difference_inventory_v1/OVERLAP_RESULT.json) and
[review](../results/affine_difference_inventory_v1/OVERLAP_REVIEW.json).

The graph theorem was already used on direct ciphertext labels in the
[earlier overlap work](LUNA_BREADTH_CHECKPOINT.md#independently-verified-overlap-models).
Here it acts on integrated states and exhausts the unknown offset. This is
a new application in this repository, not a claimed new theorem.

## A running affine machine state also has a strict boundary

The states need not stand for text units at all. Consider instead a scalar
machine state `s` in F101, a fixed selector book, and actions

```text
T_p(s) = A_p s + B_p,  A_p != 0,
output = q (T_p(s)-s) + b,  q != 0.
```

Assume every selector is legal at every reachable state, the output uniquely
determines the selector given that state, and the **entire legal output
alphabet has at most 83 labels**. This last condition is a property of the
proposed encoder, not a conclusion from the finite observed sample. Parameters
and reset states may be arbitrary; no plaintext correspondences are assumed.

Let G be the finite affine group generated by these actions. Their reset orbit
is reachable using positive action words: an inverse is a positive power of
the same finite-order action. Integrated output still has the form
`R_i(b)=q(s_i-s_-1)`. Therefore E3's verified lower bound forces its orbit to
contain at least 67 states, for any choice of output bias and scale.

If the orbit is all F101, an action with `A_p != 1` produces all 101 outputs
as the initial state varies, violating the global output cap. Thus every
action has `A_p=1`; its output `q B_p+b` is independent of state.

If the orbit is proper, G contains no nonzero translation, since any such
translation is transitive over the prime field. Projection onto the multiplier
is then injective, so `|G|` divides 100. Averaging `g(0)` over G gives a common
fixed point z. After translating z to zero, every action is multiplication
by `A_p`. A nonfixed orbit has size dividing 100; the only divisor at least
67 is 100. On that orbit, any action with `A_p != 1` produces 100 distinct
outputs, again too many. All identity actions would give a singleton orbit,
contradicting the same inventory bound. The proper-orbit case is impossible.

Thus only translations with **static selector outputs** remain. This reduces
the stated family to stationary substitution; it is not an exclusion of all
stationary encodings. State-dependent selector legality, noninvertible updates,
nonlinear output labels, larger output alphabets and extra state escape the
premises. If the 83-label limit is only empirical, this proof cannot be applied.
Two independent reviewers checked this reduction; it needs no further raw
input or numerical sweep beyond the already verified E3 bound.

## A complete scalar state cannot enforce no repeats with one common offset

The next test removes the affine-action and always-legal-selector assumptions.
Let the **complete Markov state** have an injective potential `Phi` into F101,
with output `c = q (Phi(next)-Phi(current)) + b`, where `q != 0`. Transitions
may be arbitrary, nonlinear, noninvertible and legal only at selected states.
Assume every legal path forbids adjacent repeated output. This is an explicit
encoder guarantee; the observed lack of repeats alone does not establish it.
The state must include all history or external policy affecting which actions
are legal. In particular, a hidden previous-output register would change the model.

Integration recovers `R_i = q (Phi(state_after_i)-Phi(initial))`, with `R_-1=0`.
If two events `i,j` have the same output and `R_i=R_(j-1)`, event i ends at
exactly the state where event j starts. Their observed legal transitions can
therefore be composed into a legal repeated-output path, a contradiction.
The events need not be adjacent in the observation. They can even be the
same event: output `c=b` is a self-loop and its legal transition can repeat.
No assumed plaintext correspondence or unique selector decoding is needed.

All 101 common offsets are rejected. A two-body certificate suffices:

| Body | Offsets without an observed-edge contradiction |
| --- | --- |
| E2 | 27, 58, 67, 74, 79, 82, 94, 100 |
| E3 | 10, 34, 51, 84, 85 |

Those sets are disjoint. The result permits arbitrary independent initial
states, scales and transition relations in the bodies. It does require one
common output offset. **Separately chosen offsets for each body survive this
test:** every body has at least one offset without a contradiction. Passing
this necessary condition does not supply an encoder or meaningful plaintext.
At zero offset, a particularly simple witness is E1 event 31 (zero-based):
output zero leaves normalized state 18 unchanged, so that legal transition
could immediately repeat.

The [protocol](../results/affine_difference_inventory_v1/MARKOV_PROTOCOL.json)
and source were frozen before the new calculation. Controls exhaust all 512
directed graphs on F3 and compare against literal two-step path enumeration;
24 walks through valid nonlinear graphs check 2,880 events. These controls
may use all 101 output labels: the theorem does not need the 83-label cap.
Independent pairwise prefix-sum replay verifies all 808 decisions, including
733 contradiction certificates and 75 cases without an observed-edge clash.
See the [result](../results/affine_difference_inventory_v1/MARKOV_RESULT.json)
and [review](../results/affine_difference_inventory_v1/MARKOV_REVIEW.json).

Noninjective potentials, additional state, changing offsets, nonlinear output
relabeling and a statistical rather than universal no-repeat rule remain
outside this rejection. It is not an exclusion of general mod-101 or finite-state
ciphers. Like the preceding tests, it uses the reused first-eight packet only.

## Reproduction and remaining scope

```powershell
python scripts/affine_difference_inventory.py --controls-only
python scripts/affine_difference_overlap.py --controls-only
python scripts/mod101_markov_norepeat.py --controls-only
```

To reproduce actual records, run the commands in the respective protocols
with a fresh output path. All three scripts refuse to overwrite an existing result,
pin the input bytes and validate the eight-body framing. The inventory's
independent review additionally binds its extracted paths to the explicitly
named body rows. Only Python's standard library is required.

The nearby [F83 difference model](PLAINTEXT_DIFFERENCE_WHOLEWORD.md) uses a
fixed ASCII-like rank book and an unknown arbitrary output permutation; it
remains a different unresolved problem. Earlier raw ciphertext-feedback
bounds also address different equations. No stopped recovery search was
reopened here. No model above explains the selected message closures and
the trie closure together, and no Eye plaintext or key has been recovered.
