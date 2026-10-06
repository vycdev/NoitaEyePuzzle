# Cyclic-pool pair-compatibility screen

## Prior coverage and scope

`notes/HOMOPHONES.md` and `scripts/homophone_probe.py` test round-robin consistency only after registered cross-body alignments are assumed to be equal plaintext. The note explicitly leaves arbitrary stationary pools open when those conditional correspondences are removed. The graph condition below does not use aligned windows, plaintext equality, a language model, or motif selection.

The tested model is narrower than arbitrary homophonic substitution: all 83 card labels are partitioned into disjoint nonempty pools; each occurrence of a plaintext class emits the next card in its pool cycle; no event is skipped. For a necessary-condition relaxation, allow each body to have an arbitrary starting phase and even an independently chosen cyclic order for each pool. This is broader than one fixed cycle order shared by all bodies.

## Pair theorem

Fix two distinct labels `a,b` in one pool. In a body, the pool emissions repeat a cyclic ordering that contains each member once per cycle. Projecting the body onto `{a,b}` removes all other pool labels and all other plaintext classes. One copy of the pool cycle contains exactly one `a` and one `b`; repeating that cycle therefore produces an alternating `a,b,a,b,...` projection, possibly truncated at either end. An arbitrary initial phase only changes which of the two labels appears first. Thus, in every body, the projected pair has no equal adjacent symbols and its counts differ by at most one. The count condition follows from alternation but is retained as a useful explicit check.

Construct a compatibility graph with one vertex per card and an edge when this condition holds independently in every tested body. Every true pool is a clique. Consequently any independent set in this graph contains at most one member of each pool, so its size is a certified lower bound on the number of active plaintext classes/pools. A greedy independent set is only a lower-bound certificate; it is not the exact maximum or a clique-cover optimum. A large witness can exclude a proposed small alphabet, while a small witness does not establish that a model exists.

Pairwise compatibility does not certify a *single fixed cyclic order* across bodies. The synthetic bodies `abcabc` and `acbacb` give a compatibility `K3`, but require opposite cycle orientations. The graph condition remains necessary for either fixed-order or per-body-order variants, and intentionally makes no sufficiency claim.

## Synthetic controls

The frozen source uses 83 labels split into 27 pools (two size four and twenty-five size three), with nine synthetic bodies, arbitrary phases, and independently shuffled pool orders per body. It verifies all 87 within-pool pairs remain compatible, all three malformed projection controls are rejected, the greedy independent-set witness has size 11 (at most the planted 27 pools), and the fixed-order `K3` counterexample. These are synthetic theorem controls only; there was no actual-input access.

For any future screen, save the compatibility rule and an explicit pairwise-incompatible label set as the certificate. Report the witness size as a lower bound on pools, not an exact alphabet count or a recovered plaintext. Pair compatibility cliques can include false joins, especially when a pair is rare in the tested bodies.
