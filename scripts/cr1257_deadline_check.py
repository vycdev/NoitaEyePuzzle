"""Exercise the single-process model deadline on fresh finite puzzle maps."""
from cr1257_exact import *
import cr1257_exact as ex

def run():
 clock('deadline_controls_before');rng=random.Random(125700099);rows=[]
 for n in (17,83):
  h=rng.sample(range(n),n);ps=[power(h,e)for e in (1,2)];fs=[dict(enumerate(p))for p in ps];assert commuting(ps)
  b=bounded_cp('b',fs,n,2);assert b['status']in ('FEASIBLE','CAPPED')
  if b['status']=='FEASIBLE':assert extends(b['permutations'],fs,n)and commuting(b['permutations'])
  rows.append(dict(n=n,kind='complete_commuting',status=b['status'],method=b['method']))
  q=rng.sample(range(n),n)
  assert not commuting([h,q]);bad=bounded_cp('b',[dict(enumerate(h)),dict(enumerate(q))],n,2);assert bad['status']in ('INFEASIBLE','CAPPED');rows.append(dict(n=n,kind='complete_noncommuting',status=bad['status'],method=bad['method']))
  cc=bounded_cp('c',fs,n,2);assert cc['status']in ('FEASIBLE','CAPPED')
  if cc['status']=='FEASIBLE':assert extends([power(cc['H'],e)for e in cc['exponents']],fs,n)
  rows.append(dict(n=n,kind='complete_cyclic',status=cc['status'],method=cc['method']))
  beg=time.monotonic();tiny=bounded_cp('c',fs,n,.000001);assert tiny['status']=='CAPPED';assert sys.gettrace()is None and ex._CALL_DEADLINE is None
  rows.append(dict(n=n,kind='model_construction_deadline',status=tiny['status'],seconds=time.monotonic()-beg))
 dump('DEADLINE_CONTROLS',dict(rows=rows,all_passed=True));clock('deadline_controls_complete',cases=len(rows))
if __name__=='__main__':run()
