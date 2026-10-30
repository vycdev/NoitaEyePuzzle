# Safe cages with a different transport (post hoc)

Composition PQ means P after Q. N=83; R=0..A-1; K=S(R) x S(R-complement).
D0 is uniform S83, independent of all tables. Each key also has an independent
uniform bijection f from canonical EN `ABCDEFGHIJKLMNOPQRSTUVWXYZ ` (27), or FI
`ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ` (30), to indices0..A-1. Encode canonical x
as a=f(x); decode applies f inverse. Resets set all context indices to0. This
is a label naming choice, not a space-delimiter assumption. Under iid uniform
letters, index0 share is1/A; averaged over f on any fixed natural source its
expected share is also1/A (3.7037% EN,3.3333% FI). Conditional keys can have
very different shares. Source-weighted shares are recorded in every packet.

Emit D[a] before the right update D <- D C V, C(x)=x+c modulo83.
FRAME_SUM: add a to u mod3; when a=0, V=T_u and u=0, else V=I.
FRAME_PRODUCT: for a!=0, Q<-Q P_a, V=I; at0 V=Q,Q=I.
SUFFIX_SHUTTER: h is previous3 indices; at0 V=T_(h0+2h1+h2 mod3), elseI.
DESCENT_SHUTTER: V=T_h,a for previous h>a, elseI; then h=a.
CAGE_COMMUTATOR: V=P_h^-1 P_a^-1 P_h P_a; then h=a.
SUM/SUFFIX use T0=I,T1,T2 independent uniform K. PRODUCT/COMMUTATOR
use P0=I and other P_a independent uniform K. DESCENT has independent
uniform K tables for each h>a. Unused sampled tables have no effect.
These are the full finite mathematical laws; seeded implementation is a
reproducible finite PRNG approximation, not claimed uniform secret entropy.

C(R) is disjoint from R exactly for A<=c<=83-A. Thus every c30..53 works
for both alphabets. Every V preserves R, so CV(R)=C(R), proving no doubles
for every legal key and input. Statewise output injection gives a unique
physical decoder; induction gives exact replay. Neither proof uses c=41.
E=sigma D commutes with any common right action. SUM/PRODUCT settle after
the first shared0, with no uniform finite delimiter-wait bound; arbitrarily
long nonzero continuations retain debt before a later close. The old lasso
uses C^83=I, which remains valid at every nonzero dial. SUFFIX settles after3
common letters; DESCENT and COMMUTATOR after1. They do not depend on c.

At identity tables all five reduce to DC. Gap g reader overlap is
max(0,A-min(gc mod83,83-gc mod83)); expected count is overlap/A^2 times
sum_i(L_i-g). DIAL.json gives exact fractions at all24 dials and both A.
The minimax raw expected Omega dial is c*=32; complement51 ties exactly,
so smaller32 wins. At c31 the supplied FI overlap vector is correct, including
odd sum60/even56. Its unweighted Omega is60/116=.51724, whereas the raw
opportunity-weighted value is.518475586; EN is.538324110. At c32 weighted
Omegas are.504962110 EN,.503898977 FI. At c41 both are0.

A stronger bound applies to the three delimiter laws at c32 for EVERY key.
On any interval of g updates with no0, actions are allC. Let m_g count
nonzero starting indices a with a-gc in R. Then the no-close contribution
b_g=m_g/A^2*((A-1)/A)^(g-1). For every prior deck/context the full equality
probability lies in [b_g,b_g+(1-((A-1)/A)^g)/A]: conditional on the prior
word, the independent final letter matches at most one reader. Summing the
odd lower and even upper counts yields exact Omega lower bounds.345848714
EN and.369727685 FI. Thus expected-Omega<.2 key mass is exactly0 for
SUM,PRODUCT,SUFFIX at c32. These bound ratios of expected counts, not each
finite packet or a mean of packetwise Omegas. Identity support at c41 has
mass (A! (83-A)!)^-m, m=2,A-1,2,A(A-1)/2,A-1 respectively, independent
of the deck/map; this is a lower bound on deficient-key mass, not a kill.
For DESCENT/COMMUTATOR at c32 the old identity argument is false; no
universal floor or assertion that every supported key is safe is made.
Their support-key question is bounded by the30-minute theory allowance;
a finite key sample can bound prevalence, never establish zero mass.

Replacement MASS_GAP_KILL: at least half of64 independent sampled keys
have raw Omega<.2 on the frozen iid Eye-length experiment. We use16 iid
nine-body replicas per key, pooled counts, 32keys per alphabet. This operational
finite-word estimate is explicitly distinct from the exact-expectation theorem.
All64 keys, replicas and counts are retained. The rule must fire on R_6_3
and must not fire on K0 before any arm or natural block. A positive-support
bad key alone has no eligibility weight. All published target values in
PROTOCOL were exposed. No key bits, recovery credit, or fresh Eye evidence.
