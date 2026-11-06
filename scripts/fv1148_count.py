"""COUNTGATE1141 inequalities with exact nonconstant-reach adapters.

No averaged reach is substituted for a conditional product. For these block
models the exact finite sum is written explicitly; certified one-sided bounds
are used only when they settle both admission inequalities. A straddling
interval is UNRESOLVED and stops the class before any power credit.
"""
from fv1148_solver import *

def lgfall(n,k):return sum(math.log10(n-i) for i in range(k))

def bounds():
 A=27;N=sum(L);qratio=math.log10(A/83);T=math.prod(range(99,126));nq=114*T
 q=dict(model='QTRIFID125',paid_mechanical_count=114,paid_table_count=T,mechanical_bits=math.log2(114),naming_bits=math.log2(T),all_text_alias_classes_upper_bound=nq,alias_note='Different period/orientation pairs can alias;114*P(125,27)is an upper bound. Input-axis/digit-reflection andFINAL_TABLEsyntactic duplicates are quotiented for free. Canonical p7/table subset has27!distinct total functions.',expected_keys49_lower_log10=math.lgamma(28)/math.log(10)+49*qratio,expected_keys49_upper_log10=math.log10(nq),expected_aliases1027_upper_log10=math.log10(nq)+N*qratio,admitted=True,exact_expectation='83^-H * sum_(p,o,T) | projection_H E_(p,o,T)(A27^1027) intersect {0..82}^H |, with duplicate total functions quotiented for the1027alias sum. This finite image/projection cardinality, not a scalar or averaged reach, defines the expectation.',proof49='Take p7, identity output orientation, RESET, and all27!tables bijectingA27 to{0,1,2}^3. All output trigrams are<=62. First49 is exactly7complete blocks. Each table is injective on those49letters and gives exactly27^49accepted83aryprefixes. Counting this distinct-key subset gives the stated rigorous lower bound.',proof1027='Every complete keyed encoder is injective on A27^1027, so at most27^1027whole output packets lie inside83^1027. Sum over all paid keys; alias quotient can only reduce it. Linearity requires no key-event independence.',reach='Digit fractionation has block-dependent/nonconstant conditional reach. No arithmetic mean reach is used.')
 rows=[q]
 for k in [2,3]:
  n=3*k;K=gl(n,5);sub=(2**k)*math.factorial(k)*gl(2*k,5)*5**(2*k*k)
  # Prefix49 lies inside E1, before any fixed body tail. Complete to the
  # next k-block. At most125^(r)full outputs share that observed prefix.
  h=math.ceil(49/k)*k;r=h-49
  lower=math.log10(sub)+h*math.log10(27)-r*math.log10(125)-49*math.log10(83)
  upper=math.log10(K)+h*math.log10(27)-49*math.log10(83)
  rows.append(dict(model='HILL5',k=k,paid_mechanical_count=K,paid_naming_count=1,mechanical_bits=math.log2(K),naming_bits=0,all_text_alias_classes=K,aliases='Singleton total functions: A27digit vectors spanF5^3(1,5,25arebasis), hence A27^kspansF5^(3k). Any differing matrices differ on some legal source.',expected_keys49_lower_log10=lower,expected_keys49_upper_log10=upper,expected_aliases1027_upper_log10=math.log10(K)+N*qratio,admitted=lower>=0,status='ADMITTED_BY_CERTIFIED_BOUNDS' if lower>=0 else 'UNRESOLVED_E49_STOP',exact_expectation='83^-H sum_M |projection_H E_M(A27^1027) intersect{0..82}^H|. At full H the map is injective; for complete blocks this is a product of exact block intersection cardinalities R_M, with shared M summed outside the product. No product of averaged R_M is used.',proof49=dict(subset_count=sub,subset='High output digit rows are distinct permuted source high coordinates, each scaled by1or2; remaining2krows are any invertible quotientGL(2k,5)plus arbitrary coefficients on the khigh coordinates. Every full output high digit is0,1or2, hence output<=74. These are actual different paid matrices.',completed_prefix=h,unseen_output_cells=r,lower='Every subset key has27^hdistinct full-block outputs, all83range. Projection loses at most125^routputs per prefix. This explicit bounded-fiber argument gives the lower bound.',upper='Any key has at most27^hpossible prefixes from its hinputletters. Some may be outside83; ignoring that only raises the upper bound.'),proof1027='Injective length-preserving blocks plus identity residuals give at most27^1027legal83range packets per matrix. Sum over allGLmatrices.',reason=None if lower>=0 else 'The certified E49 interval straddles1. This is neither a passed gate nor a proved E49failure; exact nonconstant-reach sum is unresolved, and the arm stops.'))
 K=gl(2,83);upper=math.log10(K)+50*math.log10(27)-49*math.log10(83)
 rows.append(dict(model='HILL83',k=2,paid_mechanical_count=K,paid_naming_count=1,mechanical_bits=math.log2(K),naming_bits=0,all_text_alias_classes=K,expected_keys49_upper_log10=upper,expected_aliases1027_exact_log10=math.log10(K)+N*qratio,admitted=False,status='COUNTGATE_REJECT_E49',reach='Full blocks have exactly27^2outputs among83^2. At odd49, the partial final2cell block uses at most27^2inputpairs;50inputletters give a safe exact upper bound. No averaged one-cell reach.',proof='GL2functions are distinct on A27^2because it spansF83^2. Full expected surviving keys is exactlyGL2*(27/83)^1027. For49, even an upper bound is<1, proving rejection of theunchangedfirst49gate.',exact_E49_expression='83^-49 sum_M 27^48 * |{(M*x)[0]:x inA27^2}|. This equals the finite projection sum, and the displayed27^50bound only weakens it.'))
 return rows

def random_packet(seed,conditioned=False):
 rng=random.Random(seed);ct=[[rng.randrange(83) for _ in range(n)] for n in L]
 if conditioned:
  for b in range(1,9):
   f=max(fork(i,b) for i in range(b));r=next(i for i in range(b) if fork(i,b)==f);ct[b][:f]=ct[r][:f];bad={ct[i][f] for i in range(b) if fork(i,b)==f};ct[b][f]=rng.choice([g for g in range(83) if g not in bad])
  for t,eq in enumerate(MASK):
   if eq:ct[1][t]=ct[0][t]
   elif ct[1][t]==ct[0][t]:ct[1][t]=rng.choice([g for g in range(83) if g!=ct[0][t]])
  assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
 return ct

def completed_block_death(ct,model,k=None):
 """Certified UNSAT horizon, not falsely called earliest exact death.

 Only completed blocks are used. Earlier partly observed blocks may already
 be impossible. At this reported horizon all earlier completion choices are
 quantified by the full row/injection solver on those completed blocks.
 """
 if model=='QTRIFID125':
  # All first bodies complete by98; this uniformly kills the whole menu on
  # typical random packets. Full-packet status remains the exact call.
  for h in [98,200,317,418,554,677,795,914,1027]:
   b=next(i for i in range(9) if sum(L[:i+1])==h)
   o=qtrifid_solve(ct[:b+1])
   if o['status']=='UNSAT':return h
  return None
 field=5 if model=='HILL5' else 83
 for b in range(1,10):
  o=hill_solve(ct[:b],k,field,cap=5)
  if o['status']=='UNSAT':return sum(L[:b])
  if o['status']=='UNKNOWN':return 'UNKNOWN'
 return None

def main():
 clock('stage2_countgate_before');rows=bounds();ns=dict(globals());defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns)
 try:ns['admission_report'](label='BAD_AVERAGE_MUTANT',mechanical_count=125,naming_count=1,alias_classes=125,reach=[2,27],first_death=lambda _:None,proof={});rejected=False
 except AssertionError:rejected=True
 assert rejected
 for row in rows:
  h=[]
  for i in range(64):
   seed=1148200000+i;ct=random_packet(seed);death=completed_block_death(ct,row['model'],row.get('k'));h.append(dict(seed=seed,certified_UNSAT_horizon=death,conditioned_horizon=death))
  row['horizons']=h;row['horizon_qualification']='64iid packets. COUNT1141numeric fixed_cells is empty, so conditioned replay is byte-identical by definition. Reported horizon is a proved complete-body UNSAT horizon, not the earliest partial-block death. Exact1027SATrates and separately opening-conditioned controls follow inStage5.'
  print('COUNT',row['model'],row.get('k'),row['admitted'],{k:v for k,v in row.items() if 'log10' in k},flush=True)
 write(R/'COUNTGATE1148.json',dict(status='COMPLETE_WITH_UNRESOLVED_K2_INTERVAL',rule='UnchangedCOUNTGATE1141:E[paidkeys after49]>=1AND E[all-textaliasclassesafter1027]<=1e-6.',adapter=pin(ROOT/'scripts/m96_1141_countgate.py'),prior_nonconstant_adapter=pin(ROOT/'scripts/fd1145_count.py'),averaged_reach_mutant_rejected=rejected,rows=rows,qualification='Certified bounds establish both predicates forQTRIFID125andHILL5k3. HILL5k2stopsasUNRESOLVED, not admitted. HILL83k2failsE49evenunderanupperbound. Bounds are not reported as exact numerical expectations.'))
 clock('stage2_countgate_complete',admitted=sum(r['admitted'] for r in rows));checkpoint('stage2 exact unknown-key decoders and unchanged COUNT inequalities')

if __name__=='__main__':main()
