print('869_MERGE_CANDIDATES_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from kernel869 import expected_counts,region
from codec869 import make_key
import numpy as np
clock('stage2_legacy_finalists_before')
f=read(D/'FINITE_SEARCH.json');assert len(f['confirmed'])==24
write(G/'FINITE_SEARCH_FIRST_PASS.json',f)
old=read(D/'EXTENDED_SEARCH.json')['confirmed'];more=[]
for i,c in enumerate(old):
 A=c['A'];v=[expected_counts(make_key(seed('finite-legacy-confirm-v3',A,i,j),A,'I_BANK',c['spec']))[1:]for j in range(64)];m=np.mean(v,axis=0)
 z=dict(c);z['original_stationary_spectrum']=c['mean_exact_spectrum'];z.update(mean_exact_spectrum=m.tolist(),confirmation_region=region(m),standard_error=(np.std(v,axis=0,ddof=1)/8).tolist(),confirmation_n=64,confirmation_scope='Fresh finite reset expectations; candidate came from the preserved stationary screen.')
 more.append(z)
 if i%4==3:clock('stage2_legacy_finalists_progress',settings=i+1,total=len(old))
f['confirmed']+=more
def loss(g):return sum(max(0,lo-v,v-hi)**2for v,lo,hi in zip(g[:3],[2,3,18],[8,15,34]))
f['best_by_A']={str(A):min([r for r in f['confirmed']if r['A']==A],key=lambda r:loss(r['mean_exact_spectrum']))for A in[27,30]}
f['confirmed_region_settings']=sum(r['confirmation_region']for r in f['confirmed']);f['supplemental_confirmation_settings']=24;f['total_confirmation_settings']=48;f['scope']+=' Twenty-four earlier stationary finalists were also rechecked on64 fresh keys each with exact finite reset counts, rather than discarding a stronger earlier candidate.'
write(D/'FINITE_SEARCH.json',f);write(D/'LEGACY_FINALISTS_FINITE.json',dict(settings=24,keys_per_setting=64,results=more,regions=sum(r['confirmation_region']for r in more)))
checkpoint('stage2_legacy_finalists_complete',settings=24,regions=f['confirmed_region_settings'])
