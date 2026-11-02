print('869_EXTENDED_SEARCH_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from codec869 import *
from kernel869 import *
clock('stage2_finite_extended_before');lib=C.CDLL(str(G/'native869_refine.dylib'));lib.heurbox869.argtypes=[C.c_int]*5+[C.c_uint64,C.POINTER(C.c_int),C.POINTER(C.c_double),C.POINTER(C.c_double)]
ca=read(D/'SEARCH_PROXY.json')['candidates'];trades=[]
for A in [27,30]:
 for sx,sy,spread in [(6,6,0),(8,8,0),(14,13,0),(20,20,0),(A,83-A,0),(14,13,1),(20,20,1)]:
  b=(C.c_int*A)();v=(C.c_double*12)();f=(C.c_double*51)();lib.heurbox869(A,sx,sy,spread,2000000,seed('finite-heur-box-v2',A,sx,sy,spread),b,v,f);gaps=np.array(v)[1:]*OPP;ca.append(dict(A=A,kind='box_optimiser',bank=list(b),sx=sx,sy=sy,support='spread'if spread else'first',redraw_spectrum=gaps.tolist(),proxy_region=region(gaps)));trades.append(dict(A=A,sx=sx,sy=sy,spread=spread,lowest_gap2_by_gap4_floor=[v if v<1e99 else None for v in f]));clock('stage2_box_heur',A=A,sx=sx,sy=sy,spread=spread,gaps=gaps[:3].tolist())
write(D/'FINITE_SEARCH_PROXY.json',dict(candidates=ca,tradeoffs=trades,box_proposals_per_setting=2000000))
# Search the low FIFO depths left outside the universal bound. Eight independently
# drawn keys per setting; a second sample confirms each leading mean. No key is retained.
rows=[]
for A in [27,30]:
 z=[c for c in ca if c['A']==A]
 # Keep every natural class; optimiser variants enter without truncation.
 seen=set();unique=[]
 for c in z:
  tag=(tuple(c['bank']),c['sx'],c['sy'],c['support'])
  if tag not in seen:unique.append(c);seen.add(tag)
 z=unique
 for ix,c in enumerate(z):
  for d in [0,1,2,3]:
   for r in [0,1,2,4]:
    spec=dict(kind='fixed',banks={str(A):c['bank']},sx=c['sx'],sy=c['sy'],support=c['support'],d=d,r=r,step=1,anchored=True)
    vv=[]
    for j in range(8):vv.append(expected_counts(make_key(seed('finite-extended-v2',A,ix,d,r,j),A,'I_BANK',spec),4)[1:])
    mm=np.mean(vv,axis=0);rows.append(dict(A=A,kind=c['kind'],spec=spec,mean_exact_gaps234=mm.tolist(),mean_region=region(mm),n=8))
  if ix%8==7:clock('stage2_finite_extended_progress',A=A,candidates=ix+1,total=len(z))
write(G/'finite_rows.json',rows)
def loss(g):return sum(max(0,lo-v,v-hi)**2 for v,lo,hi in zip(g,[2,3,18],[8,15,34]))
confirm=[]
for A in [27,30]:
 z=sorted([x for x in rows if x['A']==A],key=lambda x:loss(x['mean_exact_gaps234']))[:12]
 for i,c in enumerate(z):
  vv=[expected_counts(make_key(seed('finite-confirm-v2',A,i,j),A,'I_BANK',c['spec']))[1:] for j in range(64)];mm=np.mean(vv,axis=0);confirm.append(dict(**c,confirmation_n=64,mean_exact_spectrum=mm.tolist(),confirmation_region=region(mm),standard_error=(np.std(vv,axis=0,ddof=1)/8).tolist()))
write(D/'FINITE_SEARCH.json',dict(screened_settings=len(rows),screen_keys_per_setting=8,confirmed=confirm,region_settings=sum(c['mean_region']for c in rows),confirmed_region_settings=sum(c['confirmation_region']for c in confirm),best_by_A={str(A):min([c for c in confirm if c['A']==A],key=lambda x:loss(x['mean_exact_spectrum'][:3]))for A in [27,30]},scope='Finite deterministic menu plus separate annealing search. No global exclusion. Fixed relative support is transported with random bank phase (anchored=True); I_ARC remains unmodified.'))
checkpoint('stage2_finite_extended_complete',settings=len(rows),confirmation_regions=sum(c['confirmation_region']for c in confirm))
