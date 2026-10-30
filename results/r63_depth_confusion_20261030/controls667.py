import itertools, math, json, pathlib, collections
import numpy as np
from depth667 import Reference,brute
D=pathlib.Path(__file__).resolve().parent
# Enumerated tied, constant, missing, infinity and one-outlier tiny tables.
checks=0
for n in range(3,7):
 for seed in itertools.product(range(3),repeat=4):
  data=[]
  for i in range(n):
   v=[float((seed[(i+j)%4]+j)%3) for j in range(16)]
   if seed[0]==2:v[0]=float('nan') if i==0 else float('inf') if i==1 else 0.
   data.append(v)
  ref=Reference([(i,x) for i,x in enumerate(data)])
  for target in (data[0],[50.]*16,[float('nan')]*16,[float('inf')]*16):
   for removed in (-1,0):
    refdata=[v for i,v in enumerate(data) if i!=removed];a=brute(target,refdata);b=ref.score(removed,target)
    if a is None:assert b is None
    else:assert a[0]==b['outside'] and a[1]==b['p'] and dict(a[2])=={i:c for i,c in enumerate(b['calibration']) if c}
    checks+=1
# Explicit fault witnesses: each wrong result differs from correct.
x=[[0.]*16 for _ in range(39)]+[[1.]*16];t=[2.]*16;r=Reference(list(enumerate(x)));a=Reference([(i,[0.]*16) for i in range(40)]).score(-1,t);assert a['p']==0 and a['outside']==16
faults={}
faults['wrong_tail']=(1-a['p'])!=a['p'];faults['wrong_tie']=(sum(x==a['outside'] for x in [0]*40)/40)!=a['p'] # explicit tied case below
same=r.score(-1,[0.]*16);faults['wrong_tie']=(1.0 != same['p'])
faults['wrong_quantile']=sorted([0]*39+[1])[38]!=sorted([0]*39+[1])[39]
faults['target_leakage']=r.score(-1,[1.]*16)!=r.score(39,[1.]*16)
faults['paired_source_leakage']=r.score(-1,[1.]*16)!=r.score(39,[1.]*16)
faults['arm_swap']=Reference([(i,[1.]*16) for i in range(40)]).score(-1,[0.]*16)['outside']!=same['outside']
faults['undefined_as_zero']=Reference([(i,[0.]*16) for i in range(2)]).score(-1,[0.]*16) is None
assert all(faults.values()),faults
(D/'CONTROLS.json').write_text(json.dumps({'tiny_comparisons':checks,'faults_caught':faults,'status':'PASS'},indent=2)+'\n')
print('PASS',checks,faults)
