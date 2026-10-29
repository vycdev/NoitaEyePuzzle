#!/usr/bin/env python3
"""Step 300 conditional graph exporter and independent reachability audit."""
import collections, itertools, json, hashlib, pathlib, sys, time, csv
R=pathlib.Path(__file__).parent; G=R/'generated'; G.mkdir(exist_ok=True)
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
EXPECTED='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def sha(b): return hashlib.sha256(b).hexdigest()
def edge(a,b): return tuple(sorted((a,b)))
def graphs(origins):
 e=collections.defaultdict(list)
 for o in origins:
  for a,b in o['edges']: e[edge(a,b)].append(o['id'])
 return {k:sorted(v) for k,v in sorted(e.items())}
def uf(edges):
 par={}
 def root(a):
  par.setdefault(a,a)
  while par[a]!=a:
   par[a]=par[par[a]];a=par[a]
  return a
 for a,b in edges:
  x,y=root(a),root(b)
  if x!=y: par[y]=x
 groups=collections.defaultdict(list)
 for a in par: groups[root(a)].append(a)
 return sorted([sorted(g) for g in groups.values() if len(g)>1])
def bfs(edges):
 adj=collections.defaultdict(set)
 for a,b in edges: adj[a].add(b);adj[b].add(a)
 groups=[];seen=set()
 for s in sorted(adj):
  if s in seen: continue
  q=collections.deque([s]);seen.add(s);g=[]
  while q:
   a=q.popleft();g.append(a)
   for b in sorted(adj[a]):
    if b not in seen:seen.add(b);q.append(b)
  groups.append(sorted(g))
 return sorted(groups)
def pairs(groups): return {tuple(p) for g in groups for p in itertools.combinations(g,2)}
def path(edges,a,b):
 adj=collections.defaultdict(set)
 for x,y in edges: adj[x].add(y);adj[y].add(x)
 q=collections.deque([a]);prev={a:None}
 while q and b not in prev:
  x=q.popleft()
  for y in sorted(adj[x]):
   if y not in prev:prev[y]=x;q.append(y)
 if b not in prev: raise ValueError('no path')
 p=[];x=b
 while x is not None:p.append(x);x=prev[x]
 return p[::-1]
def active(origins,enabled):
 return graphs([o for o in origins if set(o['premises'])<=enabled])
def layer(origins,positions):
 es=graphs(origins); gs=uf(es); assert gs==bfs(es)
 return {'edges':[{'a':a,'b':b,'origins':ids} for (a,b),ids in es.items()], 'classes':gs,'rank':sum(len(g)-1 for g in gs),'singletons':positions-sum(map(len,gs)), 'closure':[{'a':a,'b':b,'path':path(es,a,b)} for a,b in sorted(pairs(gs))]}
def assemble(bodies,rows):
 offsets={};n=0
 for name,vs in bodies.items(): offsets[name]=n;n+=len(vs)
 cores=[]; origins=[]
 for row in rows:
  a,b=NAMES[row['i']],NAMES[row['j']]; s,t=row['start'],row['other_start']; L=row['length']
  assert row['end']==s+L and row['other_end']==t+L and 0<=s<s+L<=len(bodies[a]) and 0<=t<t+L<=len(bodies[b])
  x=bodies[a][s:s+L];y=bodies[b][t:t+L]; mp=dict(zip(x,y)); rev=dict(zip(y,x))
  assert len(mp)==len(rev) and all(mp[u]==v and rev[v]==u for u,v in zip(x,y))
  assert sorted([list(z) for z in mp.items()])==row['arrows']
  kernel=[[i,j] for i in range(L) for j in range(i+1,L) if x[i]==x[j]]
  cores.append({'id':row['id'],'body_a':a,'start_c1':s,'end_c1':s+L,'start_c0':s+1,'body_b':b,'other_start_c1':t,'other_end_c1':t+L,'other_start_c0':t+1,'map':sorted([list(z) for z in mp.items()]),'kernel':kernel})
  origins.append({'id':row['id'],'layer':'passage','premises':[row['id']+':equal_input',row['id']+':compatible_state'],'edges':[list(edge(offsets[a]+s+k,offsets[b]+t+k)) for k in range(L)]})
 for i,a in enumerate(NAMES):
  for b in NAMES[i+1:]:
   L=0
   for x,y in zip(bodies[a],bodies[b]):
    if x!=y: break
    L+=1
   if L:
    id='opening:'+a+':'+b
    origins.append({'id':id,'layer':'opening','premises':[id], 'edges':[list(edge(offsets[a]+k,offsets[b]+k)) for k in range(L)]})
 return {'schema':'step300-v1','status':'CONDITIONAL','hypotheses_enabled':False,'weight':None,'hard_constraints':[], 'bodies':[{ 'name':k,'length':len(v),'offset':offsets[k]} for k,v in bodies.items()], 'cores':cores,'origins':origins,'layers':{l:layer([o for o in origins if l=='combined' or o['layer']==l],n) for l in ['passage','opening','combined']}}
def validate(obj,expected):
 # Strict canonical reconstruction detects unknown fields, deleted/duplicated rows and changes even if hashes are recomputed.
 if obj!=expected: raise ValueError('serialized reconstruction mismatch')
 if obj['status']!='CONDITIONAL' or obj['hypotheses_enabled'] is not False or obj['weight'] is not None or obj['hard_constraints']!=[]: raise ValueError('policy')
 ids={o['id'] for o in obj['origins']}; assert len(ids)==len(obj['origins'])
 for l,v in obj['layers'].items():
  os=[o for o in obj['origins'] if l=='combined' or o['layer']==l];es=graphs(os)
  if v['classes']!=bfs(es): raise ValueError('classes')
  for w in v['closure']:
   p=w['path']
   if p[0]!=w['a'] or p[-1]!=w['b'] or any(edge(a,b) not in es for a,b in zip(p,p[1:])):raise ValueError('path')
  if {(w['a'],w['b']) for w in v['closure']}!=pairs(bfs(es)):raise ValueError('closure')
def partitions(n):
 def rec(a,m):
  if len(a)==n: yield tuple(a);return
  for i in range(m+2): yield from rec(a+[i],max(m,i))
 yield from rec([0],0)
def pilot():
 start=time.monotonic(); edges=list(itertools.combinations(range(5),2)); parts=list(partitions(5));assert len(parts)==52
 bundles=[{0,1},{1,2},{2,3,4},{0,4,5}]; checks=0
 # partition equivalence bitmasks independent of either connectivity algorithm
 pm=[]
 for p in parts: pm.append(sum((1<<i) for i,(a,b) in enumerate(edges) if p[a]==p[b]))
 allbits=(1<<10)-1
 for graph in range(1024):
  for mask in range(64):
   enabled={i for i in range(6) if mask>>i&1}; a=[];bits=0
   for i,e in enumerate(edges):
    if graph>>i&1 and any(bundles[j]<=enabled for j in ([i%4,(i+1)%4] if i%3==0 else [i%4])): a.append(e);bits|=1<<i
   forced=allbits
   for p in pm:
    if p&bits==bits: forced &= p
   got=sum(1<<i for i,e in enumerate(edges) if e in pairs(bfs(a)))
   assert got==forced and bfs(a)==uf(a);checks+=1
 dump(G/'pilot_graph.json',{'cells':checks,'partitions':52,'discrepancies':0,'seconds':round(time.monotonic()-start,3)})
 print('pilot exhaustive',checks,flush=True)
if __name__=='__main__':
 if sys.argv[1]=='pilot':pilot()
def compare(a,b):
 return {'equal':a==b,'left_sha256':sha(json.dumps(a,sort_keys=True).encode()),'right_sha256':sha(json.dumps(b,sort_keys=True).encode())}
def report(out, comparison):
 out.mkdir(parents=True,exist_ok=True)
 with (out/'report.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['comparison','equal']);w.writerow(['inventory',comparison['equal']])
 (out/'report.md').write_text('# Conditional graph comparison\n\nInventory comparison: '+('MATCH' if comparison['equal'] else 'DIFFERENCE')+'.\n')
 dump(out/'final.json',comparison)
def fullpilot():
 lengths=[114]*8+[115];bodies={k:[(i*11+j)%83 for j in range(lengths[i])] for i,k in enumerate(NAMES)}
 rows=[]
 for k in range(18):
  i=k%8;j=i+1;s=(k*7)%70;t=s;L=25
  a=bodies[NAMES[i]][s:s+L];b=bodies[NAMES[j]][t:t+L]
  rows.append({'id':f'P{k+1:02}','i':i,'j':j,'start':s,'end':s+L,'other_start':t,'other_end':t+L,'length':L,'arrows':sorted([list(x) for x in dict(zip(a,b)).items()])})
 x=assemble(bodies,rows);p=G/'pilot_export.json';dump(p,x);y=json.loads(p.read_text());validate(y,x)
 assert sum(z['length'] for z in y['bodies'])==1027 and len(y['cores'])==18
 # Rebuild from inputs to a clean separate directory and byte-compare.
 regen=G/'pilot_regen';regen.mkdir(exist_ok=True);dump(regen/'inventory.json',assemble(bodies,rows));assert p.read_bytes()==(regen/'inventory.json').read_bytes()
 report(G/'pilot_report',compare(x,y));z=json.loads(json.dumps(y));z['weight']=1;report(G/'pilot_failure_report',compare(x,z));assert 'DIFFERENCE' in (G/'pilot_failure_report'/'report.md').read_text()
 mutations=[]
 def mutate(fn):
  z=json.loads(json.dumps(y));fn(z);mutations.append(z)
 mutate(lambda z:z['cores'][0].__setitem__('start_c1',-1))
 mutate(lambda z:z['cores'][0]['map'][0].__setitem__(1,999))
 mutate(lambda z:z['origins'][0]['premises'].append('unknown'))
 mutate(lambda z:z['origins'][0]['premises'].pop())
 mutate(lambda z:z['layers']['passage']['edges'][0]['origins'].append('unknown'))
 mutate(lambda z:z['layers']['passage']['closure'][0].__setitem__('path',[999,998]))
 mutate(lambda z:z['cores'].append(z['cores'][0]))
 mutate(lambda z:z['cores'].pop())
 mutate(lambda z:z['hard_constraints'].append([0,1]))
 mutate(lambda z:z.__setitem__('weight',.5))
 rejected=0
 for z in mutations:
  raw=json.dumps(z);sha(raw.encode())
  try:validate(json.loads(raw),x)
  except (ValueError,AssertionError,KeyError,IndexError):rejected+=1
 try: json.loads(p.read_text()[:-10])
 except json.JSONDecodeError:rejected+=1
 assert rejected==11
 # Planted overlapping carriers: truth is labels; false bridge joins two true components.
 planted=0
 for seed in range(16):
  true=[{'id':'a','premises':['a','state'],'edges':[[0,1],[1,2]]},{'id':'b','premises':['b','state'],'edges':[[2,3]]}]
  false={'id':'false','premises':['f','state'],'edges':[[3,4]]};truth=[seed]*4+[seed+1]
  good=active(true,{'a','b','state'});bad=active(true+[false],{'a','b','f','state'});disabled=active(true+[false],{'a','b','state'})
  assert all(truth[a]==truth[b] for a,b in pairs(bfs(good)))
  assert any(truth[a]!=truth[b] for a,b in pairs(bfs(bad))) and pairs(bfs(disabled))==pairs(bfs(good));planted+=2
 # OR over duplicate origins; AND within each, alternate paths and cross-layer edge.
 origins=[{'id':'a','premises':['x','y'],'edges':[[0,1]]},{'id':'b','premises':['z'],'edges':[[0,1],[1,2]]},{'id':'c','premises':['w'],'edges':[[0,2]]}]
 assert pairs(bfs(active(origins,{'x'})))==set()
 assert (0,2) in pairs(bfs(active(origins,{'z'}))) and (0,2) in pairs(bfs(active(origins,{'w'})))
 dump(G/'pilot_full.json',{'artificial_positions':1027,'passages':18,'planted_carriers':planted,'mutation_rejections':rejected,'failure_report':'DIFFERENCE','regeneration':'byte-identical','status':'PASS'})
 print('full pilot PASS',flush=True)
if __name__=='__main__' and sys.argv[1]=='fullpilot':fullpilot()
def schedules(origins):
 ids=[o['id'] for o in origins];pr=sorted({p for o in origins for p in o['premises']});bundles={o['id']:set(o['premises']) for o in origins};allp=set(pr)
 out=[('disabled',set()),('all',allp)]
 out += [('origin:'+i,bundles[i]) for i in ids]
 out += [('pair:'+a+':'+b,bundles[a]|bundles[b]) for a,b in itertools.combinations(ids,2)]
 out += [('minus:'+p,allp-{p}) for p in pr]
 for i in range(256): out.append((f'mask:{i}',{p for p in pr if hashlib.sha256(f'step300-mask-{i}-{p}'.encode()).digest()[0]<128}))
 return out
def run_schedules(obj,out):
 origins=obj['origins'];results=[];start=time.monotonic();allpairs=None
 for name,enabled in schedules(origins):
  es=active(origins,enabled);a=uf(es);b=bfs(es);assert a==b
  ps=pairs(a);assert ps==pairs(b)
  if name=='disabled': assert not ps
  if name=='all': allpairs=ps
  else:
   if allpairs is not None: assert ps<=allpairs
  # BFS trees certify every implied pair by paths made entirely of active edges.
  adj=collections.defaultdict(set)
  for u,v in es: adj[u].add(v);adj[v].add(u)
  for group in b:
   for u in group:
    seen={u};queue=collections.deque([u])
    while queue:
     v=queue.popleft()
     for w in adj[v]:
      if w not in seen: seen.add(w);queue.append(w)
    assert set(group)<=seen
  encoded=json.dumps(sorted(ps),separators=(',',':')).encode()
  results.append({'schedule':name,'enabled':sorted(enabled),'direct':len(es),'pairs':len(ps),'pair_sha256':sha(encoded)})
 dump(out,results)
 return {'schedules':len(results),'seconds':round(time.monotonic()-start,3),'zero_discrepancies':True,'witnesses':'active BFS reachability trees'}
def extra_pilot():
 x=json.loads((G/'pilot_export.json').read_text()); t=run_schedules(x,G/'pilot_schedules.json')
 # 16 deterministic carrier variations, each with 3 overlapping passages over five positions.
 carriers=0
 for seed in range(16):
  origins=[{'id':'p1','premises':['e1','s1'],'edges':[[0,1],[1,2]]}, {'id':'p2','premises':['e2','s2'],'edges':[[2,3]]}, {'id':'p3','premises':['e3','s3'],'edges':[[3,4]]}]
  true=[seed]*5; false=[seed]*4+[seed+1];on={'e1','s1','e2','s2','e3','s3'};off=on-{'e3'}
  for labels,isfalse in [(true,False),(false,True)]:
   consequences=pairs(bfs(active(origins,on)));bad={(a,b) for a,b in consequences if labels[a]!=labels[b]}
   assert bool(bad)==isfalse
   assert not {(a,b) for a,b in pairs(bfs(active(origins,off))) if labels[a]!=labels[b]}
   carriers+=1
 # Actual schedule outputs/report and finalizer regenerated in independent clean directory.
 regen=G/'pilot_schedule_regen';regen.mkdir(exist_ok=True);run_schedules(x,regen/'schedules.json')
 assert (G/'pilot_schedules.json').read_bytes()==(regen/'schedules.json').read_bytes()
 c=compare(json.loads((G/'pilot_schedules.json').read_text()),json.loads((regen/'schedules.json').read_text()));report(regen,c)
 dump(G/'pilot_schedules_receipt.json',dict(t,carriers=carriers,regeneration='byte-identical'))
 print('schedule pilot',t,flush=True)
def target():
 raw=(R.parent/'repeat_map_soft_crib_inventory_20261029/generated/messages.bytes').read_bytes();assert sha(raw)==EXPECTED
 m=json.loads(raw)['messages']; assert list(m)==NAMES
 bodies={k:m[k]['values'][1:] for k in NAMES}; rows=json.loads((R.parent/'eye_leave_one_message_out_20261029/PASSAGES.json').read_text());assert len(rows)==18
 x=assemble(bodies,rows);assert sum(map(len,bodies.values()))==1027
 out=G/'scientific';out.mkdir(exist_ok=False);dump(out/'inventory.json',x);validate(json.loads((out/'inventory.json').read_text()),x)
 schedule=run_schedules(x,out/'schedules.json');report(out,compare(x,json.loads((out/'inventory.json').read_text())))
 inventory={p.name:{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in sorted(out.iterdir()) if p.is_file()}
 dump(R/'SCIENTIFIC_SEAL.json',{'files':inventory,'schedule':schedule,'source_sha256':EXPECTED,'source_reads_target':1})
 print('sealed',schedule,flush=True)
 regen=G/'clean_regeneration';regen.mkdir(exist_ok=False);dump(regen/'inventory.json',assemble(bodies,rows));run_schedules(x,regen/'schedules.json');report(regen,compare(x,json.loads((regen/'inventory.json').read_text())))
 assert all((out/p.name).read_bytes()==p.read_bytes() for p in regen.iterdir())
 dump(R/'REGENERATION.json',{'byte_identical':True,'files':sorted(p.name for p in regen.iterdir())})
if __name__=='__main__' and sys.argv[1]=='extra_pilot':extra_pilot()
if __name__=='__main__' and sys.argv[1]=='target':target()
def carrier_pilot():
 count=0
 for seed in range(16):
  bodies={name:[(seed+7*i+k)%83 for k in range(2)] for i,name in enumerate(NAMES)}
  rows=[]
  for k in range(3):
   a=bodies[NAMES[k]];b=bodies[NAMES[k+1]]
   rows.append({'id':f'P{k+1:02}','i':k,'j':k+1,'start':0,'end':2,'other_start':0,'other_end':2,'length':2,'arrows':sorted([list(p) for p in zip(a,b)])})
  obj=assemble(bodies,rows);raw=json.dumps(obj);validate(json.loads(raw),obj)
  origins=[o for o in obj['origins'] if o['layer']=='passage'];on={p for o in origins for p in o['premises']};off=on-set(origins[2]['premises'])
  true=list(range(18));
  for g in bfs(active(origins,on)):
   for q in g:true[q]=g[0]
  false=true[:];false[6]=1000+seed
  for labels,expected in [(true,False),(false,True)]:
   bad={(a,b) for a,b in pairs(bfs(active(origins,on))) if labels[a]!=labels[b]}
   assert bool(bad)==expected
   assert not {(a,b) for a,b in pairs(bfs(active(origins,off))) if labels[a]!=labels[b]}
   count+=1
 dump(G/'pilot_carriers.json',{'exported_overlapping_passage_carriers':count,'true':16,'false':16,'false_disabled_blocked':16})
 print('exported carriers',count,flush=True)
if __name__=='__main__' and sys.argv[1]=='carrier_pilot':carrier_pilot()
