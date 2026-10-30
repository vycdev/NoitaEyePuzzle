from common739 import *
from fractions import Fraction as F
clock('stage1_theory_before')
q=load(D/'DIAL.json');L=q['lengths'];bounds={}
for A in [27,30]:
 lower=upper=F(0)
 for g in range(2,13):
  m=sum(a!=0 and (a-g*CSTAR)%83<A for a in range(A));b=F(m,A*A)*F(A-1,A)**(g-1)
  if g%2:lower+=sum(n-g for n in L)*b
  else:upper+=sum(n-g for n in L)*(b+(1-F(A-1,A)**g)/A)
 bounds[str(A)]=dict(lower_exact=str(lower/(lower+upper)),lower=float(lower/(lower+upper)))
save('PER_KEY_BOUNDS.json',dict(delimiter_laws=['FRAME_SUM','FRAME_PRODUCT','SUFFIX_SHUTTER'],c=CSTAR,bounds=bounds,definition='ratio of exact expected iid raw O and V, every legal key, each reset position; not expectation of blockwise ratio',consequence='No key of these three laws at c32 has expected Omega<.2; key mass exactly0. Both c41 identity keys have Omega0 and positive mass.',remaining_laws='DESCENT_SHUTTER and CAGE_COMMUTATOR: identity witness is refuted at c32; no all-key floor claimed. Exact small support-key families tested separately; mass experiment does not prove absence of rare keys.'))
# Only the permitted committed signature receipt.
p=ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json';b=subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT);assert b==p.read_bytes();e=json.loads(b)
save('SIGNATURE_CHECK.json',dict(status='PASS',pin=pin(p),receipt=e,raw_reads=0,raw_hashes=0,new_prediction=False))
protocol=load(ROOT/'results/marathon35_20261030/PROTOCOL.json');protocol.update(step=739,namespace=739000000,worker_threads=1,arms=ARMS,c_star=CSTAR,mass_rule=dict(keys=64,alphabet_allocation='32 EN27,32 FI30',iid_replicas_per_key=16,lengths=L,estimator='pooled O/(O+V) over16 independent nine-body iid-uniform packets per key; no openings forced; finite-word estimation is part of the frozen test; no exact-expectation claim',kill='at least32 of64 key estimates strictly below .2',seeds=dict(controls=739010000,arms=739020000)),screen=dict(n=64,base=739100000,balanced=True,pass_rule='no double; no mass kill; median Omega>=.2; median S2 in[45,95]; absolute difference of medianJ fromK0<=15',rank='pooled medianE8 ascending,then medianJ ascending,then frozen arm order',keep=3),pilot=dict(n=256,null_n=64,base=739200000,reference='K0,R_6_1; fresh paired',kills='NO_DOUBLE,GAP raw add-one two inclusive tails doubled<=.02,MAP paired medianDeltaJ<-10,BAND medianS2 outside[45,95],FLOOR J5<halfK0 and exactpairedp<.01',keep=2,rank='corners descending thenJ5 descending then frozen arm order'),main=dict(n=2048,null_n=512,shrink_n=1024,shrink_null_n=256,base=739300000),repair_budget=dict(preblock_no_value='log and fix without counting',postblock_no_value=2,logic=1,formatting=3),posthoc='All five laws and full finite key laws inherited737; uniform random letter bijection explicitly added; dial chosen posthoc to identity deficiency by declared minimax, before any block; target published numbers all exposed; no target fit.',old_quantifier='Report-only; c41 identity key mass K^-m; c32 frame bounds mass0; no promotion from existence/absence. Support in full finite uniform law distinguished from public32bit PRNG sampling.',time_minutes=dict(stage1=30,stage2=40,stage3=30,stage4=40,stage5=60,delivery=25))
protocol['signatures']='Only committed results/coded_reader_cover_20261030/EYE_GAPS.json; no dependencies or raw read/hash'
save('PROTOCOL.json',protocol);save('REPAIRS.json',dict(preblock_no_value=[dict(error='Missing ignored710 public copies',repair='Copied exact pinned public paths from available lanes; all hashes preserved')],postblock_no_value=[],logic=[],formatting=[]))
(D/'THEORY.md').write_text('''# Safe cages with a different transport (post hoc)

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
''')
seal('STAGE1_FREEZE.json');clock('stage1_checkpoint')
