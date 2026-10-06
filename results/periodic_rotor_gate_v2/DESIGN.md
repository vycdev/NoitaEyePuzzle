# Ciphertext-side periodic rotor: finite model and scope

## Frozen hypothesis

For each independently reset body, positions are zero-indexed and phase zero begins at the first ciphertext symbol. Let the plaintext identities be `p_i in {0,...,K-1}` and let `E` be an injective map from those identities into the 83 observed labels. Let `pi` be a permutation of all 83 labels. For a declared period `T` in 25 through 32, encode

`c_i = pi^(i mod T)(E(p_i))`,

with the wrap condition `pi^T = id`, equivalently `ord(pi) divides T`. Each body resets phase to zero; the key `(E,pi,T)` is shared. The model says nothing about initial markers, which are excluded from the body stream. This is a specific ciphertext-side rotor, distinct from the prior decoder-side shared-base-map partial coloring design.

The period family is finite in T but enormous in keys. The condition `pi^T=id` is the necessary wrap condition. Requiring exact order T would be an unjustified restriction: e.g. order 15 is valid at T=30, and identity is valid at every T.

## Structural test of the old coloring idea

The prior coloring subconstraint required one static injective label-to-character map. That is not necessary for this model because phase transforms the ciphertext label before its base-map inverse. In the two-label synthetic control, `E(A)=0`, `E(B)=1`, and `pi=(0 1)`: plaintext `A,B,A,B` emits ciphertext `0,0,0,0`. A static map from label 0 to one plaintext identity would reject this valid rotor. Therefore phase-cooccurrence clique coloring against one shared map cannot be carried over as an exclusion.

A correct model would instead need to find one common permutation satisfying all phase-linked constraints. With unknown plaintext, unknown E, and arbitrary pi subject only to `pi^T=id`, no cheap ciphertext-only strengthening beyond per-phase support size has been established here. At each phase r, its observed support is contained in `pi^r(im(E))`; all these supports are subsets of iterates of one K-set, but observed omissions prevent equality or a useful standalone overlap invariant. This gate therefore does not claim an Eye-data prediction or exclusion.

## Controls

`controls.py` implements the encoder, inverse decoder, image checks, and exact divisibility condition on permutation order. Synthetic positives cover exact order 25 at T=25, proper-divisor order 15 at T=30, and order 1 at T=32; each round-trips and resets independently at body start. Negatives reject order 3 at T=4, a noninjective E, and a ciphertext label outside the phase image. A separate counterexample shows why a static shared-map coloring constraint is unsound for ciphertext-side rotors.

These controls validate this finite model implementation and the order-divides-T rule. They do not identify the Eye mechanism, provide a key, or establish actual-message compatibility. No actual input was accessed.

## Recovery gap

A next actual-data experiment needs a frozen authorized snapshot and a full recovery/verification plan that can handle the coupled unknowns: plaintext identity sequence, injective E, and a common order-dividing-T permutation. The full permutation is not identifiable from a short excerpt, and unused codebook entries are not recoverable from ciphertext that never exercises them. Candidate acceptance must replay every included body exactly and report unused-key ambiguity. The initial markers and ninth message remain separate obligations for any eventual all-nine solution.
