print('769_SIGNATURE_QUALIFICATION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from laws769 import *
clock('signature_qualification_start');orbits=[]
for q in rows(G/'menu/packets.jsonl'):
 k=q['key'];seen={0};todo=[0]
 while todo:
  p=todo.pop()
  for U in k['actions']:
   v=U[p]
   if v not in seen:seen.add(v);todo.append(v)
 orbits.append(dict(trial=q['trial'],id=q['id'],orbit=len(seen)))
assert len(orbits)==192 and all(q['orbit']==83 for q in orbits)
# RECOIL2's actual 2-clock (rather than overstrong 3-clock) settling check.
checks=0
for N in[7,11,17]:
 A=3;X=list(range(0,N-1,2));Y=[p for p in range(N)if p not in X];rng=np.random.default_rng(769095000+N);acts=[]
 for a in range(A):
  p=list(range(N))
  for bank in[X,Y]:
   order=rng.permutation(bank).tolist()
   for j in range(min(3,len(bank)//2)):u,v=order[2*j:2*j+2];p[u],p[v]=p[v],p[u]
  acts.append([(x+1)%N for x in p])
 k=make_key('RECOIL2',dict(deck=list(range(N)),S=[(x+1)%N for x in range(N)],actions=acts,read=X[:A]),769095000+N)
 for pa,pb in[([0,0,1],[1]),([1,0],[0,1,0])]:
  for tail in itertools.product(range(2),repeat=2):
   f={};iv={}
   for cont in itertools.product(range(2),repeat=6):
    a=codec(k,pa+list(tail)+list(cont))[len(pa)+2:];b=codec(k,pb+list(tail)+list(cont))[len(pb)+2:]
    for x,y in zip(a,b):assert(x not in f or f[x]==y)and(y not in iv or iv[y]==x);f[x]=y;iv[y]=x
    checks+=1
save('SIGNATURE_QUALIFICATION.json',dict(classification='DESCRIPTIVE_ZERO_WEIGHT',sample_orbits=orbits,all_sample_keys_transitive=True,scope='C being a full cycle alone does not prove every individual C P key transitive. Frozen catalogue signature text is a no-universal-bank claim, not such a per-key assertion. For the full R6 matching prior, for each site p a legal matching may leave p fixed, so the union of supported action transitions contains every C edge; no common slot subset is forced across the prior. All192 actually sampled action sets independently have full orbit83. No rejection/selection on this diagnostic. Unbuilt restricted-support proposals have no empirical orbit credit.',RECOIL2_exact_two_clock_checks=checks,postscreen=True,no_values_or_verdict_changed=True));clock('signature_qualification_complete',orbits=192,RECOIL2_checks=checks)
