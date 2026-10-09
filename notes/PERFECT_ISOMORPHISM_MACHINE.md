# When a finite machine is exactly a deck cipher

October 9, 2026. A constructive family theorem and known-machine classifier;
**not an Eye mechanism, key recovery or plaintext result**.

This completed an audit of the pre-existing `scripts/isomorphism_deck.py`.
**Wrap-up, October 9:** the original implementation is now retained in Git with
a one-line completed/superseded status; its audited body is unchanged. Removing
that first comment restores SHA-256
`e490f4725cf01c1496b6261d152ef6774a35342238d00a72f2f35284e21d67eb`.
The maintained adaptation is [perfect_isomorphism_machine.py](../scripts/perfect_isomorphism_machine.py).
Its frozen source and protocol retain their audit-time descriptions of the
original as untracked/untouched. No experiment was rerun and no authorship or
community-first claim is made for the earlier implementation.

**Source correction, October 9:** Lymm's July 31 formalization already contains
a broader finite reversible-state representation result, without our
transitivity restriction. The [source audit](SOURCES.md#october-9-lymms-formal-source-already-covers-two-local-theory-points)
identifies the exact theorems. The classifier and its controls below remain
valid within their stated domain; their representation conclusion is not a
new community result. We inspected the formal source but did not compile it.

## The family and the question

Let Q be a finite, nonempty set of states and A a finite, nonempty input
alphabet. Every input is legal at every state. On input a, output f_a(q),
then update q to T_a(q). Every T_a is a permutation of Q, and these actions
generate a transitive action on Q. Output functions may be noninjective,
and different states may be observationally indistinguishable. Let C be the
union of all values actually used by the output functions.

Perfect isomorphism means that for every finite input word, and every two
initial states, its two output strings have exactly the same equality pattern:
positions i and j match in one string if and only if they match in the other.
This is the definition used by Lymm's
[Perfect Isomorphism](https://github.com/Lymm37/eye-messages/wiki/Perfect-Isomorphism)
page. The [XGAK description](https://github.com/Lymm37/eye-messages/wiki/Extended-Group-Autokey-(XGAK))
allows a fixed shuffle and readout position for each input symbol and leaves
its coverage of all perfectly isomorphic ciphers open in that wiki discussion.
The later-inspected formal source distinguishes coherent from word-dependent
perfect isomorphism and resolves the finite reversible-state case more broadly.
The local result below
addresses only the finite, total, transitive permutation-transition family.
It does not settle that unrestricted question or show the Eyes satisfy its
premises. The same input word is given in the definition; it is never inferred
from similar ciphertext.

## Constructive equivalence

For a word u, write T_u for its sequential state update. Consider every
readout function that can be encountered after a prefix:

```text
F = { f_a composed with T_u : a in A, u any finite input word }.
```

Two distinct functions in F must differ at **every** state. To prove this,
take g=f_a composed with T_u and h=f_b composed with T_v. In one input word,
first execute u and emit a. Undo a and then u, return to the original state,
execute v, and emit b. Every inverse can be expressed using positive powers
of its finite-order input permutation. The two selected output positions
therefore evaluate g(q) and h(q) at the same original q. If those functions
agree somewhere and disagree elsewhere, this one word has different equality
patterns from those two initial states, contradicting perfect isomorphism.

Use the distinct functions in F as deck positions, and put g(q) at position g
in deck D_q. At a fixed q, all these values are distinct. Every c in C also
occurs in that deck: choose an a and r with f_a(r)=c; transitivity supplies a
word taking q to r. Thus evaluation at q bijects F with C. There are exactly
|C| positions, and each D_q is a permutation of the used output alphabet.

For action a define a position permutation P_a by g -> g composed with T_a.
Closure gives a position, and the inverse action makes this map bijective.
Then D_(T_a(q))(g)=D_q(P_a(g)). Read position f_a before applying this fixed
shuffle. These decks exactly reproduce the machine's outputs and transitions
for every input word and initial state. Different original states may give
the same deck; the construction preserves behavior without claiming a
one-to-one correspondence with internal states.

Conversely, any two initial decks on the same used alphabet differ by one
label substitution. Applying the same fixed input-dependent shuffles and
readout positions preserves that substitution, and hence every equality
pattern. This proves sufficiency as well as necessity within the stated family.

The induced action on deck positions need not be transitive. For example,
constant but distinct action outputs yield fixed positions even if the hidden
state transitions are transitive. This theorem alone does **not** justify
restricting an XGAK search to transitive subgroups of S83.

## Executable decision and falsifier

The classifier starts with the immediate readouts and closes them under
precomposition by each transition. At each state it records which accepted
function owns each output value. A new function either duplicates an old one,
differs from every old one everywhere, or partially agrees with an old one.
The last case returns the positive input word constructed above, two output
indices, and equal/unequal starting states. Literal replay checks the witness.

Before rejection, at most |C| distinct functions can be accepted. Thus the
algorithm need not enumerate the possibly much larger generated state group.
On acceptance it supplies the decks, position shuffles and readout positions.
Transition equivariance and readout equality can be checked directly for every
state and input; these finite identities establish replay for all word lengths.

Distinct immediate readout positions are equivalent to unique one-step input
decoding given the current deck. The decoder is explicitly known-model: it
does not infer the machine from ciphertext. With pre-update readout position
r_a, no adjacent repeat for any ordinary input word is equivalent to
r_a != P_a(r_b) for every input pair a,b. Resets or other framing operations
must be modeled separately before applying that assertion across boundaries.

## Validation scope and practical implication

The frozen validation uses only synthetic, fully specified machines. Its
independent oracle explores pairs of machine states together with the partial
output bijection accumulated along a common input word. A mapping conflict
directly violates the equality-pattern definition. Finite exhaustion of this
product graph checks all word lengths for the tiny cases; it does not use the
readout-orbit lemma as its decision rule. The protocol lists the complete tiny
table census, larger positive examples and boundary cases before execution.

Nonbijective transitions, multiple state orbits, state-dependent legality,
and word/phrase-only isomorphism remain outside the classification. Outputs
that merely happen to share a pattern do not establish universal perfect
isomorphism. A finite observed Eye corpus cannot supply the full transition
and readout tables required as input. In particular, passing synthetic known-
model decoding is not the planted unknown-key recovery gate.

The useful reduction is conditional: a fully specified proposal in this family
either has an exact deck representation or a checkable violation of perfect
isomorphism. Extra hidden state and nonlinear readout formulas within those
premises do not create a new output-behavior class. This does not explain
mod-101, choose shuffles, identify a language, or validate any Eye plaintext.

Reproduce the frozen checks with:

```powershell
python scripts/check_perfect_isomorphism_machine.py --verify
```

Sources, limits, budget and expected rules are recorded in
[PROTOCOL.json](../results/perfect_isomorphism_machine_v1/PROTOCOL.json).
