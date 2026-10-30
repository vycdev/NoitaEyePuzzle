from study621 import *
import numpy as np
from scipy.stats import binom
from fractions import Fraction

# Exact binomial rejection thresholds: no asymptotic test or continuity correction.
def criticals(n):
 out=[]
 for m in range(n+1):
  tail=0;cut=m+1
  for w in range(m,-1,-1):
   tail+=math.comb(m,w)
   if 20*tail<=2**m:cut=w
   else:break
  out.append(cut)
 return np.array(out,dtype=int)

def full_power(n):
 cuts=criticals(n);pA=7/64;pK=2/128;pN=1/128;threshold=math.ceil(7*n/64)
 def conditional(a,p):
  # x: baseline corners among arm-corner groups; y: baseline-only corners.
  x=np.arange(a+1)[:,None];y=np.arange(n-a+1)[None,:];wins=a-x;losses=y
  accept=(wins>=cuts[wins+losses]) & (wins>losses)
  return float(np.sum(binom.pmf(x,a,p)*binom.pmf(y,n-a,p)*accept))
 terms=[]
 for a in range(threshold,n+1):
  pa=float(binom.pmf(a,n,pA));gk=conditional(a,pK);gn=conditional(a,pN)
  terms.append(pa*gk*gn)
 power=math.fsum(terms)
 # Rational ceiling enforces the count threshold even if both paired tests
 # and the joint-floor gate were certain successes.
 ceiling=Fraction(sum(math.comb(n,a)*7**a*57**(n-a) for a in range(threshold,n+1)),64**n)
 return dict(n=n,threshold=threshold,exact_whole_corner_rule_power=power,count_only_power_ceiling=float(ceiling),ceiling_rational_numerator=str(ceiling.numerator),ceiling_rational_denominator=str(ceiling.denominator),joint_floor_gate='assumed always satisfied: this is an optimistic upper bound on power for any unspecified floor distribution',method='Exact finite binomial conditioning on common arm count; conditional independent K0/null Bernoulli corners; exact integer McNemar cutoff, double precision probability summation. Tests share arm outcomes and are not multiplied unconditionally.',meets_80_percent=power>=.8)

def main():
 clock('stage2_before');checkseal('FREEZE.json')
 qs,ss,elapsed=generate('pilot',16,621100000,CELLS)
 ts=balanced(621100000,16);by={(r['id'],r['trial']):r for r in ss};vals=lambda c,f:[by[c,t][f] for t in ts]
 tests={'dose_S2':T.exact_flip(vals('R_2_0','S2'),vals('R_41_0','S2')),'K0_null_noncommutation':T.exact_flip(vals('K0','noncommuting'),vals('K0_NULL','noncommuting'))}
 save('PILOT_INSTRUMENTS.json',dict(status='PASS' if all(t['exact_two_sided_p']<=.05 for t in tests.values()) else 'UNPOWERED',tests=tests,n=16,balanced_languages={'en':8,'fi':8},floors_aggregated=False))
 clock('stage2_power_before_any_floor_aggregation');powers=[full_power(n) for n in (256,512)];chosen=next((q['n'] for q in powers if q['meets_80_percent']),None)
 save('POWER.json',dict(status='POWERED' if chosen else 'UNPOWERED',n=chosen,planted_corner_rates={'arm':7/64,'K0':2/128,'null':1/128},required_power=.8,sizes=powers,floors_aggregated=False,conclusion='At the CANDIDATE count boundary, even the count-only power ceiling is below.80. Therefore no allowed n can pass the binding power gate, regardless of joint-floor dependence. A full-rule lower power cannot rescue it.'))
 remaining=clock('stage2_runtime_before_any_floor_aggregation');per=elapsed/len(ss);forecasts={str(n):2*per*(128*2*(len(REFS)+len(CELLS))+n*2*4) for n in (256,512)}
 save('RUNTIME.json',dict(pilot_elapsed_seconds=elapsed,pilot_packets=len(ss),remaining_research_seconds=remaining,doubled_selection_plus_confirmation_seconds=forecasts,scope='Four originals and four nulls/group overestimates requested confirmation selected+null+three references. No runtime pruning needed.',runtime_fits=all(v<=remaining for v in forecasts.values()),reduced_cells=[]))
 instrument_pass=all(t['exact_two_sided_p']<=.05 for t in tests.values());passed=instrument_pass and chosen is not None
 save('PILOT_GATE.json',dict(status='PASS' if passed else 'UNPOWERED',instrument_pass=instrument_pass,power_pass=chosen is not None,confirmation_n=chosen,floor_aggregation_performed=False))
 if not passed:
  save('SELECTION.json',dict(status='NOT_RUN',reason='Binding Stage2 full-rule power gate: neither allowed n reaches.80 even with certain floors.',eligible_cell=None,S2_crossings_by_delay={str(d):'NOT_ESTIMATED_NO_SELECTION_COHORT' for d in (0,2,3)}))
  save('CONFIRMATION.json',dict(status='NOT_RUN',reason='No powered sample size and no selection cohort.'))
  save('VERDICT.json',dict(verdict='UNPOWERED',weights={},readable_unknown_text=False,gate_credit=0,reason='Candidate rate7/64 lies exactly at the required observed-count threshold; count-only power is about one half, below.80 at n256 and512.',selection='NOT_RUN_BINDING_GATE',confirmation='NOT_RUN_BINDING_GATE',published_scalars_placement='Only frozen card thresholds; no Eye arrays or fits.'))
 else:raise RuntimeError('A powered branch unexpectedly requires selection execution')
 clock('stage2_complete_binding_stop')
if __name__=='__main__':main()
