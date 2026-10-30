#!/usr/bin/env python3
"""Post-seal register direction diagnosis; no census or regrading."""
import json
from fractions import Fraction as F
from pathlib import Path
from menu543 import actions,qmul,validate
from phase_driver543 import calculate
P=Path(__file__).resolve().parent
books=json.loads((P.parent/'marathon29_rising_onset_20261030/SOURCE_LAWS.json').read_text())['books'];old=json.loads((P/'generated/tree1/phase.json').read_text());result=[]
for name in ('D41','Q80'):
 for b in books:
  A=len(b['counts']);u,r=actions(name,A);corrected=[]
  for a in range(A):
   if name=='D41':
    # Left multiplication (a,1) on the reader site (x,p).
    corrected.append(tuple([2*((a-x)%41)+(p^1) for x in range(41) for p in range(2)]+[82]))
   else:
    v=(a%4)+4*((a//4)%2);c=1+2*(a//8)
    corrected.append(tuple([10*qmul(v,x)+(c+y)%10 for x in range(8) for y in range(10)]+[80,81,82]))
  validate(corrected,r);vals=calculate(corrected,r,b['counts'],b['K_histogram'],b['K_total']);v=old[name][str(b['book'])];previous=[(F(x),F(y)) for x,y in zip(v['unequal'],v['common'])];result.append({'arm':name,'book':b['book'],'phase_pairs_equal':vals==previous,'total_equal':all(a+b==c+d for (a,b),(c,d) in zip(vals,previous))})
  print(name,b['book'],result[-1]['phase_pairs_equal'],flush=True)
(P/'REGISTER_DIAGNOSTIC.json').write_text(json.dumps({'status':'diagnostic only, no frozen regrade','minimal_counterexample':{'arm':'Q80','fork_pair_time0':[0,1],'fork_pair_time1':[2,3],'common_reader_time2':0,'adapter_labels':[22,22],'declared_register_labels':[22,62]},'checks':result},indent=2)+'\n')
