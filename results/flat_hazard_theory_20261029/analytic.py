"""Exact published-geometry and conditional stationary-support calculations."""
from model import *
from validate import clock,save
import math,itertools
from scipy.stats import beta,chi2,binomtest
from scipy.special import gammaln

def even_length_possible(a,b,limit):
 if a==1 or b==1:return False
 lo=(a+1)//2+(b+1)//2;hi=max(0,a-1)+max(0,b-1)
 le=lo+lo%2
 return le<=min(hi,limit)

def main():
 clock('before_conditional_analytic_table')
 opportunities=[[min(w,min(LENGTHS[i],LENGTHS[j])-d-1) for i,j,d in PAIRS] for w in [16,32,64]]
 assert [sum(x) for x in opportunities]==[576,1152,2304] and all(min(x)==w for x,w in zip(opportunities,[16,32,64]))
 total=int(OBS[:4].sum());nt=1152
 ci={str(alpha):[float(beta.ppf(alpha/2,total,nt-total+1)),float(beta.ppf(1-alpha/2,total+1,nt-total))] for alpha in [.05,.025]}
 # Exact conditional multinomial Pearson tail (all count quadruples totaling66).
 weights=np.array([.125,.125,.25,.5]);obs=OBS[:4];exp=total*weights;stat=float(np.sum((obs-exp)**2/exp));p=0.;terms=0;mass=0.
 for a in range(total+1):
  for b in range(total-a+1):
   c=np.arange(total-a-b+1);x=np.column_stack([np.repeat(a,len(c)),np.repeat(b,len(c)),c,total-a-b-c])
   probs=np.exp(gammaln(total+1)-gammaln(x+1).sum(axis=1)+(x*np.log(weights)).sum(axis=1))
   stats=((x-exp)**2/exp).sum(axis=1);p+=float(probs[stats>=stat-1e-12].sum());mass+=float(probs.sum());terms+=len(c)
 assert abs(mass-1)<1e-11
 lo,hi=ci['0.025'];ks=[k for k in range(84) if lo<=1-k/83<=hi];kfs=[k for k in range(42) if lo<=1-k/41<=hi]
 tables=[]
 for m in MS:
  uk=[k for k in ks if even_length_possible(k,0,2*m)]
  cf=[(kf,kn) for kf in kfs for kn in range(43) if even_length_possible(kf,kn,2*m)]
  uniform_supports=sum(math.comb(83,k) for k in uk)
  tc_supports=sum(math.comb(41,kf)*math.comb(42,kn) for kf,kn in cf)
  all_supports=sum(math.comb(83,k) for k in range(3,min(83,4*m)+1) if even_length_possible(k,0,2*m))
  tables.append({'m':m,'uniform_stationary_k':uk,'uniform_stationary_support_count':str(uniform_supports),'uniform_stationary_support_bits':math.log2(uniform_supports) if uniform_supports else None,'tc_closed_stationary_profiles':[list(x) for x in cf],'tc_closed_stationary_support_count':str(tc_supports),'tc_closed_stationary_support_bits':math.log2(tc_supports) if tc_supports else None,'unconditional_single_fork_support_upper_count':str(all_supports),'unconditional_single_fork_support_upper_bits':math.log2(all_supports)})
 continuous=[]
 for m in MS:
  row={'m':m}
  for kind,h,lam in [('uniform',83,40/41),('tc_closed',41,1-(41/83)*(2/40))]:
   J=math.log((h*total/nt-1)/(h-1))/math.log(lam)/(2*m)
   matches=[j for j in range(1,41) if lo<=(1+(h-1)*lam**(2*m*j))/h<=hi]
   row[kind]={'real_number_of_cumulative_differences_at_point_rate':J,'integer_total_edits_in_level_CI':matches}
  continuous.append(row)
 equal_windows=binomtest(17,83,.5).pvalue
 save('ANALYTIC.json',{'published_geometry':{'lengths':LENGTHS,'prefix':PREFIX,'pairs':36,'opportunities_W16_W32_W64':[sum(x) for x in opportunities],'minimum_available':min(min(LENGTHS[i],LENGTHS[j])-d-1 for i,j,d in PAIRS),'truncated_pairs':0,'bins':BINS,'counts':OBS.tolist()},'target_rate':total/nt,'mean_returns_per_lag':total/32,'chance_multiplier':83*total/nt,'k_point_global_mixing':83*(1-total/nt),'kF_point_closed_TC_mixing':41*(1-total/nt),'total_Clopper_Pearson_intervals':ci,'conditional_shape':{'Pearson':stat,'exact_multinomial_tail':p,'enumerated_quadruples':terms,'probability_mass_check':mass,'weights':weights.tolist()},'confidence_rule':'Conditional independent Bernoulli returns only: alpha.025 exact total interval plus alpha.025 exact conditional multinomial shape screen; union bound >=95% joint acceptance. Eye pairs are dependent, so NOT an actual-Eye confidence set.','stationary_table':tables,'annealed_typical_level_only':continuous,'window64_warning':{'rates':[66/1152,17/1152],'iid_equal_half_window_conditional_p':equal_windows,'scope':'IID diagnostic only; pair/body dependencies not accounted for.'},'no_universal_k_m_inference':'Explicit legal single-fork k3 flat-rate witnesses exist for all m and both families; only structural support/transposition-length upper bounds are unconditional.'})
 clock('conditional_analytic_table_complete')
if __name__=='__main__':main()
