from common739 import *
from fractions import Fraction as F
clock('stage1_final_theory_before');L=load(D/'DIAL.json')['lengths'];bounds={}
for A in (27,30):
 hist=[1]+[0]*40
 for _ in range(4):hist=[sum(hist[(i-a)%41] for a in range(A)) for i in range(41)]
 pi=F(min(hist),A**4);O=F(135,A);V=sum(max(0,n-g-3) for n in L for g in range(4,13,2))*pi;upper=O/(O+V);assert upper<F(1,5);bounds[str(A)]={'min_reader_weight':str(pi),'Omega_upper':str(upper),'upper_float':float(upper)}
save('REFERENCE_SUPPORT_BOUNDS.json',dict(K0='positive mass Omega0 exactly by involution proof',R_6_3=bounds,claim='Positive mass full factory law; excludes PRNG reachability inference.'))
with (D/'REFERENCE_SUPPORT.md').open('a') as f:f.write('''

Exact R_6_3 upper bound: after warmup U exchanges F and odd1..81. Odd
pairs must cross one of the first3 sites; their expected total is at most
9*3*5/A=135/A. For even g>=4 and t>=3 the future queue is independent of
the starting letter. Its emitted reader address is the sum of4 iid indices
plus3 mod41. Let pi_min be the smallest residue weight of that exact
4-fold convolution. U^g preserves F, so each such even pair has match
probability at least pi_min. Thus V is at least pi_min times
sum_i sum_(g=4,6,8,10,12) max(0,L_i-g-3). REFERENCE_SUPPORT_BOUNDS gives
exact fractions and Omega upper bounds below.2 for both alphabets. The
balanced order accepts(81,82) in its first three B pairs and three F pairs;
remaining full matchings exist. All A tapes can equal this supported tape.
Therefore the old quantifier would kill R_6_3 as well as K0.
''')
(D/'THEORY_ADDENDUM.md').write_text('''# Theory closeout before natural blocks

The original dial and all five laws remain frozen. Structured support probes
are post hoc mathematical witness searches under iid letters, not source
blocks or selection by target data. CAGE_COMMUTATOR has explicit legal keys
at c32 with exact expected Omega below.1 for EN27 and FI30. The complete
P tables and class assignment regenerate from STRUCTURED_SUPPORT;
EXACT_SUPPORT_CERTIFICATES gives exact rational transfer counts, reset and
stationary contributions, independent physical replay, and the strictly
positive mass lower bound K^-(A-1). This supersedes the original theory
file's unresolved commutator statement. The witness uses a small permutation
representation of a symplectic commutator group, embedded separately within
R and its complement; every primitive table is a legal cage permutation.

DESCENT_SHUTTER's identity key is safe at c32 and its reflecting-key expected
Omega is about.279. A240-second bounded posthoc legal-table search reached
.267132 EN and.269320 FI without a deficient witness. This supplies neither
an all-key floor nor a nonexistence proof. Whether its full law has a
positive-mass expected-Omega<.2 key remains UNKNOWN within the30-minute
theory allowance. That unresolved classification is the only incomplete
Stage1 subclaim; it does not block the separately frozen empirical rule.

The delimiter-law all-key lower bounds remain exact. The old existential
rule would also kill both full reference laws: K0 has Omega0 and R_6_3 has
an exact upper bound below.2, with positive key mass. Reference proofs and
fractions are in REFERENCE_SUPPORT and REFERENCE_SUPPORT_BOUNDS. None of
these rare-key statements contributes an eligibility kill or Eye key bits.
''')
save('THEORY_STATUS.json',dict(status='THEORY_WITH_ONE_TIME_BOUNDED_UNKNOWN',unresolved='DESCENT_SHUTTER c32: existence of a deficient positive-mass key; 30-minute Stage1 allowance, no universal proof or certified counterexample',all_other_requested_theory_claims='resolved as stated',time_budget_seconds=1800,elapsed_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()))
clock('stage1_final_checkpoint')
