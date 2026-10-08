# Counting complete states when the checksum is not injective

October 8, 2026. **A prospective family test, not an Eye decoder.**

The earlier [complete-state test](AFFINE_MOD101_STATES.md) required an injective
F101 potential. This test allows multiple complete states with the same
checksum. It asks whether a shared decoder with at most 101 complete states
can fit the first eight marker-omitted bodies while guaranteeing no adjacent
repeated output. The state cap is an explicit model assumption, not a
consequence of using arithmetic modulo 101.

## Family and quantifiers

One deterministic decoder has state set Q and one common reset state after
the omitted marker. Given the current complete state and the next ciphertext
label, its next state is uniquely determined. A deterministic plaintext encoder
with uniquely decodable selectors also has this property. Transitions and
state-dependent legal outputs are otherwise arbitrary; all history, clocks,
message identity and external policy affecting legality must be included in Q.

There is one arbitrary potential `Phi:Q->F101`, not assumed injective, and
constants `a!=0,b` such that every legal edge `u --c--> v` obeys

```text
c = a(Phi(v)-Phi(u)) + b mod101.
```

Every legal path avoids adjacent equal output labels. This is a hypothesis
about the encoder, not something proved for unseen paths by the sample.
All potentials, transition functions, plaintext alphabets, nonzero scales,
reset potentials and all 101 common biases are quantified. No correspondences
between plaintext passages, language assumptions or global 83-label cap are
needed. The observed packet itself uses labels 0..82.

## An independently checkable lower bound

Build the output-prefix trie of the eight bodies, with no edges across their
boundaries and no implicit reset edges. A common reset and deterministic update
mean identical output prefixes reach the same state. A trie node has one
incoming label (none at the root) and its observed outgoing label set. Terminal
nodes are ordinary visited states; they are not forced to equal the reset.

For each candidate bias b, integrate along the trie:

```text
R(root)=0,  R(child)=R(parent)+c-b mod101.
```

These residues equal `a(Phi(state)-Phi(reset))`. Distinct residues cannot
represent the same state, even when the potential is noninjective. Let D_b
be the number of occupied residues, including the reset's zero residue.

Suppose distinct nodes u,v have the same residue and the incoming label c at
u is an outgoing label at v (or vice versa). They cannot represent one state.
If merged, the observed edge into u could be followed by the observed c-edge
out of v, creating a legal path with output `c,c`. The complete-state premise
prevents unrecorded history from disabling this continuation.

Let B_b count residues with at least one such incompatible pair. Each occupied
residue needs one state; each conflicted residue needs at least two. Therefore

```text
|Q| >= L_b = D_b+B_b.
```

The certificate consists of a node for each occupied residue and one explicit
incompatible pair per conflicted residue. Nodes at different residues cannot
share their charged states. Taking `min_b L_b` handles every common bias.
Shared nonzero scale and initial potential disappear under normalization.

**Frozen decision:** reject the entire stated family with `|Q|<=101` only if
every bias gives `L_b>101`. Otherwise report inconclusive. No adaptive clique
search, parameter expansion or unknown-key solver follows this test.

This is a lower bound, not an exact minimum. In particular, a graph coloring
alone need not give a deterministic decoder: merged nodes with equal outgoing
labels must also have equal successor states. The test does not assume those
extra merge constraints are satisfied. It proves only that some merges are
impossible, which suffices for a lower bound.

## Controls, provenance and remaining scope

The [frozen protocol](../results/mod101_state_splits_v1/PROTOCOL.json) and
[source](../scripts/mod101_state_splits.py) precede the new packet run. Controls
enumerate all six-edge subsets on three states with noninjective potentials,
all F3 biases, and all paths through length four from each reset in every
admitted deterministic, repeat-free graph. The certificate must never exceed
the three states of the known realization.

A six-state F5 cycle with potentials `(0,0,1,3,2,4)` has outputs
`0,1,2,4,2,1`. It is repeat-free even across the cycle boundary, yet needs
two distinct states at potential zero; the certificate attains six. A separate
three-state F101 cycle with potential values `(0,0,1)` and bias 1 emits
`1,2,0`, checking that repeated potential values are allowed rather than
automatically rejected.

These visible synthetic controls test the property, not unknown-key recovery.
The first-eight packet is extensively reused, and the original message/trie
checksum claims already used all nine. No fresh holdout or reserved ninth
access is involved. The current test deliberately retains its post-marker
reset premise instead of assuming what the omitted markers do.

Independent body resets or biases, a different output law, additional states,
and a statistical rather than universal no-repeat rule remain outside this
rejection. A bound does not explain the selected message boundaries, trie
closure, plaintext or content. No community-first discovery is claimed.

```text
python scripts/mod101_state_splits.py --controls-only
python scripts/mod101_state_splits.py --output results/mod101_state_splits_v1/RESULT.json
```

The second command requires a fresh output path and refuses to overwrite a
record. Its result and independent review determine the observed outcome;
the proof and decision rule above remain frozen.
