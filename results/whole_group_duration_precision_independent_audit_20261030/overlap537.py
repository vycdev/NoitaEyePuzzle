#!/usr/bin/env python3
"""Post-seal extra toy control: two overlapping, half-open event intervals."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json
from fractions import Fraction
from pathlib import Path
import numpy as np
import audit537_corrected as a
k=a.toykey();a.validkey(k)
distinct=[(x,y,Fraction(1,6)) for x in range(3) for y in range(3) if x!=y]
same=[(x,x,Fraction(1,3)) for x in range(3)]
checks=[]
# Same overlapping union translated relative to an initial shared offset.
for offset in (0,2):
 events={x for d,length in ((offset+2,2),(offset+3,1)) for x in range(d,d+length)}
 fork=offset+2;law=[distinct]+[distinct if fork+h in events else same for h in range(1,9)]
 exact,paths=a.brute_pair(k,law);H=np.eye(7);out=[]
 for tick in law:
  out.append(sum(float(w)*H[k['read'][x],k['read'][y]] for x,y,w in tick))
  H=sum(float(w)*H[np.ix_(k['actions'][x],k['actions'][y])] for x,y,w in tick)
 err=max(abs(float(x)-v) for x,v in zip(exact,out));assert err<1e-12
 checks.append(dict(offset=offset,intervals=[[offset+2,offset+4],[offset+3,offset+4]],union=sorted(events),paths=paths,expectations=[str(x) for x in exact],max_error=err))
assert checks[0]['expectations']==checks[1]['expectations']
p=Path(__file__).resolve().parent/'OVERLAP_POSTSEAL.json';p.write_text(json.dumps(dict(status='PASS',checks=checks,chronology='extra control executed after historical comparison and final census seal; not a pilot prerequisite'),indent=2,sort_keys=True)+'\n')
