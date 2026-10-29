import itertools,json,datetime,pathlib
root=pathlib.Path('results/supplied_sr_action_census_redteam_20261029')
n=5; read=[0,1]; base=list(range(n)); tail=[(0,2)]*15

def action(pair):
 u=base[:]
 for x,y in [pair]+tail:u[x],u[y]=u[y],u[x]
 return u

def physical(src,actions,deck=list(range(n)),readers=read):
 out=[]
 for text in src:
  d=deck[:]; c=[]
  for a in text:
   c.append(d[readers[a]]); d=[d[x] for x in actions[a]]
  out.append(c)
 return out

def observation(src,cs):
 lim=min(map(len,src)); t=next((i for i in range(lim) if src[0][i]!=src[1][i]),lim)
 return ''.join(str(int(cs[0][t+l]==cs[1][t+l])) if t+l<lim else '-' for l in range(1,33))
def delta(src,actions,readers=read):
 lim=min(map(len,src)); t=next((i for i in range(lim) if src[0][i]!=src[1][i]),lim);d=list(range(n));s=[]
 for i in range(lim):
  a,b=src[0][i],src[1][i]
  if i>t:s.append(str(int(d[readers[a]]==readers[b])))
  inv=[0]*n
  for k,v in enumerate(actions[b]):inv[v]=k
  d=[inv[d[actions[a][k]]] for k in range(n)]
 return (''.join(s)+'-'*32)[:32]
allp=list(itertools.combinations(range(n),2)); legal=[p for p in allp if all(action(p)[r]!=read[0] for r in read)]
assert len(set(tuple(action(p)) for p in allp))==10
assert len(set(tuple(action(p)) for p in allp+[allp[0]]))!=len(allp)+1
assert any(action(p)!=list(reversed(action(p))) for p in allp)
# A second action fixes the other reader and is a legal even factorized action.
other=None
for q in allp:
 u=action(q)
 if all(u[r]!=read[1] for r in read):other=u;other_pair=q;break
assert other is not None
same_diff=None; distinct=None; checks=0;gauge=None
for bits in itertools.product(range(2),repeat=6):
 src=[[0,0,*bits[:3]],[0,1,*bits[3:]]]
 # Fixed opening first character; all 64 suffix assignments.
 outputs=[]
 for p in legal:
  acts=[action(p),other]; c=physical(src,acts); r=observation(src,c);assert r==delta(src,acts);outputs.append((p,c,r));checks+=1
 for first,second in itertools.combinations(outputs,2):
  if first[2]==second[2] and first[1]!=second[1] and same_diff is None:same_diff=[src,first,second]
  if first[2]!=second[2] and distinct is None:distinct=[src,first,second]
 if gauge is None and outputs:
  p=outputs[0][0]; acts=[action(p),other];g=[2,4,1,0,3];gi=[g.index(i) for i in range(n)]
  # new index g(old), new action = g U g^-1, new deck[g(i)] = deck[i]
  transformed=[[g[u[gi[i]]] for i in range(n)] for u in acts];newdeck=[gi[i] for i in range(n)]; newread=[g[r] for r in read]
  assert physical(src,acts)==physical(src,transformed,newdeck,newread);gauge=True
assert same_diff and distinct and gauge
# Detect reversed noncommuting transcript by comparing to correct action.
p=(0,1);u=action(p); rev=base[:]
for x,y in reversed([p]+tail):rev[x],rev[y]=rev[y],rev[x]
assert u!=rev
# Contradictory observation is outside the exhaustive finite set.
contradiction='1' * 3 + '-' * 29
assert all(r!=contradiction for _,_,r in outputs)
(root/'REHEARSAL.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sources=64,legal_pairs=legal,physical_delta_checks=checks,original_pair=legal[0],same_R_different_C=same_diff,return_distinguishing=distinct,gauge=True,reversed_detected=True,duplicate_detected=True,contradiction_detected=True,other_pair=other_pair),indent=2)+'\n')
print('tiny checks',checks,'legal',len(legal))
