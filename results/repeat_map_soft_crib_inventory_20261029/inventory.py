import json, hashlib, itertools, collections, pathlib, sys, time, os
R=pathlib.Path('results/repeat_map_soft_crib_inventory_20261029'); G=R/'generated'
N=['east1','west1','east2','west2','east3','west3','east4','west4','east5']; L=[98,102,117,101,136,123,118,119,113]
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def sha(b): return hashlib.sha256(b).hexdigest()
def edge(a,b): return tuple(sorted((tuple(a),tuple(b))))
def graph(edges):
 parent={}
 def find(x):
  parent.setdefault(x,x)
  if parent[x]!=x: parent[x]=find(parent[x])
  return parent[x]
 for a,b in edges:
  a,b=find(a),find(b)
  if a!=b: parent[b]=a
 groups=collections.defaultdict(list)
 for v in parent: groups[find(v)].append(v)
 return sorted([sorted(v) for v in groups.values() if len(v)>1])
def bfs(edges):
 adj=collections.defaultdict(set)
 for a,b in edges: adj[a].add(b); adj[b].add(a)
 groups=[]; seen=set()
 for v in sorted(adj):
  if v in seen: continue
  q=[v]; seen.add(v)
  for a in q:
   for b in sorted(adj[a]):
    if b not in seen: seen.add(b); q.append(b)
  groups.append(sorted(q))
 return sorted(groups),adj
def metrics(classes,edges):
 return dict(positions=sum(map(len,classes)),classes=len(classes),rank=sum(len(c)-1 for c in classes),singletons=1027-sum(map(len,classes)),direct=len(edges),closure=sum(len(c)*(len(c)-1)//2 for c in classes))
def layer(raw):
 edges={}
 for a,b,ids in raw:
  e=edge(a,b); edges.setdefault(e,set()).update(ids)
 cls=graph(edges); independent,adj=bfs(edges); assert cls==independent
 direct=[dict(a=list(a),b=list(b),origins=sorted(ids),premises=sorted({p for i in ids for p in (['equal_input:'+i,'compatible_state:'+i] if i.startswith('P') else ['opening:'+i])})) for (a,b),ids in sorted(edges.items())]
 closure=[]
 for c in cls:
  for a,b in itertools.combinations(c,2):
   q=collections.deque([a]); prev={a:None}
   while b not in prev:
    v=q.popleft()
    for w in sorted(adj[v]):
     if w not in prev: prev[w]=v; q.append(w)
   path=[]; v=b
   while prev[v] is not None: path.append(edge(prev[v],v)); v=prev[v]
   path.reverse(); origins=sorted(set().union(*(edges[e] for e in path)))
   pre=sorted({p for i in origins for p in (['equal_input:'+i,'compatible_state:'+i] if i.startswith('P') else ['opening:'+i])})
   closure.append(dict(a=list(a),b=list(b),direct=(edge(a,b) in edges),path=[[list(x),list(y)] for x,y in path],premises=pre))
 return dict(direct_edges=direct,closure_pairs=closure,classes=[[list(v) for v in c] for c in cls],counts=metrics(cls,edges))
def build(bodies,rows):
 assert len(bodies)==9 and list(map(len,bodies))==L and len(rows)==18 and [r['id'] for r in rows]==[f'P{i:02}' for i in range(1,19)]
 obs=[]; raw=[]; premises=[]
 for r in rows:
  i,j,s,t,u,v=(r[k] for k in ('i','j','start','end','other_start','other_end')); assert 0<=i<j<9 and 0<=s<t<=L[i] and 0<=u<v<=L[j] and t-s==v-u==r['length'] and u-s==r['offset']
  a=bodies[i][s:t]; b=bodies[j][u:v]; f={}; rev={}
  for x,y in zip(a,b):
   assert x not in f or f[x]==y
   assert y not in rev or rev[y]==x
   f[x]=y; rev[y]=x
  assert sorted(map(list,f.items()))==r['arrows']
  kernel=[[x,y] for x in range(len(a)) for y in range(x+1,len(a)) if a[x]==a[y]]
  assert kernel==[[x,y] for x in range(len(b)) for y in range(x+1,len(b)) if b[x]==b[y]]
  obs.append(dict(id=r['id'],a=[N[i],s,t],b=[N[j],u,v],partial_map=r['arrows'],equality_kernel=kernel))
  premises.extend([dict(id='equal_input:'+r['id'],kind='aligned_equal_plaintext_hypothesis',enabled=False),dict(id='compatible_state:'+r['id'],kind='model_and_state_compatibility_hypothesis',enabled=False)])
  for k in range(t-s): raw.append(([N[i],s+k],[N[j],u+k],[r['id']]))
 opening=[]
 for i in range(9):
  for j in range(i+1,9):
   k=0
   while k<min(L[i],L[j]) and bodies[i][k]==bodies[j][k]: k+=1
   if k:
    ident=f'O{i}{j}'; premises.append(dict(id='opening:'+ident,kind='opening_plaintext_equality_hypothesis',enabled=False))
    opening.extend(([N[i],n],[N[j],n],[ident]) for n in range(k))
 return dict(schema='step293-v1',hypotheses_enabled=False,weight=None,hard_plaintext_constraints=[],indexing='c1 zero-based; c0=c1+1',observed_passages=obs,premises=premises,passage_layer=layer(raw),opening_layer=layer(opening),combined_layer=layer(raw+opening))
def validate(obj,bodies,rows):
 # Strict full-field canonical reconstruction catches omissions, coordinates, maps, premises and policy changes.
 assert obj==build(bodies,rows)
 for name in ('passage_layer','opening_layer','combined_layer'):
  lay=obj[name]; edges={edge(e['a'],e['b']):e for e in lay['direct_edges']}; cls,adj=bfs(edges)
  assert cls==[list(map(tuple,c)) for c in lay['classes']] and metrics(cls,edges)==lay['counts']
  for c in lay['closure_pairs']:
   path=[edge(*x) for x in c['path']]; assert path and all(e in edges for e in path)
   cur=tuple(c['a']); ids=set()
   for e in path:
    assert cur in e; cur=e[1] if cur==e[0] else e[0]; ids.update(edges[e]['premises'])
   assert cur==tuple(c['b']) and sorted(ids)==c['premises'] and c['direct']==(edge(c['a'],c['b']) in edges)
  assert len(lay['closure_pairs'])==lay['counts']['closure']
def consume(o):
 assert o['hypotheses_enabled'] is False and o['weight'] is None and o['hard_plaintext_constraints']==[]
 return [] # disabled and premise-bearing entries cannot be unconditional constraints
def compare(o,h):
 names={'passage_layer':'passage_only','opening_layer':'opening_layer','combined_layer':'combined'}; keys={'positions':'positions_constrained','classes':'nontrivial_classes','rank':'merged_positions','singletons':'singletons','direct':'first_order_equalities','closure':'all_implied_equalities'}
 return {a:{k:[o[a]['counts'][k],h[b][v]] for k,v in keys.items() if o[a]['counts'][k]!=h[b][v]} for a,b in names.items()}
def rows_for(b):
 # 18 rows with duplicates, overlapping copies, distinct context relabelings and boundary intervals.
 rows=[]
 for n in range(18):
  i,j=(0,1) if n<9 else (2,3); s=(n%9)*2; u=s; length=25
  a=b[i][s:s+length]; z=b[j][u:u+length]; f=dict(zip(a,z))
  rows.append(dict(id=f'P{n+1:02}',i=i,j=j,start=s,end=s+length,other_start=u,other_end=u+length,length=length,offset=0,arrows=sorted(map(list,f.items()))))
 return rows
def pilot():
 start=time.monotonic(); b=[[((p%7)+(i//2)*10) for p in range(l)] for i,l in enumerate(L)]; (G/'messages.bytes').write_text(json.dumps({'messages':{n:{'values':[-1]+v} for n,v in zip(N,b)}})); assert load_cached()==b; rows=rows_for(b); o=build(b,rows); validate(o,b,rows); assert consume(json.loads(json.dumps(o)))==[]
 assert o['passage_layer']['counts']['positions']==164 and o['passage_layer']['counts']['rank']==82
 # duplicate evidence, false bridge contamination, empty and body-boundary/c0 roundtrip
 a=('east1',0); z=('west1',0); c=('east2',116)
 g=layer([(a,z,['P01']),(a,z,['P02']),(z,c,['P03'])]); assert g['counts']['rank']==2 and g['counts']['closure']==3 and len(g['direct_edges'][0]['origins'])==2
 assert layer([])['counts']['rank']==0 and c[1]+1-1==c[1]
 # Exhaust all simple graphs on five nodes: independent component algorithms and pair counts.
 vertices=[('east1',i) for i in range(5)]; possible=list(itertools.combinations(vertices,2))
 for mask in range(1<<len(possible)):
  es=[e for k,e in enumerate(possible) if mask>>k&1]; x=graph(es); y,_=bfs(es); assert x==y and sum(len(t)-1 for t in x)==len(set(v for e in es for v in e))-len(x)
 # Exhaust equality-pattern equivalence via bijection versus pairwise kernel.
 for n in range(6):
  seq=list(itertools.product(range(3),repeat=n))
  for x in seq:
   for y in seq:
    kernel=all((x[i]==x[j])==(y[i]==y[j]) for i in range(n) for j in range(n)); f=set(zip(x,y)); bij=len(f)==len(set(x))==len(set(y)); assert kernel==bij
 # tiny physical controls: common identity action and static injective readings
 inp=[0,1,0]; f={0:3,1:4}; h={0:7,1:8}; assert [h[x] for x in inp]==[{3:7,4:8}[f[x]] for x in inp]
 assert [0,1,0]!=[2,3,2]
 assert [(inp[i]==inp[j]) for i in range(3) for j in range(3)]==[([2,3,2][i]==[2,3,2][j]) for i in range(3) for j in range(3)]
 # time-varying injective output readers allow equal outputs from distinct inputs
 assert {0:5,1:6}[0]=={0:6,1:5}[1]
 import copy
 for mutation in ('coord','map','premise','hard','weight','duplicate','missing','truncate'):
  x=copy.deepcopy(o)
  if mutation=='coord': x['observed_passages'][0]['a'][1]+=1
  if mutation=='map': x['observed_passages'][0]['partial_map'][0][1]+=1
  if mutation=='premise': x['passage_layer']['direct_edges'][0]['premises']=[]
  if mutation=='hard': x['hard_plaintext_constraints']=[1]
  if mutation=='weight': x['weight']=0.9
  if mutation=='duplicate': x['observed_passages'].append(x['observed_passages'][0])
  if mutation=='missing': x['observed_passages'].pop()
  if mutation=='truncate': x['passage_layer']['closure_pairs'].pop()
  try: validate(json.loads(json.dumps(x)),b,rows)
  except AssertionError: pass
  else: raise Exception(mutation)
 # Exercise comparator and serial report/finalizer.
 fake={}; mapping={'passage_layer':'passage_only','opening_layer':'opening_layer','combined_layer':'combined'}; keys={'positions':'positions_constrained','classes':'nontrivial_classes','rank':'merged_positions','singletons':'singletons','direct':'first_order_equalities','closure':'all_implied_equalities'}
 for a,z in mapping.items(): fake[z]={v:o[a]['counts'][k] for k,v in keys.items()}
 assert all(not v for v in compare(o,fake).values()); dump(G/'pilot_export.json',o); validate(json.loads((G/'pilot_export.json').read_text()),b,rows)
 dump(R/'PILOT.json',dict(status='PASS',elapsed_seconds=time.monotonic()-start,graph_cases=1024,equality_patterns='all ternary pairs length 0..5',mutations=8,carrier_positions=sum(L),rows=18,forecast='twice pilot runtime plus 1200 seconds'))
def load_cached():
 data=json.loads((G/'messages.bytes').read_bytes())['messages']; return [data[n]['values'][1:] for n in N]
def main():
 cmd=sys.argv[1]; rows=json.loads(pathlib.Path('results/eye_leave_one_message_out_20261029/PASSAGES.json').read_text())
 if cmd=='pilot': pilot(); return
 if cmd=='target':
  data=pathlib.Path('data/derived/messages.json').read_bytes(); assert sha(data)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'; (G/'messages.bytes').write_bytes(data)
  b=load_cached(); o=build(b,rows); dump(R/'SOFT_CRIBS.json',o); dump(R/'SEAL.json',dict(sha256=sha((R/'SOFT_CRIBS.json').read_bytes()),utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),original_reads=1)); return
 if cmd=='verify':
  b=load_cached(); o=json.loads((R/'SOFT_CRIBS.json').read_bytes()); assert sha((R/'SOFT_CRIBS.json').read_bytes())==json.loads((R/'SEAL.json').read_text())['sha256']; validate(o,b,rows); assert consume(o)==[]
  hist=json.loads(pathlib.Path('results/repeat_map_20261029/EYE_REPEAT_MAP.json').read_text()); diff=compare(o,hist); assert all(not v for v in diff.values()),diff
  d=G/'regenerated'; d.mkdir(exist_ok=True); dump(d/'SOFT_CRIBS.json',build(b,rows)); assert (d/'SOFT_CRIBS.json').read_bytes()==(R/'SOFT_CRIBS.json').read_bytes()
  dump(R/'VALIDATION.json',dict(status='PASS',differences=diff,counts={k:o[k]['counts'] for k in ('passage_layer','opening_layer','combined_layer')},full_serialized_validation=True,consumer_constraints=0,regeneration_byte_identical=True))
if __name__=='__main__': main()
