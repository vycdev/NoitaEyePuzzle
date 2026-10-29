"""Inclusive one-sided exact randomization, including zero and tied differences."""
from collections import Counter
from math import comb

def distribution(d):
 c=Counter({0:1})
 for x in d:
  z=Counter()
  for s,n in c.items(): z[s+x]+=n; z[s-x]+=n
  c=z
 assert sum(c.values())==2**len(d)
 return c

def test(d):
 c=distribution(d); observed=sum(d); numerator=sum(n for s,n in c.items() if s>=observed)
 return {'sum':observed,'n':len(d),'mean':observed/len(d),'numerator':numerator,'denominator':2**len(d),'p':numerator/2**len(d)}

def outcome(d,hits,mechanics=True,doubles=0):
 t=test(d); return t['mean']>=3 and t['p']<.01 and mechanics and doubles==0 and len(hits)==6 and min(hits)>=4

def capability():
 import numpy as np
 rng=np.random.default_rng(220000001); n=4096
 alternative=rng.integers(0,2,size=(n,32)); null=rng.integers(0,2,size=(n,32)); a=z=0
 for row in alternative:
  d=[int(x)*10 for x in row]; a+=outcome(d,[32]*6)
 for row in null:
  d=[10*int(x)-5 for x in row]; z+=outcome(d,[32]*6)
 exact_alt=sum(comb(32,k) for k in range(10,33))/2**32
 exact_null=sum(comb(32,k) for k in range(26,33))/2**32
 return {'seed':220000001,'simulations_per_law':n,'alternative_pass':a,'alternative_rate':a/n,'alternative_exact':exact_alt,'null_pass':z,'null_rate':z/n,'null_exact':exact_null,'attainable_floor_all_nonzero':2**-32,'assumptions':'independent symmetric signs under null; perfect structure and mechanics; natural-prior floor power not assessed','pass':a/n>=.80 and z/n<=.01 and exact_null<=.01}
if __name__=='__main__':
 import json
 print(json.dumps(capability(),indent=2))
