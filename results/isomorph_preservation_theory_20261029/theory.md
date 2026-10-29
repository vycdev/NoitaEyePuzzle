# Preservation statements fixed before the saved-packet length census

Let F_a(x) be the emitted label and G_a(x) the next complete state. Include
clock phase, previous face, ages, other-body data and randomness tapes in x.
Compare two starts x,y on the same word w. A length-r isomorph is a single
partial injection m satisfying m(c_i)=d_i for every i<r. Equivalently,
c_i=c_j iff d_i=d_j for all i,j<r. This equality-kernel condition is necessary
and sufficient: one direction follows from injectivity; in the other, define
m(c_i)=d_i and complete the unused alphabet arbitrarily. The first conflict,
not the first unequal ciphertext label, ends survival.

For a specified full label permutation sigma, define R_sigma to contain
exactly those state pairs whose entire continuation trees are sigma-related.
Then (x,y) is in R_sigma iff for every input a,
F_a(y)=sigma(F_a(x)) and (G_a(x),G_a(y)) is in R_sigma. Necessity follows by
testing a and every suffix; sufficiency follows by induction on word length.
This is the greatest output-compatible bisimulation. It is a necessary and
sufficient condition for a single fixed sigma on every continuation, stronger
than an isomorph selected separately for each finite observed passage.

A useful sufficient implementation condition is a label group action H_sigma
with F_a(H_sigma x)=sigma F_a(x) and G_a(H_sigma x)=H_sigma G_a(x).
Only related start states are covered. For decks D:sites->labels, equal reader
sites and common right actions D'=D U_a give E'=sigma D U_a whenever E=sigma D.
Thus the full relative label map E D^-1 is constant. The relative site map
D^-1 E instead evolves by U_a^-1 (D^-1 E) U_a: it is conjugated, not arbitrarily
mixed. Do not confuse these two coordinate conventions.

Online previous-face avoidance is equivariant if previous faces also transform
by sigma: their physical sites agree, so the same positional swap is performed.
It does NOT intrinsically destroy isomorphs. An arbitrary initial previous face
can cost the first tick; choose the map after that tick's guard. A read frame
depending on the last H plaintext letters agrees after H shared letters; if
all remaining updates are equivariant, a new isomorph then survives the rest
of the copied run. TS4 has H=4. Fixed-action TC/Q4/QM8 have H=0 and inactive
guards. Infinite survival here is conditional on continuing equal plaintext.

Face arithmetic, face-dependent ranking, restoration toward a second deck,
expiry/reconstruction, phase, and external-body state are potential obstructions,
not universal exclusion theorems. They break preservation only when they violate
the above commuting equations on reachable paired states. Equal clock phases,
symmetry-preserving face rules, and synchronized age state are exceptions.
For a periodic schedule period q, offset delta=0 mod q is a sufficient phase
alignment; otherwise compare actual relative actions/reader banks. Finite memory
H may synchronize contexts but does not itself cancel an absolute clock.

Across three simultaneous related states the maps sigma_ij=H_j H_i^-1 obey
sigma_jk sigma_ij=sigma_ik on their domains. Across offsets or disjoint runs the
starting states and therefore sigma may differ. Same pair plus same offset
does not assert one permanent map. Local invariance alone supplies no positive
lower bound on any of the six empirical structure floors: source copy lengths,
offset multiplicity, overlaps, repeat strength, and map diversity also matter.
A static substitution preserves every copied word but all its maps commute.

Exact survival prediction for any fixed mechanism parameters theta:
augment the paired state with a partial injection m, update both machines on
the shared input, extend m by the new arrow, and kill the path if extension
is not injective. Given deterministic w this gives the first conflict exactly.
For a source Markov state z with input probabilities P(a|z), the substochastic
matrix K_theta on (x,y,z,m) satisfies S_theta(r)=v0 K_theta^r 1,
Pr(L=r)=S_theta(r)-S_theta(r+1), E L=sum_{r>=1}S_theta(r).
This is a parameter/source-dependent prediction, not a constant universal rate.

An interpretable special case is independent uniform no-double label chains on
n labels. After the first arrow, with k mapped labels, live mass goes k->k+1
with (n-k)^2/(n-1)^2 and k->k with (k-1)/(n-1)^2; all other mass dies.
Start at k=1 after one symbol. It predicts birthday-scale, rather than linear-n,
survival. It is exact only for that chain model, an approximation for hash-bank
encoders, and is not automatically applicable to clock-deck reconstruction.
Dependence in saved source copies prevents independent-passage significance claims.
