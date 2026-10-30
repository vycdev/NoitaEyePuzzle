#!/usr/bin/env python3
"""Independent S3 permutation domain and physical pair-state census."""
import itertools as it, json, sys, time, collections, pathlib, math
P=pathlib.Path(__file__).parent; G=P/'generated'; G.mkdir(exist_ok=True)
def dump(name,x): (G/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def compose(a,b): return tuple(a[b[i]] for i in range(len(a)))
def inverse(a): return tuple(a.index(i) for i in range(len(a)))
def powp(a,n):
 p=tuple(range(len(a)))
 for _ in range(n): p=compose(p,a)
 return p
# Physical state names are literal permutations. r=(012), s=(12).
e=(0,1,2); r=(1,2,0); s=(0,2,1)
S=[e,s,r,compose(r,s),powp(r,2),compose(powp(r,2),s)]
M=[[S.index(compose(a,b)) for b in S] for a in S]
def actions(n):
 perms=list(it.permutations(range(n))); ident=tuple(range(n)); out=[]; seen=set()
 for a in perms:
  if powp(a,3)!=ident or a==ident: continue
  for b in perms:
   if powp(b,2)!=ident or compose(compose(b,a),b)!=powp(a,2): continue
   tab=(ident,b,a,compose(a,b),powp(a,2),compose(powp(a,2),b))
   if len(set(tab))!=6: continue
   conjugates=[(compose(compose(p,a),inverse(p)),compose(compose(p,b),inverse(p))) for p in perms]
   key=min(conjugates)
   if key in seen: continue
   seen.add(key); aa,bb=key
   out.append((ident,bb,aa,compose(aa,bb),powp(aa,2),compose(powp(aa,2),bb)))
 return sorted(out,key=lambda x:(x[2],x[1]))
def reachable(T):
 seen={0}; todo=[0]
 for q in todo:
  for z in T[q]:
   if z not in seen: seen.add(z); todo.append(z)
 return len(seen)==6
def observable(O,T):
 m=len(O[0]); words={}
 for a in range(6):
  for b in range(6):
   if a==b: continue
   q=collections.deque([(a,b,())]); seen={(a,b)}; found=None
   while q:
    u,v,w=q.popleft()
    for x in range(m):
     if O[u][x]!=O[v][x]: found=w+(x,); break
     z=(T[u][x],T[v][x])
     if z not in seen: seen.add(z); q.append((*z,w+(x,)))
    if found is not None: break
   if found is None: return None
   words[f'{a},{b}']=found
 return words
def domain():
 cells=[]; machines=[]; reps=[]
 for n in range(1,6):
  A=actions(n); reps.append(len(A))
  for ai,act in enumerate(A):
   for m in range(1,4):
    cell=f'Y{n}_A{ai}_X{m}'; z=dict(cell=cell,visited=0,reachable=0,covered=0,legal=0,collision=0)
    for bank in it.permutations(range(n),m):
     O=[[act[g][v] for v in bank] for g in range(6)]
     for upd in it.product(range(6),repeat=m):
      z['visited']+=1; T=[[M[g][u] for u in upd] for g in range(6)]
      if not reachable(T): continue
      z['reachable']+=1
      if len({v for row in O for v in row})<n: continue
      z['covered']+=1
      if any(O[g][x]==O[T[g][x]][y] for g in range(6) for x in range(m) for y in range(m)): continue
      assert observable(O,T) is not None
      z['legal']+=1; z['collision']+=len(set(upd))<m
      machines.append(dict(cell=cell,labels=n,bank=bank,updates=upd,action=act,outputs=O,transitions=T))
    cells.append(z)
 return reps,cells,machines
def key(reg,k,r): return f'{reg}:K={k}:R={r}'
def dp(machine,depth=6, witnesses=False):
 O=machine['outputs']; T=machine['transitions']; m=len(O[0]); counts=collections.Counter(); examples={}
 def add(k,v,path):
  counts[k]+=v
  if witnesses and k not in examples: examples[k]=path
 # C: retain only no-output-return paths; track state collision separately.
 live={}
 for a in range(m):
  for b in range(m):
   if a==b: continue
   u,v=T[0][a],T[0][b]; tag='1' if u==v else 'inf'; t=(u,v,tag); live[t]=live.get(t,0)+1
   if witnesses: examples.setdefault(('c',t),((a,),(b,)))
 for lag in range(1,depth+1):
  nxt=collections.Counter(); paths={}
  for (u,v,tag),weight in live.items():
   path=examples.get(('c',(u,v,tag))) if witnesses else None
   for x in range(m):
    p=(path[0]+(x,),path[1]+(x,)) if witnesses else None
    if O[u][x]==O[v][x]: add(key('C',tag,lag),weight,p)
    else:
     t=(T[u][x],T[v][x],tag); nxt[t]+=weight
     if witnesses: paths.setdefault(('c',t),p)
  live=nxt
  if witnesses: examples.update(paths)
 for t,w in live.items(): add(key('C',t[2],'inf'),w,examples.get(('c',t)))
 # D: first update at tick zero, then emit and update unequal pairs.
 live=collections.Counter()
 for a in range(m):
  for b in range(m):
   if a==b: continue
   u,v=T[0][a],T[0][b]; p=((a,),(b,))
   if u==v: add(key('D',1,1),1,p)
   else:
    t=(u,v,0); live[t]+=1
    if witnesses: examples.setdefault(('d',t),p)
 for lag in range(1,depth):
  nxt=collections.Counter(); paths={}
  for (u,v,flag),weight in live.items():
   path=examples.get(('d',(u,v,flag))) if witnesses else None
   for a in range(m):
    for b in range(m):
     f=flag or (lag if O[u][a]==O[v][b] else 0); U,V=T[u][a],T[v][b]
     p=(path[0]+(a,),path[1]+(b,)) if witnesses else None
     if U==V: add(key('D',lag+1,f or lag+1),weight,p)
     else:
      t=(U,V,f); nxt[t]+=weight
      if witnesses: paths.setdefault(('d',t),p)
  live=nxt
  if witnesses: examples.update(paths)
 for t,w in live.items(): add(key('D','inf',t[2] or 'inf'),w,examples.get(('d',t)))
 return counts,{k:v for k,v in examples.items() if isinstance(k,str)}
def literal(machine,depth):
 O=machine['outputs']; T=machine['transitions']; m=len(O[0]); out=collections.Counter()
 def c(u,v,k,lag):
  if lag>depth: out[key('C',k,'inf')]+=1; return
  for a in range(m):
   if O[u][a]==O[v][a]: out[key('C',k,lag)]+=1
   else: c(T[u][a],T[v][a],k,lag+1)
 def d(u,v,f,lag):
  if lag==depth: out[key('D','inf',f or 'inf')]+=1; return
  for a,b in it.product(range(m),repeat=2):
   ff=f or (lag if O[u][a]==O[v][b] else 0); U,V=T[u][a],T[v][b]
   if U==V: out[key('D',lag+1,ff or lag+1)]+=1
   else: d(U,V,ff,lag+1)
 for a,b in it.permutations(range(m),2):
  u,v=T[0][a],T[0][b]; c(u,v,1 if u==v else 'inf',1)
  if u==v: out[key('D',1,1)]+=1
  else: d(u,v,0,1)
 return out
def aggregate(machines,depth=6, cert=False):
 cc=collections.defaultdict(collections.Counter); ee=collections.defaultdict(collections.Counter); witnesses={}; fixed=collections.defaultdict(collections.Counter)
 for i,m in enumerate(machines):
  c,w=dp(m,depth,cert)
  cc[m['cell']].update(c); ee[m['cell']].update(c.keys())
  for k,v in c.items():
   if k.startswith('C:'):
    rr=k.split('R=')[1]; fixed[m['cell']][k]+=v*(1 if rr=='inf' else len(m['bank'])**(depth-int(rr)))
  if cert:
   for k,p in w.items(): witnesses.setdefault(k,{'machine_index':i,'words':p})
 return dict(cell_event_prefix_counts=cc,cell_tuple_existence_counts=ee,common_fixed_lag6_counts=fixed),witnesses
def trace(m,a,b):
 O=m['outputs']; T=m['transitions']; states=[[0],[0]]; outs=[[],[]]
 for j,word in enumerate((a,b)):
  for x in word:
   q=states[j][-1]; outs[j].append(O[q][x]); states[j].append(T[q][x])
 return states,outs
if __name__=='__main__':
 stage=sys.argv[1]; start=time.monotonic()
 if stage=='domain':
  reps,cells,ms=domain(); dump('domain.json',dict(representatives=reps,cells=cells,machines=ms)); print('domain',reps,len(ms),time.monotonic()-start)
 elif stage=='pilot':
  d=json.loads((G/'domain.json').read_text()); ms=d['machines']; sample=[next(m for m in ms if m['cell']==x) for x in ('Y3_A0_X2','Y5_A1_X2','Y5_A1_X3')]
  for m in sample:
   for n in range(1,5): assert dp(m,n)[0]==literal(m,n)
  assert M[1][1]==M[3][3]==0 and 1!=3
  # Rehearse all output classes, empty rows, failure records and round trips.
  result,w=aggregate(sample,6,True); rehearsal={'cells':result,'witnesses':w,'empty':{},'failure':{'status':'FAILED_CONTROL','example':'deliberate'}}
  dump('pilot_roundtrip.json',rehearsal); assert json.loads((G/'pilot_roundtrip.json').read_text())==json.loads(json.dumps(rehearsal))
  dump('pilot.json',{'cells':[m['cell'] for m in sample],'literal_dp_depths':[1,2,3,4],'elapsed':time.monotonic()-start})
  print('pilot',time.monotonic()-start)
 elif stage=='census':
  ms=json.loads((G/'domain.json').read_text())['machines']; result,w=aggregate(ms,6,True); dump('census.json',result); dump('witnesses.json',w); print('census',len(w),time.monotonic()-start)
 elif stage=='validate':
  ms=json.loads((G/'domain.json').read_text())['machines']; obs=0
  for m in ms:
   assert observable(m['outputs'],m['transitions']) is not None; obs+=30
   for n in range(1,5): assert dp(m,n)[0]==literal(m,n)
   assert all(len({m['transitions'][g][x] for g in range(6)})==6 for x in range(len(m['bank'])))
  result,_=aggregate(ms,6); assert result==json.loads((G/'census.json').read_text())
  dump('validation.json',dict(literal_depth4_tuples=len(ms),observable_pairs=obs,rebuild_equal=True,elapsed=time.monotonic()-start)); print('validate',obs,time.monotonic()-start)
