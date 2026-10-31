print('782_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
import reduce782 as V

def run():
 clock('validation_supplement_before',delivery=True);rr=list(rows(G/'main/rows.jsonl'));out={}
 for a in PRIMARY[1:]:
  out[a]={}
  for lang in ['all','en','fi']:
   av,bv=V.join([r for r in rr if lang=='all'or r['language']==lang],a,a+'_NULL');out[a][lang]={}
   for x,y in itertools.product([False,True],repeat=2):
    vv=[(a,b)for a,b in zip(av,bv)if a['gates']['S2_band']==x and b['gates']['S2_band']==y];out[a][lang][str(int(x))+str(int(y))]=dict(n=len(vv),CMm5=paired([a['CMm5']for a,b in vv],[b['CMm5']for a,b in vv]))
 save('COMMON_BAND_LANGUAGE.json',dict(status='LATE_DESCRIPTIVE',zero_weight=True,tables=out))
 # Independently check LOW acceptance using the fixed751 iid arithmetic in Python/NumPy.
 freq=read(ROOT/'results/sticky_class_dose_20261030/FREQUENCIES.json');checks=[]
 for q in rows(G/'main/packets.jsonl'):
  if q['id']!='K0_LOW_F2L':continue
  k=q['key'];pi=np.array(freq[q['language']]['pi']);A=len(pi);U=np.array(k['actions']);inv=np.argsort(U,axis=1);rho=np.zeros(83);v=np.zeros(83)
  for a,p in enumerate(pi):rho[k['read'][a]]+=p;v[inv[a,k['read'][a]]]+=p
  total=0.
  for gap in range(1,13):
   p=float(v@rho)
   if gap>=2:total+=p*sum(n-gap for n in L)
   nxt=np.zeros(83)
   for a,weight in enumerate(pi):np.add.at(nxt,inv[a],weight*v)
   v=nxt
  assert total<150 and abs(total-k['predicted_total'])<1e-9
  checks.append(dict(trial=q['trial'],key_hash=q['key_hash'],total=total,draws=k['draws']))
 save('LOW_LAW_VALIDATION.json',dict(passed=True,n=len(checks),independent=True,checks=checks));checkpoint('validation_supplement',passed=True)
