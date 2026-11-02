"""Bounded same-count diagnostic: no fresh draws, no regrading or rescue."""
import order912 as s
from scipy.stats import chi2

def run():
 s.clock('failed_bins_diagnostic_before');x=s.json.loads((s.P/'EXACT_TOP50_CONTROLS.json').read_text());out=[]
 for row in x['rows']:
  if row['pass_control']:continue
  alpha=int(row['id'].split('a')[1].split('__')[0]);order=s.ORDERS[row['id'].split('__')[1]];probs=[];diffs=[]
  for b in row['top']:
   key=tuple(k for k in b['key'] if k);expected=s.decimal_copy(key,order,alpha);p=float(expected);probs.append(p);diffs.append(abs(p-b['probability'])/p)
  probs.append(1-sum(probs));counts=row['counts'];n=row['n'];stat=sum((obs-n*p)**2/(n*p) for obs,p in zip(counts,probs));p=float(chi2.sf(stat,50))
  contributions=sorted([dict(bin=i,observed=obs,expected=n*prob,standardized_residual=(obs-n*prob)/(n*prob)**.5,Pearson_contribution=(obs-n*prob)**2/(n*prob)) for i,(obs,prob) in enumerate(zip(counts,probs))],key=lambda z:z['Pearson_contribution'],reverse=True)
  out.append(dict(id=row['id'],original_p=row['p'],independent80digit_probability_p=p,Pearson_statistic=stat,max_probability_relative_difference=max(diffs),same_saved_counts=True,new_sampler_draws=0,largest_contributions=contributions[:10],interpretation='expected probabilities and p-value reproduced; cause of failed mandatory goodness-of-fit check remains unresolved; no resampling, tuning or gate rescue'))
 s.write('FAILED_CHECK_DIAGNOSTIC.json',dict(status='COMPLETE',rows=out,label_remains='FAILED_CONTROL',new_draws=0));s.clock('failed_bins_diagnostic_complete',failed=len(out),new_draws=0)
if __name__=='__main__':run()
