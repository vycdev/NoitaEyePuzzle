# Conventions and proof audit, declared before numerical computation

Task635 starts 2026-10-30T09:51:16Z. The three-hour deadline is
12:51:16Z; UTC elapsed time is conservatively charged as awake time.
Only synthetic states are allowed. No step632 artifact is an input.

Permutations act on sites as functions, composition AB means A(B(i)), and
a deck D maps sites to distinct card labels. Emission is D(r), followed by
D <- D U_x, with U_x=S T_x and S(i)=i+1 mod N. A blank commits S.
For delay d>0, r=2*((x+sum(q+1 for nonblank q)) mod R); emit first,
then commit the oldest queue entry, discard it and append x. For d=0
the current letter commits after emission. Both bodies reset to the same
identity deck and d blanks, process the same d-letter prehistory, then
emit unequal fixed fork letters a,b at time0. Lag ell is emission on the
ell-th common input, before that tick's update. In particular the fork
commits AFTER emission at lag d, and first affects emission at lag d+1.

For two decks A,B, Delta=A^-1 B. Equal common-reader outputs occur iff
Delta(r)=r. Immediately after the unequal actions commit,
Delta=U_a^-1 U_b=T_a^-1 T_b=V, irrespective of the shared earlier deck.
After subsequent common pull actions P=U_c1 ... U_cn,
Delta=P^-1 V P; equality is equivalent to V(P(r))=P(r).
Thus supp(V)={i:T_a(i)!=T_b(i)} is exact, with size at most the union
of their supports. It need not equal that union or depend just on dose.

For two independent UNIFORM j-edge matchings on m sites, a particular
site is unmatched with probability 1-2j/m and has each particular partner
with probability 2j/[m(m-1)]. It is fixed by V exactly when both matchings
leave it unmatched or choose the same partner. The moved expectation is
m*[1-(1-2j/m)^2-(m-1)*(2j/(m*(m-1)))^2]
=4j-4j^2/(m-1). This is an expectation over independent keys on one rail.
Across two independently keyed rails the expectations add. It is not a
claim about a finite-bit sampler or about a single fixed key.

The occupancy statement CONDITIONS ON the entire fixed key and an ordered
unequal fork (a,b); it does not weight forks by pi_a*pi_b. All d prehistory
letters and all common suffix letters are iid with specified pi, independent
of the key and the fixed fork. For ell=1..d, decks at emission agree,
while the queues differ by b-a. In this alphabet-two panel R=3 or4, so
the two reader sites are distinct and occupancy is zero. More generally
this zero statement needs a!=b mod R, not just different letter labels.

At ell>d the queues agree. The reader uses the current letter and the d
uncommitted common letters. These d+1 letters are iid and independent of
the committed common c1..c_(ell-d-1). Define
w_d(i)=Pr(2*((c0+sum(ch+1,h=1..d)) mod R)=i),
M_ij=sum_c pi_c*[U_c(i)=j], and v(i)=[V(i)=i].
Then E[v(P(r))]=w_d^T M^(ell-d-1) v. The first post-flush exponent is
ZERO. Nonuniform pi is allowed. A fresh independent d+1-letter window is
used for this marginal calculation; different lags are NOT independent.
No stationary-reader or mixing approximation appears in this identity.

Physical full-state equality means equal decks AND equal queues (the last
emitted label is observational bookkeeping, not part of the encoder).
Persistent-deck covariance means B=sigma A for one fixed CARD-label map
sigma after queue flush; common right multiplication preserves this map.
It neither makes A=B nor forces equal outputs. Equal outputs at a tick
are only the fixed-point event above. Unequal decks cannot merge under a
common permutation update. Identity V gives occupancy1 after flush;
nonidentity V keeps distinct decks even when an output agrees.

No doubles: readers lie in X; T preserves X,Y and S(T(X)) is disjoint
from X for the declared odd-N rails. Hence the previous emitted card,
whose old site is in X, cannot be at the next reader under any commit,
including a blank. This does not require any iid assumption.

Scope frozen here: N7/9, R=floor(N/2), X={0,2,...,2(R-1)}, Y=complement;
all alphabet-two keys with one transposition on EACH rail for EACH letter;
both ordered forks; d0/2/3; pi=(1/2,1/2),(1/3,2/3); every prehistory of
length d and every suffix prefix through lag d+3. Exact matching panel:
m3/4/5, every j=0..floor(m/2), all ordered matching pairs. No outcome-based
domain changes. A scientific discrepancy is retained, never repaired.

The source conventions were inspected in producer worker621.cjs,
controls621.cjs, reused611/machines599.cjs and constructions599.cjs.
No producer implementation is imported. Both numerical engines, the
matching enumerators, formula implementation and separate consumer are
authored for this task. Related step490 fixed-reader work is historical;
targeted searches of IDEAS and research-map found no identical completed
FIFO/matching finite panel. No prose crossing or action-dose experiment
is authorized here. Finite agreement supplies no N83 uniform-sampler,
natural-source, mixing, family-weight, key-bit, recovery-gate or candidate
claim. Original producer claims remain unchanged if contradicted.
