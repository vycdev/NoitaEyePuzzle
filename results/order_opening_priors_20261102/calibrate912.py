"""Report-only exact-multinomial calibration of Pearson sparse-bin statistics."""
import order912 as s
import numpy as np
from scipy.stats import beta

def run():
 s.clock('sparse_bin_calibration_before');controls=s.json.loads((s.P/'CONTROLS.json').read_text());rows=[]
 for row in controls['sampler_checks']:
  pp=[b['probability'] for b in row['exact_top_bins']]+[row['residual_probability']];pp=np.array(pp);pp/=pp.sum();ex=pp*row['test_n'];rng=np.random.default_rng(s.seed(912,'Pearson_calibration',row['id']));hits=0;n=2**18
  for begin in range(0,n,2048):
   samples=rng.multinomial(row['test_n'],pp,size=min(2048,n-begin));stat=np.sum((samples-ex)**2/ex,axis=1);hits+=int(np.sum(stat>=row['statistic']))
  lo=float(beta.ppf(.025,hits,n-hits+1)) if hits else 0;hi=float(beta.ppf(.975,hits+1,n-hits)) if hits<n else 1
  rows.append(dict(id=row['id'],Pearson_asymptotic_p=row['p'],minimum_expected=row['minimum_expected'],multinomial_simulations=n,greater_equal=hits,calibrated_p=(hits+1)/(n+1),calibration_interval95=[lo,hi],report_only=True))
 s.write('SPARSE_BIN_CALIBRATION.json',dict(status='COMPLETE',rows=rows,rule_unchanged='frozen Pearson chi-square sf>=.01; calibration is report-only',minimum_calibrated_p=min(row['calibrated_p'] for row in rows)));s.clock('sparse_bin_calibration_complete',minimum_p=min(row['calibrated_p'] for row in rows))
if __name__=='__main__':run()
