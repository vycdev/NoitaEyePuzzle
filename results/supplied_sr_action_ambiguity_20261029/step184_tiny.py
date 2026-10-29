import itertools,json,pathlib
P=pathlib.Path(__file__).resolve().parent
n=5; read=[0,1]; deck=list(range(n)); S=[1,2,3,4,0];pairs=list(itertools.combinations(range(n),2));tail=[(0,1)]*15
# Enumerate every first factor, holding exactly 15 fixed factors.
def action(q):
 z=S[:]
 for a,b in [q]+tail:z[a],z[b]=z[b],z[a]
 return z
legal=[(q,action(q)) for q in pairs if all(action(q)[r]!=read[0] for r in read)]
assert len(legal)>2 and len({tuple(a) for _,a in legal})==len(legal)
base=legal[0][1];other=[2,3,4,0,1];assert all(other[r]!=read[1] for r in read)
def encode(acts,w,d=deck):
 d=d[:];out=[]
 for a in w:out.append(d[read[a]]);d=[d[x] for x in acts[a]]
 return out
def delta(acts,a,b):
 d=list(range(n));bits=[]
 for x,y in zip(a,b):
  bits.append(d[read[y]]==read[x]);inv=[0]*n
  for i,v in enumerate(acts[x]):inv[v]=i
  d=[inv[d[acts[y][i]]] for i in range(n)]
 return bits
words=list(itertools.product(range(2),repeat=6)); checks=0;fixture=None
for a in words:
 for b in words:
  f=next((i for i in range(len(a)) if a[i]!=b[i]),None)
  if f is None or f>=4:continue
  observations=[];outs=[]
  for q,u in legal:
   acts=[u,other];aa=encode(acts,a);bb=encode(acts,b);physical=[x==y for x,y in zip(aa,bb)];assert physical==delta(acts,a,b);checks+=1
   observations.append(tuple(physical[f+1:f+3]));outs.append((aa,bb))
  for i in range(len(legal)):
   for j in range(i+1,len(legal)):
    if observations[i]==observations[j] and outs[i]!=outs[j] and len(set(observations))>1:
     constant=next((k for k in range(2) if len({v[k] for v in observations})==1),None)
     if constant is not None:fixture=(a,b,f,i,j,constant,observations,outs);break
   if fixture:break
  if fixture:break
 if fixture:break
assert fixture
(a,b,f,i,j,k,obs,outs)=fixture
corrupt=list(obs[i]);corrupt[k]=not corrupt[k];assert tuple(corrupt) not in obs
# Relabelling cards preserves equality and changes labels, illustrating deck gauge.
gauge=[(x+1)%n for x in deck];assert [v==w for v,w in zip(encode([legal[i][1],other],a,gauge),encode([legal[i][1],other],b,gauge))]==list(delta([legal[i][1],other],a,b))
action_a=[1,2,0,3,4];action_b=[0,2,1,3,4];assert action_a[action_b[0]]!=action_b[action_a[0]]
result=dict(n=n,factors_per_action=16,legal=len(legal),candidate_pairs=[q for q,_ in legal],words=[a,b],mismatch=f,return_vectors=obs,equal_return_indices=[i,j],equal_return_different_labels=True,return_distinguishing=True,corrupt_impossible=list(corrupt),physical_delta_checks=checks,gauge=True,noncommuting=True,all_candidate_distinct=True)
(P/'TINY.json').write_text(json.dumps(result,indent=2)+'\n')
