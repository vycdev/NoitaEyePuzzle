# Leading CL actions with free card names

Plaintext is A27, a-z then space. Each of nine bodies resets to a shared free
83-card naming. The public glyph IDs0..82 are fixed; q[label] is its initial
site. Emit the card at3a, then pull Dnew[i]=D[T_a((i+1)mod83)]. The four
keyword symbols w0..w3 range independently over0..26; action a uses w[a mod4].
T preserves the27 reader sites and their56-site complement. Inside each
group, sort rank r by ((r+a+3w)mod5,(r+2w+floor(a/3))mod n), then advance
1+(a mod3) in that route. This is the unchanged968/974 CL generator.

The outer domain is all27^4=531441 nominal action keywords in numeric order.
An exhaustive call visits them all; a capped call reports only the visited
prefix and leaves the current naming subtree unfinished. No quotient or
whole-keyword-class refutation is claimed.
For each keyword, every supplied prefix path forces q(label)=initial site;
both directions of the naming bijection are checked. Full paths are computed
with literal site-to-initial-site decks. Every body begins from identity sites.

For latent text, named frontier labels force their unique reader and letter.
Unbound frontier labels acquire the intersection of their available initial
reader sites across every body currently showing that label. The label with
the smallest remaining domain branches first, ties preferring more simultaneous
occurrences; values are ascending initial-site indices. This maintains one
global naming. It does not use a language model, dictionary, corpus lookup,
passage positions, planted key, or planted letters beyond the supplied crib.

For reset bodies with identical ciphertext prefixes, injective readers and
deterministic actions imply identical plaintext prefixes by induction, even
with no supplied letters. Thus the shared-opening equality constraint requires
no separate free plaintext equality variables. Passage constraints are checked
in plant generation, and are not supplied to the solver.

A leaf completes unobserved names in lexicographic order. It represents exactly
factorial(unseen labels) complete namings with the same plaintext and ciphertext.
Reduced controls instead enumerate every such naming completion. Every emitted
witness is decoded and re-encrypted by independent literal card trajectories.
An exhaustive zero is EMPTY; a clock cap is UNKNOWN, and a witness limit is
WITNESS_LIMIT. A cap never supplies an exclusion or a recovery success.

The independent checker recomputes CL permutations, moves physical cards by
the inverse pull and verifies all plaintext and ciphertext symbols. The solver
sees only its serialized keyword domains, supplied naming constraints, ciphertext
and crib. Evaluator answers are separate files. This is procedural separation
within one executor, not OS-enforced or independent human blinding.
