import itertools as it, json
import counter323 as c
from audit323 import physical
from pathlib import Path
R=Path(__file__).resolve().parent
c.checkpoint('before additional controls')
n=4;a=2; opts=[c.bank(n,a,i) for i in range(a)]; keys=[{'deck':d,'actions':aa} for d in it.permutations(range(n)) for aa in it.product(*opts)]
p={'n':4,'a':2,'words':[[0]],'cipher':[[0]]};ks=[k for k in keys if c.encode(p,k,'K0')==p['cipher']];groups={}
for k in ks:groups.setdefault(c.sig(p,k),[]).append(k)
assert len(groups)==25 and len(ks)==150 and all(len(v)==6 for v in groups.values())
# Enumerate full orbit, and demonstrate two incorrect projections.
for members in groups.values():
 k=members[0];absent=[x for x in range(n) if x not in {0}]; orbit=set()
 for perm in it.permutations(absent):
  rename=dict(zip(absent,perm));rename[0]=0; transformed={'deck':[rename[x] for x in k['deck']],'actions':k['actions']};assert c.encode(p,transformed,'K0')==p['cipher'] and c.sig(p,transformed)==c.sig(p,k);orbit.add(tuple(transformed['deck']))
 assert len(orbit)==len(members)==6
assert len({tuple(k['deck']) for k in ks})<len(ks) # ignoring actions overblocks
assert any(len({tuple(map(tuple,k['actions'])) for k in members})==1 for members in groups.values())
assert len({(tuple(k['deck']),tuple(map(tuple,k['actions']))) for k in ks})>len(groups) # blocking complete labelled key underblocks
result=c.count(p,'K0',20,20,16,120);assert result['status']=='CLASS_CAP' and result['lower_bound']==16;c.final(p,'K0',result)
for mode in ('K0','LF4'):
 base,key=c.plant(8,3,323000099);pp={**base,'cipher':c.encode(base,key,mode)};assert physical(pp,key,mode)
 for mutant in (('updatefirst','reset') if mode=='K0' else ('guard','updatefirst','reset')):assert c.encode(pp,key,mode,mutant)!=pp['cipher']
 for status in ('FIRST_TIMEOUT','QUERY_TIMEOUT','WHOLE_TIMEOUT','EXHAUSTED','CLASS_CAP'):
  x={'status':status,'lower_bound':0,'witnesses':[],'whole_s':0};c.final(pp,mode,x)
 for bad in ({'status':'EXHAUSTED','lower_bound':1,'witnesses':[],'whole_s':0},{'status':'CLASS_CAP','lower_bound':2,'witnesses':[key,key],'whole_s':0},{'status':'EXHAUSTED','lower_bound':1,'witnesses':[{'deck':[0]*8,'actions':key['actions']}],'whole_s':0}):
  try:c.final(pp,mode,bad);raise AssertionError('accepted bad witness')
  except ValueError:pass
c.dump(R/'CONTROLS.json',{'orbit':'25 orbits, 6 decks each exhaustively checked','incorrect_blockers':'full labelled key underblocks; no action overblocks','cap':'16 lower bound','mutants':['guard','updatefirst','reset'],'finalizer':'zero, timeout, cap, missing, duplicate and corrupted witness branches checked'})
c.checkpoint('additional controls complete')
