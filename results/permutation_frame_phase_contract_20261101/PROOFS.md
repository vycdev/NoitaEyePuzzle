# Prospective phase and transport contract — step822

All statements quantify over every integer N>=3 and finite word w in
{0,...,N-1}^L. No observed puzzle input is used. A phase s in {0,...,N-1}
places observed index i at coordinate s+i, with frame floor((s+i)/N).
The broad family consists of arbitrarily extendible concatenations of full
permutations, with unequal labels on every adjacent frame boundary. This is
strictly broader than PF's rank-restricted codebook. A reset-aligned body uses
s=0. An arbitrary fragment has one existential s FOR THE ENTIRE WORD. A crop
of a codeword inherits its original origin and coordinate; knowing that origin
fixes s, and forgetting it permits one common existential s, not one per block.
The broad inventory reset has no virtual previous label; an explicitly supplied
previous label p additionally requires w[0]!=p. PF supplies p=0 at body reset.

## Exact criterion, including the extension theorem

A given phase is feasible iff (a) w[i]!=w[i+1] for all adjacent observed sites,
and (b) every observed portion of each induced frame has distinct labels.
Necessity follows immediately from full permutations and boundary no-doubles.
For sufficiency fill each missing slot of each intersected frame, in any order,
with the labels missing from that frame. This is possible exactly because (b)
holds. Only the first frame can have unobserved prefix slots and only the last
can have unobserved suffix slots (possibly the same frame). Every boundary
BETWEEN intersected frames is inside the observed interval, so its endpoints
are fixed by w and are unequal by (a); completing edges cannot change them.
Choose an exterior predecessor permutation ending differently from the first
completed label, and an exterior successor permutation starting differently
from the last completed label. Such choices exist for N>=2. Repeat the successor
permutation forever, and the predecessor forever backwards: their first and
last labels differ since N>=2. This proves two-sided arbitrary extension,
and hence any desired finite extension, with no hidden edge condition. For
L=0 use the identity permutation repeated. N=1 would fail; we do not claim it.
If a virtual predecessor is explicitly imposed at a reset, check that boundary
too. With known crop context, additional fixed neighboring slots/codebook ranks
must be checked; the broad existence theorem does not override that context.

Rejection certificates are an adjacent equal pair or a pair of equal sites
in one induced frame. An accepting certificate is the completed intersected
frame chain and two exterior guard permutations. The physical validator checks
the original word at phase, every full inventory and every boundary.

## Exact short-window obstruction

For 0<L<=N at most two frames intersect w. A label of multiplicity>=3 makes
every phase impossible. If labels repeat, each must occur exactly twice, at
i_a<j_a. An internal cut c is the index of the first symbol of frame two.
Precisely the cuts satisfying max_a(i_a+1)<=c<=min_a(j_a) are possible, provided
there are no adjacent doubles. Every such c is internal (1<=c<L) and corresponds
to exactly phase s=N-c. Thus feasible-phase count is
max(0,min j_a-max i_a), after checking multiplicities/no-doubles. The inequalities
are strict on the left endpoint i_a<c and weak on the right c<=j_a; a cut at i_a
does not separate that pair. Without any repeats ALL N phases are feasible.
The empty word also admits all phases. Crossing/nested repeat spans may share
a cut; disjoint spans cannot. A single pair admits exactly its distance j-i
phases, unless it is an adjacent double, which admits none.

For L>N apply the criterion at EVERY induced boundary. Equivalently consider
consecutive occurrences i<j of each label: if j-i>=N they cannot share a frame;
otherwise s must belong to {(-b) mod N : i<b<=j}. Intersect these cyclic arcs
for all repeated labels, and reject adjacent doubles globally. Consecutive
occurrences suffice: any same-frame duplicate contains two consecutive
occurrences in that frame. This gives O(L+N+E) time and O(N+L) space via a
difference array for the complements of arcs, where E is the number of supplied
equality constraints (all pairs may be used; a linear consecutive set suffices).
Writing A feasible phases costs Omega(A); emitting explicit certificates costs
O(A*(L+4N)). The frozen straightforward recognizer instead uses O(NL+E) time
and O(L+N) working space, plus its explicit output. It never assigns local phases.
L long enough may force several cuts, not a single short-window intersection.

## PF transport (actual cyclic suffix rank convention from820)

Let P_r be the relative permutation chosen by legal k-bit rank r, first
P_r[0]!=0. For ranks R=(r_1,...,r_m), entering p, define t_0=0,
t_j=t_(j-1)+P_(r_j)[N-1] mod N. Output frame j has coordinate
p+t_(j-1)+P_(r_j)[i] mod N. Induction proves this equation and carry update.
Consequently ANY repeated ordered sequence of complete source frames, at the
same k-bit alignment, produces one global translation x->x+(q-p) mod N from
entering p to entering q, through all m frames. No framewise independent
renaming is needed or allowed. Any identically positioned symbol crop of these
outputs inherits that same translation. For m>=1, a whole frame contains all
N labels, so the bijection is uniquely determined. Under a fixed supplied
global naming h it is h o translation o h^-1. This is about source FRAME equality,
not equal frame count, equal output inventory, or arbitrary equal source bits.

For completeness, two possibly DIFFERENT aligned rank sequences R,S of equal
positive frame count have a single global output relabelling iff the bijection
rho fixed by their first output frames maps every later output coordinate too.
Checking reset-normalized outputs suffices for every entering pair: conjugate
rho by the two translations. Equality of R,S is sufficient, not necessary:
any two single frames are all-distinct and hence isomorphic. This exact test
does not infer rank equality from label equality partitions.

Explicit failure of arbitrary bit-substring transport, valid for EVERY N>=3:
k=floor(log2((N-1)(N-1)!))>=2. Compare legal bodies with ranks [0,0] and [0,1],
same reset0. Their binary substrings [1,k+1) are the SAME k zero bits and are
unaligned; even the longer [1,2k-1) is identical. The two intersected source
frames are not identical. Their first output frames both equal (1,2,...,N-1,0),
so a global relabelling of the 2N-label envelopes would have to be identity.
Their second frames differ: rank0 emits (1,2,...,N-1,0), whereas rank1 emits
(1,2,...,N-2,0,N-1), swapping the last two labels. Therefore no such relabelling
exists. This is a native N83 witness with k=413, not a tiny extrapolation.
PF has no canonical N-label output assigned to an unaligned k-bit substring:
its buffering/rank boundary is external. The envelope counterexample proves
that equal unaligned bits alone cannot justify a copied-output claim. It does
not deny translation for a symbol crop of already identical aligned frames.

## Symbolic N83 implications (no input inspection)

For length25..34 (<83), repeated labels must have multiplicity at most2, all
their spans must share one cut, and no adjacent equality is allowed. Reset0
would instead force every such early window wholly inside frame0 to be
all-distinct. For lengths98..136 (83<L<166), phase0 has one internal cut at83;
arbitrary phase has one or two cuts spaced exactly83. There are at most three
intersected frames, so multiplicity<=3, but this alone is far from sufficient:
every label is distinct inside each induced segment and the SAME phase must
satisfy all repeat constraints. Windows whose span crosses two cuts can admit
three occurrences only when each lies in a different frame. No claim is made
that these are the equality patterns of any Eye message. Inventory membership
is necessary, never sufficient, for820's restricted codebook. A later known-data
prediction would have to predeclare body origins/crop offsets (or one common
unknown phase per independently justified fragment), full equality constraints
and PF rank legality/entering-coordinate obligations before data access.

Flat aggregate counts alone impose none of this geometry; the stronger FULL
PER-FRAME inventory hypothesis does impose this new family-level obligation.
No family point, empirical power/readiness, recovered source bit or recovery
gate credit follows. Arbitrary natural copied-passage transport remains unpaid.
