# Context-action preservation certificate

Represent a labelled deck as a bijection G from sites to labels. Every selected
machine has fixed injective readers r_a, decoded suffix h of length H, and a
keyed permutation U(h,a). It emits G(r_a), then sets G'=G o U(h,a) and
h'=suffix_H(h,a). All bodies reset the same deck and sentinel suffix.

If h1=h2 and G2=sigma o G1, both next outputs obey c2=sigma(c1), and
G2 o U=sigma o G1 o U. Induction preserves the same full sigma forever
under a common decoded suffix. Arbitrary entering decks have the unique
sigma=G2 o inverse(G1). After H common letters the contexts agree, so the
fixed relation holds from position H onward. It is not asserted for the
first H letters. Decode each letter by finding its unique reader in the
current deck, then apply the identical keyed transition and suffix update.

The legal-key condition is r_a not in {U(h,a)(r_b): all b}. Therefore the
last emitted label G(r_a) is absent from every next possible reader, for any
history, next letter, or deck. A whole context/letter map is resampled until
this condition holds; there is no online face-dependent repair or score
conditioning. Maps are a deterministic PRF of the frozen seed/context/letter,
so repeated access does not consume new entropy. Finite context tables are
part of the key law even when constructed lazily.

AC3 and DC3 use different conjugacy charts for different contexts. Products
of their transitions are not confined to one common affine/dihedral label
group. The old global-coordinate obstruction is not an obstruction to this
law. They are not TS4: there is no permanent fixed-letter action multiplied
by a temporary reader frame. DP2 has dense independently keyed context
permutations, not TC's common shuffle plus private fixed-letter swaps.
These are non-TC machines in that concrete sense, while still belonging to
the broad permutation-state/context family. Preservation does not imply
any of the six frequency floors, b/C6 containment, late returns, or language.

TINY.json checks all 120 five-site decks and all 120 output relabellings,
every binary H-context and next input, all context-pair/common words of
length H+2, and all binary eight-letter roundtrips. It tests the production
transition construction, including legal-key rejection. The algebra above
is the universal proof; exhaustive finite checks are implementation controls.
