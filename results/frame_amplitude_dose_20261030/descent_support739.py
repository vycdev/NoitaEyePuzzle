"""Bounded posthoc legal-key search on exact iid transfer objective, not Eye data."""
from support739 import *
import random
clock('stage1_descent_support_search_before');rng=random.Random(739048000);out=[];end=time.monotonic()+240
for A in (27,30):
 I=np.arange(83);C=(I+32)%83;V=np.array([(A-1-I)%83]*3);U=np.array([[C[V[(h-a)%3]] if h>a else C for a in range(A)] for h in range(A)]);cur=expectation(U,A)['Omega'];best=cur;bestV=V.copy();attempts=0;until=time.monotonic()+(end-time.monotonic())/(2 if A==27 else 1)
 while time.monotonic()<until and attempts<2000:
  proposal=V.copy();j=rng.randrange(3);pool=range(A) if rng.randrange(2) else range(A,83);x,y=rng.sample(pool,2);proposal[j,x],proposal[j,y]=proposal[j,y],proposal[j,x];U=np.array([[C[proposal[(h-a)%3]] if h>a else C for a in range(A)] for h in range(A)]);z=expectation(U,A)['Omega'];attempts+=1;temperature=.0005
  if z<cur or rng.random()<math.exp(min(0,(cur-z)/temperature)):V=proposal;cur=z
  if z<best:best=z;bestV=proposal.copy()
  if best<.195:break
 z=dict(A=A,Omega=best,attempts=attempts,V=bestV.tolist(),law='DESCENT_SHUTTER',key_rule='T_h,a=V_(h-a mod3) for h>a; identity otherwise',positive_witness=best<.2)
 out.append(z);print(A,best,attempts,flush=True)
save('DESCENT_SUPPORT_SEARCH.json',dict(rows=out,seed=739048000,time_cap_seconds=240,posthoc=True,scope='Finite legal-key optimization under iid; failure to find a witness is UNKNOWN for existence, not a lower bound or kill.'))
clock('stage1_descent_support_search_checkpoint')
