"""Check vectorized planning tests against the exact production sign test."""
from common import *
import capability,stats,prepare,analysis,itertools
from scipy.stats import binom
import numpy as np
checks=0;worst=0.
for n in range(65):
 for wins in range(n+1):
  z=stats.paired_shift([1.]*wins+[-1.]*(n-wins)+[0.]*(64-n));p=float(binom.sf(wins-1,n,.5));worst=max(worst,abs(z['p']-p));assert abs(z['p']-p)<1e-13;assert (z['p']<.01)==(p<.01);assert (z['p']<.01/3)==(p<.01/3);checks+=1
h=0
for ps in itertools.product([0.,.001,.003,.005,.01,.1,1.],repeat=3):
 actual=capability.matrix_holm(np.array([ps]))[0].tolist();assert actual==stats.holm(list(ps));h+=1
seed=rows(GEN/'saved_fixture_scores.jsonl')[0];p=analysis.pilot(prepare.fake(seed,64));assert p['n']==64;assert all(x['required']==7 for c in p['cells'].values() for x in c['card']['structure'].values())
save('TEST_EQUIVALENCE.json',dict(status='PASS',sign_tail_cases=checks,n_range=[0,64],maximum_numeric_difference=worst,strict_dot01_and_Holm3_classifications_exact=True,Holm_scalar_vector_cases=h,pilot64_requires7_hits_and_routes=True))
print('vectorized/production tests PASS',checks,h)
