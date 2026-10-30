# Framing audit, step402

For K0, the deck is a permutation and the reader sites are distinct. Equal
reset plaintext prefixes give identical complete states. At that state,
different next input letters produce different faces, and equal input letters
produce equal faces. Thus plaintext and ciphertext have the same exact
longest-common-prefix tree. An alphabet of size A cannot realize a fork of
arity greater than A, regardless of the actions, number of cards, subsequent
letters or computation budget.

The published forks have arities 2,3,2,3,3 at depths 2,5,9,20,24. Replacing
every depth d by ceil(d/4) gives depths 1,2,3,5,6, retaining all arities.
The thirteen outgoing fork edges have A^13 assignments. Independent sibling
distinctness gives product (A)_2^2 (A)_3^3: zero for A2, and 7776 for A3.
The exhaustive product iterator checks all 8192 and 1594323 assignments,
respectively, against this separate closed-form calculation.

Existence for A3 is verified physically, not inferred just from arity. Fix
readers (0,1,2), enumerate even actions U_a satisfying U_a(b) != a for every
reader b, and use D=id. For N4 there are 3 even choices per letter; for N5
there are 24. Taking the common shuffle S=id gives T_a=U_a. Every even
permutation of four or five sites has transposition distance at most four,
so identical transposition pairs pad its expression to exactly four or eight
swaps. These witnesses therefore lie in the requested TC4/TC8 positive
support. Every legal fork assignment is filled into the full toy tree,
encrypted under an explicit witness, checked for the exact 36 LCP relations
and no adjacent repeats, and decoded with a separate face-location inverse
implementation. Random plants also vary the legal actions and ordinary edges.

The expected A2 *negative control* passes. It is the additional requirement
of 32 *positive framed plants per cell*, including the A2 cells, that cannot
pass. Treating those cells as negative-only would resolve this particular
contradiction, but would amend the requested controls. No such amendment is
made here, and an empty set is not sampled or reported as 32 successful plants.

For a smallest leaf-preserving **topological** repair at A2, replace each
ternary fork by a two-level binary fork, encoding its children as 0,10,11.
Each three-child vertex needs at least two binary branching vertices in
place of one; three distinct ternary vertices therefore need at least three
extra branching vertices. This construction attains that lower bound. It
adds three unique trie edges, adds nine body character occurrences, and
changes the exact shared-opening matrix. It is a diagnostic construction,
not a replacement fixture used in a fit. Deleting leaves or allowing a new
reset would define a different notion of smallest change.

There is a separate algebraic issue for a future protocol: N4/A3 with a free
source has log2(N-1)-h = log2(3)-log2(3) = 0. Its frozen scaling prediction
has no finite denominator. No finite threshold or residual should be invented
for that cell. This observation does not constitute a measured curve or a
scaling-test result, and no cell is silently removed from the acceptance rule.
