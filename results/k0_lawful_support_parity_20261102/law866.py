from adapter866 import *
from decoder866 import decode
def order(S):
 unseen=set(range(len(S)));cycles=[]
 while unseen:
  root=min(unseen);cycle=[root];x=S[root]
  while x!=root:cycle.append(x);x=S[x]
  unseen.difference_update(cycle);cycles.append(cycle)
 return sum(cycles,[]),cycles
def expected(k):
 walk,cycles=order(k['S']);R=set(k['read']);P=R.intersection(p for p in R if k['S'][p] in R)
 take=set(P)
 for p in walk:
  if p in k['regionF'] and len(take)<max(len(P),14):take.add(p)
 return dict(WF=[p for p in walk if p in take],WN=[p for p in walk if p in k['regionN']][:13],P=[p for p in walk if p in P],order=walk,cycles=cycles)
def audit(k):
 assert not k.get('not_built'), 'cap'
 e=expected(k);z=k['dial'];assert z['root']==0 and z['outcome_selected'] is False, 'outcome dependent support'
 if z['law']=='K0P':
  for f,v in e.items():assert z[f]==v, ('wrong lawful support',f)
 else:
  # Independent arc reconstruction by choosing the minimum containing interval.
  circle=[p for p in e['order'] if p in k['regionF']];arcs=[]
  for start in range(len(circle)):
   rotated=circle[start:]+circle[:start]
   end=max((rotated.index(p) for p in e['P']),default=-1)
   if end>=0:arcs.append((end+1,start,set(rotated[:end+1])))
  take=min(arcs,key=lambda q:(q[0],q[1]))[2] if arcs else set()
  for p in circle:
   if len(take)<2:take.add(p)
  assert z['WF']==[p for p in e['order'] if p in take] and z['WN']==e['WN'], 'wrong shortest canonical arc'
 assert set(k['read'])<=set(k['regionF']);assert set(z['WF'])<=set(k['regionF']) and set(z['WN'])<=set(k['regionN'])
 assert len(z['WF'])>=2 and len(z['WN'])>=2 and set(e['P'])<=set(z['WF'])
 W=set(z['WF']+z['WN'])
 assert len(k['tapes'])==len(k['read']) and len(k['core_attempts'])==len(k['read'])
 for a,(ps,U,crosses) in enumerate(zip(k['tapes'],k['actions'],z['crosses'])):
  assert len(ps)==8 and len(crosses)==8 and 1<=k['core_attempts'][a]<=100000
  T=list(range(83))
  for (x,y),c in zip(ps,crosses):
   assert x!=y and x in W and y in W
   assert ((x in z['WF'])!=(y in z['WF']))==c
   T[x],T[y]=T[y],T[x]
  assert U==[k['S'][p] for p in T]
  assert not any(U[p]==k['read'][a] for p in k['read']), 'rejection predicate'
 assert k['guard'] and k['d']==0 and k['kind']=='K0'
 return True
def geometry(k):
 z=k['dial'];out={f:len(z[f]) for f in ['WF','WN','P']};sp=[]
 for cyc in z['cycles']:
  ix=[j for j,p in enumerate(cyc) if p in z['WF']]
  if ix:
   gaps=[(ix[(j+1)%len(ix)]-ix[j])%len(cyc) or len(cyc) for j in range(len(ix))]
   sp.append(dict(cycle_length=len(cyc),sites=len(ix),shortest_span=len(cyc)-max(gaps)))
 ix=[j for j,p in enumerate(z['order']) if p in z['WF']];gaps=[(ix[(j+1)%len(ix)]-ix[j])%83 or 83 for j in range(len(ix))]
 out.update(cycle_spans=sp,canonical_order_circular_span=83-max(gaps),canonical_order_linear_span=max(ix)-min(ix),attempts=k['core_attempts'],proposals=sum(k['core_attempts']),letters=len(k['read']))
 return out
def main():
 checkpoint('law_before');write(D/'START.json',dict(start_utc=C866.START,cap_awake_s=14400,workers=2,step=866,raw_Eye_read=False))
 jobs=[dict(trial=866000000+i,index=i,A=27 if i%2==0 else 30,support_only=True) for i in range(128)]
 saved=G/'law'/'keys'/'keys.jsonl'
 kk={q['trial']:q for q in map(json.loads,saved.open())} if saved.exists() else keys(jobs,G/'law'/'keys');caps=[];geoms=[];chars=0
 rng=np.random.default_rng(866001000)
 for t,q in kk.items():
  k=q['keys']['K0P']
  if k.get('not_built'):caps.append(k);continue
  audit(k);geoms.append(dict(trial=t,language='en' if q['index']%2==0 else 'fi',**geometry(k)))
  for n in T.L:
   body=rng.integers(0,len(k['read']),n).tolist()
   # Existing real codec from 759, used by the production packet path.
   cipher=T.W.codec(k,body)
   recovered,guards=decode(cipher,k);assert recovered==body and guards==0
   assert all(a!=b for a,b in zip(cipher,cipher[1:]));chars+=n
 write(G/'law'/'geometry.json',geoms);write(D/'LAW.json',dict(keys=128,built=128-len(caps),cap_hits=len(caps),cap_fraction=len(caps)/128,not_built=len(caps)/128>.02,characters=chars,round_trips=True,zero_doubles=True,independent_audit=True,geometry_path=str((G/'law'/'geometry.json').relative_to(ROOT)),geometry_sha256=filehash(G/'law'/'geometry.json'),cap_witnesses=caps))
 checkpoint('law_complete',keys=128,caps=len(caps),characters=chars)
if __name__=='__main__':main()
