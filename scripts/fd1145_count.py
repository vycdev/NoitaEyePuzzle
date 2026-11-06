"""Unchanged COUNTGATE1141, with exact nonconstant-reach adapters.

No averaged reach is passed to1141. A proved lower bound already above the
full-horizon ceiling suffices to REJECT; it is never used to admit a family.
"""
from fd1145_models import *
def prefix_death(row,named=False,N=1027):
 freq=[0]*83;zeros=0;weights=sorted([digits(g).count(0) for g in range(83)],reverse=True)
 for h,g in enumerate(row,1):
  freq[g]+=1;zeros+=digits(g).count(0)
  maximum=sum(x*y for x,y in zip(sorted(freq,reverse=True),weights)) if named else zeros
  # Missing output positions can each supply3zero digits. No source clock
  # constraint is added to this whole-packet transposition model.
  if maximum+3*(N-h)<N:return h
 return None

def report():
 clock('stage3_countgate_before');N=sum(L);ns=dict(globals());defs(ROOT/'scripts/m96_1141_countgate.py',{'summary','expectation','admission_report'},ns)
 otp=ns['admission_report'](label='OTP83',mechanical_count=83**N,naming_count=1,alias_classes=83**N,reach=[27],first_death=lambda row:None,proof=dict(paid='One independent83residue at each of1027packet positions; all positions used, no seed expansion.',reach='27distinct sums per fixed pad at every position, all in83.',aliases='Singleton total all-text functions: source0at a differing position distinguishes every different pad.',identity='For every Hcell ciphertext, exactly27^H*83^(1027-H)complete keys exist.'),seed_base=1145200000)
 # The unchanged adapter must explicitly reject nonconstant reach.
 try:ns['admission_report'](label='PROVED_BAD_AVERAGE',mechanical_count=125,naming_count=1,alias_classes=125,reach=[2,27],first_death=lambda row:None,proof={});nonconstant_rejected=False
 except AssertionError:nonconstant_rejected=True
 assert nonconstant_rejected and not otp['admitted']
 hist=collections.Counter()
 for K in itertools.product(range(5),repeat=3):
  legal={value([(x+y)%5 for x,y in zip(digits(a),K)]) for a in range(27)}&set(range(83));hist[len(legal)]+=1
 exactlog=lambda H:H*math.log10(27)+(N-H)*math.log10(125)
 digit=dict(label='DIGIT_ADD',mechanical_count_expression=f'125^{N}',naming_count=1,mechanical_bits=N*math.log2(125),naming_bits=0,alias_classes_expression=f'125^{N}',reach='Not constant on83; reject averagedr. The full125-output map is an injective27-way reader, but range restriction leaves the histogram below.',exact_83_legal_reach_histogram=dict(sorted(hist.items())),expected_random_survivors49=dict(expression=f'27^49*125^{N-49}',log10=exactlog(49)),expected_random_alias_classes1027=dict(expression=f'27^{N}',log10=exactlog(N)),admitted=False,verdict='COUNTGATE_REJECT_FULL_HORIZON',proof='For any given retrigrammed target in0..82 and every source rank a, there is exactly one3digit pad taking a to that target. Thus each observed cell leaves27pad triples; unobserved cells leave125. Total125-output all-text aliases are singleton.',horizons=[dict(seed=1145200000+i,unconditioned=None,conditioned=None) for i in range(64)])
 logperm=math.lgamma(3*N+1)/math.log(10);bitsperm=math.lgamma(3*N+1)/math.log(2);canon=[];named=[]
 for i in range(64):
  rr=random.Random(1145200000+i);row=[rr.randrange(83) for _ in range(N)];a=prefix_death(row);b=prefix_death(row,True);canon.append(dict(seed=1145200000+i,unconditioned=a,conditioned=a));named.append(dict(seed=1145200000+i,unconditioned=b,conditioned=b))
 trans=dict(label='DIGIT_TRANS_NAMED',parent_class='DIGIT_TRANS',mechanical_count_expression=f'({3*N})!',naming_count_expression='83!',mechanical_bits=bitsperm,naming_bits=math.lgamma(84)/math.log(2),alias_classes_lower_bound=f'({3*N})!',alias_classes_exact='Not assumed. Canonical fixed-sigma subset already proves rejection.',reach='Nonconstant; whole-packet zero-count predicate and exact prefix completion replace a scalar averagedr.',expected_random_survivors49_lower_bound_log10=logperm-49*math.log10(83),expected_random_alias_classes1027_lower_bound_log10=logperm-N*math.log10(83),admitted=False,verdict='COUNTGATE_REJECT_FULL_HORIZON_CERTIFIED_LOWER_BOUND',proof='All canonical digit permutations are different total125-output functions: each digit position is a distinct function of its independently variable A27source character. Each key has at least one all83-range output: source rank26at every position uses only0and1digits and any permutation stays<83. Thus each canonical alias class contributes at least83^-H to the expected random survivor count at H. Adding83!namings cannot merge distinct functions. The lower bound alone is vastly above1e-6.',exact_expectation_expression='Canonical E[K_N]=83^-N * sum_D [x^D](sum_a=0..26 x^digits(a))^N * [x^D](sum_g=0..82 x^digits(g))^N * product_d D_d! ; no independence-between-keys assumption.',canonical_horizons=canon,named_horizons=named,canonical_summary=ns['summary']([r['unconditioned'] for r in canon]),named_summary=ns['summary']([r['unconditioned'] for r in named]),prefix_completion='H observed glyphs are completable iff maximum_observed_zero_digits+3*(N-H)>=N. At H=N this is the exact zero-count criterion. Maximum over83!names uses sorted counts.',conditioned_fixed_cells={},conditioning='As inCOUNTGATE1141, no numeric glyph cells are fixed; the paired conditioned replay is intentionally identical, not a second independent cohort.')
 rows=[trans,otp,digit]
 write(R/'COUNTGATE1145.json',dict(rule='Unchanged1141: E[paid keys after49]>=1 AND E[all-text alias classes after1027]<=1e-6; exact constant reach or a justified conditional-product adapter, no averagedreach.',adapter=pin(ROOT/'scripts/m96_1141_countgate.py'),unchanged_nonconstant_reach_guard_rejected_fault=nonconstant_rejected,rows=rows,admitted=0,scope='All3broad-key models fail the second necessary admission bound. The survey and explicitly authorized exact legality checks remain valid; none receives mechanism-discrimination or recovery credit. A high expected key count does not imply a high random-string SAT rate when key events are strongly correlated.'))
 clock('stage3_countgate_complete',admitted=0)
if __name__=='__main__':report()
