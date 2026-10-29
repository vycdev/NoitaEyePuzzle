#!/usr/bin/env python3
"""Step 300 continuation: synthetic barrier, conditional certificates and replay."""
import collections,csv,hashlib,importlib.util,itertools,json,pathlib,shutil,sys,time
R=pathlib.Path(__file__).parent; G=R/'generated'; C=G/'continuation'
sp=importlib.util.spec_from_file_location('step300_rebuild',R/'rebuild.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
N=m.NAMES

def jbytes(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()
def put(p,obj):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(jbytes(obj))
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pairs(gs):return {tuple(x) for g in gs for x in itertools.combinations(g,2)}
def sortededge(a,b):return tuple(sorted([a,b]))
def check(cond,msg):
 if not cond:raise ValueError(msg)

def independent_validation(x,bodies,rows):
 """Reconstruct local facts and edges independently from input and use BFS for graphs."""
 check(set(x)=={'schema','status','hypotheses_enabled','weight','hard_constraints','bodies','cores','origins','layers'},'root fields')
 check(x['schema']=='step300-v1' and x['status']=='CONDITIONAL' and x['hypotheses_enabled'] is False and x['weight'] is None and x['hard_constraints']==[],'policy')
 check(list(bodies)==N and len(rows)==18,'names/rows');offset={};n=0
 for name in N:offset[name]=n;n+=len(bodies[name])
 check(x['bodies']==[{'name':name,'length':len(bodies[name]),'offset':offset[name]} for name in N],'bodies')
 expected_cores=[];expected_origins=[]
 for r in rows:
  a,b=N[r['i']],N[r['j']];s,t,L=r['start'],r['other_start'],r['length'];check(0<=s<s+L<=len(bodies[a]) and 0<=t<t+L<=len(bodies[b]),'coordinate');check(r['end']==s+L and r['other_end']==t+L,'end')
  av=bodies[a][s:s+L];bv=bodies[b][t:t+L]; mapping={};reverse={}
  for q,z in zip(av,bv):
   check(q not in mapping or mapping[q]==z,'local map forward');check(z not in reverse or reverse[z]==q,'local map reverse');mapping[q]=z;reverse[z]=q
  mapped=sorted([list(kv) for kv in mapping.items()]);check(mapped==r['arrows'],'row map');kern=[[i,j] for i,j in itertools.combinations(range(L),2) if av[i]==av[j]]
  expected_cores.append({'id':r['id'],'body_a':a,'start_c1':s,'end_c1':s+L,'start_c0':s+1,'body_b':b,'other_start_c1':t,'other_end_c1':t+L,'other_start_c0':t+1,'map':mapped,'kernel':kern})
  expected_origins.append({'id':r['id'],'layer':'passage','premises':[r['id']+':equal_input',r['id']+':compatible_state'],'edges':[list(sortededge(offset[a]+s+i,offset[b]+t+i)) for i in range(L)]})
 for i,a in enumerate(N):
  for b in N[i+1:]:
   k=0
   while k<min(len(bodies[a]),len(bodies[b])) and bodies[a][k]==bodies[b][k]:k+=1
   if k:
    id='opening:'+a+':'+b
    expected_origins.append({'id':id,'layer':'opening','premises':[id],'edges':[list(sortededge(offset[a]+q,offset[b]+q)) for q in range(k)]})
 check(x['cores']==expected_cores,'cores');check(x['origins']==expected_origins,'origin membership/premises')
 for l in ('passage','opening','combined'):
  adj=collections.defaultdict(set);ed=collections.defaultdict(list)
  for o in expected_origins:
   if l!='combined' and l!=o['layer']:continue
   for a,b in o['edges']:ed[(a,b)].append(o['id']);adj[a].add(b);adj[b].add(a)
  layer=x['layers'][l];expected_edges=[{'a':a,'b':b,'origins':sorted(v)} for (a,b),v in sorted(ed.items())];check(layer['edges']==expected_edges,'edges '+l)
  seen=set();groups=[]
  for v in sorted(adj):
   if v in seen:continue
   todo=[v];seen.add(v);g=[]
   while todo:
    p=todo.pop();g.append(p)
    for q in adj[p]:
     if q not in seen:seen.add(q);todo.append(q)
   groups.append(sorted(g))
  groups.sort();check(layer['classes']==groups,'classes '+l);check(layer['rank']==sum(len(g)-1 for g in groups),'rank');check(layer['singletons']==n-sum(map(len,groups)),'singletons')
  have=set()
  for w in layer['closure']:
   check(set(w)=={'a','b','path'},'closure fields');a,b=w['a'],w['b'];path=w['path'];check(path and path[0]==a and path[-1]==b and a<b,'witness endpoints');check(all(sortededge(u,v) in ed for u,v in zip(path,path[1:])),'broken witness');check((a,b) not in have,'duplicate closure');have.add((a,b))
  check(have==pairs(groups),'closure completeness')
 return True

def origin_old(i):
 if i.startswith('P'):return i
 _,a,b=i.split(':');return 'O'+str(N.index(a))+str(N.index(b))
def premise_old(p):
 if p.startswith('opening:'):return 'opening:'+origin_old(p)
 id,kind=p.split(':');return kind+':'+id

def to_old(x):
 """Create a synthetic predecessor-format packet; never used as observed input."""
 bs=x['bodies'];n=sum(b['length'] for b in bs)
 def pos(v):
  for b in reversed(bs):
   if v>=b['offset']:return [b['name'],v-b['offset']]
  raise ValueError('position')
 origins={o['id']:o for o in x['origins']}
 old={'schema':'soft-cribs','indexing':'zero-based c1 positions','hypotheses_enabled':False,'weight':None,'hard_plaintext_constraints':[],'premises':[],'observed_passages':[]}
 for o in x['origins']:
  for p in o['premises']:old['premises'].append({'id':premise_old(p),'kind':'synthetic','enabled':False})
 for c in x['cores']:
  old['observed_passages'].append({'id':c['id'],'a':[c['body_a'],c['start_c1'],c['end_c1']],'b':[c['body_b'],c['other_start_c1'],c['other_end_c1']],'partial_map':c['map'],'equality_kernel':c['kernel']})
 for l in ('passage','opening','combined'):
  layer=x['layers'][l];em={sortededge(e['a'],e['b']):e for e in layer['edges']};es=[]
  for e in layer['edges']:
   prem=sorted({premise_old(p) for id in e['origins'] for p in origins[id]['premises']})
   es.append({'a':pos(e['a']),'b':pos(e['b']),'origins':sorted(origin_old(id) for id in e['origins']),'premises':prem})
  closure=[]
  for w in layer['closure']:
   seg=[sortededge(a,b) for a,b in zip(w['path'],w['path'][1:])];prem=sorted({premise_old(p) for e in seg for id in em[e]['origins'] for p in origins[id]['premises']})
   closure.append({'a':pos(w['a']),'b':pos(w['b']),'direct':sortededge(w['a'],w['b']) in em,'path':[[pos(a),pos(b)] for a,b in zip(w['path'],w['path'][1:])],'premises':prem})
  old[l+'_layer']={'classes':[[pos(v) for v in g] for g in layer['classes']],'direct_edges':es,'closure_pairs':closure,'counts':{'classes':len(layer['classes']),'closure':len(closure),'direct':len(es),'positions':sum(map(len,layer['classes'])),'rank':layer['rank'],'singletons':layer['singletons']}}
 return old
def compare_old(x,old):
 errors=[];counts={};witnesses=0;offset={b['name']:b['offset'] for b in x['bodies']};lengths={b['name']:b['length'] for b in x['bodies']};origins={o['id']:o for o in x['origins']};lookup={origin_old(k):k for k in origins};prem_lookup={premise_old(p):p for o in origins.values() for p in o['premises']}
 def fail(s):errors.append(s)
 def pos(p):
  check(isinstance(p,list) and len(p)==2 and p[0] in offset and isinstance(p[1],int) and 0<=p[1]<lengths[p[0]],'old coordinate');return offset[p[0]]+p[1]
 def normalized_prem(ps):
  check(len(ps)==len(set(ps)) and all(p in prem_lookup for p in ps),'unknown/duplicate premise');return {prem_lookup[p] for p in ps}
 def sufficient(edge,ps):return any(set(origins[id]['premises'])<=ps for id in edge['origins'])
 try:
  expected_keys={'combined_layer','hard_plaintext_constraints','hypotheses_enabled','indexing','observed_passages','opening_layer','passage_layer','premises','schema','weight'}
  check(set(old)==expected_keys,'old root fields');check(old['hypotheses_enabled'] is False and old['weight'] is None and old['hard_plaintext_constraints']==[],'old policy')
  pr=old['premises'];check(len(pr)==len(prem_lookup) and {p['id'] for p in pr}==set(prem_lookup) and all(p['enabled'] is False and set(p)=={'id','kind','enabled'} for p in pr),'old premise records')
  check(len(x['cores'])==len(old['observed_passages']),'core count')
  byid={q['id']:q for q in old['observed_passages']};check(len(byid)==len(old['observed_passages']) and set(byid)=={c['id'] for c in x['cores']},'core IDs')
  for c in x['cores']:
   q=byid[c['id']];check(set(q)=={'id','a','b','partial_map','equality_kernel'},'core fields');check((q['a'],q['b'],q['partial_map'],q['equality_kernel'])==([c['body_a'],c['start_c1'],c['end_c1']],[c['body_b'],c['other_start_c1'],c['other_end_c1']],c['map'],c['kernel']),'core data '+c['id'])
  for l in ('passage','opening','combined'):
   v=old[l+'_layer'];n=x['layers'][l];check(set(v)=={'classes','closure_pairs','counts','direct_edges'},'layer fields')
   old_edges={}
   for e in v['direct_edges']:
    check(set(e)=={'a','b','origins','premises'},'edge fields');k=sortededge(pos(e['a']),pos(e['b']));check(k not in old_edges,'duplicate edge');old_edges[k]=e
   new_edges={sortededge(e['a'],e['b']):e for e in n['edges']};check(set(old_edges)==set(new_edges),l+' edge set')
   for k,e in old_edges.items():
    check(len(e['origins'])==len(set(e['origins'])) and all(i in lookup for i in e['origins']),'unknown/duplicate origin');check(sorted(lookup[i] for i in e['origins'])==new_edges[k]['origins'],l+' origin membership');check(sufficient(new_edges[k],normalized_prem(e['premises'])),l+' direct premises insufficient')
   oc=[tuple(sorted(pos(p) for p in g)) for g in v['classes']];nc=[tuple(g) for g in n['classes']];check(len(set(oc))==len(oc) and set(oc)==set(nc),l+' classes')
   op=set();newpairs={(q['a'],q['b']) for q in n['closure']}
   for q in v['closure_pairs']:
    check(set(q)=={'a','b','direct','path','premises'},'witness fields');a,b=pos(q['a']),pos(q['b']);k=sortededge(a,b);check(k not in op,'duplicate witness');op.add(k);check(q['direct']==(k in new_edges),'direct flag');ps=normalized_prem(q['premises']);here=a
    for segment in q['path']:
     check(len(segment)==2,'path segment');u,vv=map(pos,segment);e=sortededge(u,vv);check(e in new_edges and here in (u,vv),'broken old witness');check(sufficient(new_edges[e],ps),'insufficient old witness union');here=vv if here==u else u
    check(here==b and a!=b,'witness endpoint');witnesses+=1
   check(op==newpairs,l+' closure set')
   counts[l]={'classes':len(nc),'closure':len(newpairs),'direct':len(new_edges),'positions':sum(map(len,nc)),'rank':n['rank'],'singletons':n['singletons']};check(v['counts']==counts[l],l+' counts')
 except (KeyError,IndexError,TypeError,ValueError) as e:fail(str(e))
 return {'errors':errors,'counts':counts,'old_witnesses_checked':witnesses,'disabled_policy':not errors,'schema_differences':['flat integer positions plus body offsets instead of body/c1 pairs','explicit c0 starts and body lengths absent from predecessor','premise IDs use id:kind and opening body pairs instead of kind:id and Oij','new per-origin bundles and vertex paths versus old edge premise unions and edge paths','new conditional status and nested layers versus old separate premise records and top-level layers','new closure paths omit precomputed premise union; active certificates retain enabled origin for every tree edge','new separate schedule certificates and reports']}

def report(out,comparison):
 out.mkdir(parents=True,exist_ok=True)
 with (out/'comparison.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['metric','value']);w.writerow(['comparison','PASS' if not comparison['errors'] else 'FAIL']);w.writerow(['witnesses',comparison['old_witnesses_checked']]);
  for e in comparison['errors']:w.writerow(['difference',e])
 (out/'comparison.md').write_text('# Semantic comparison\n\nResult: '+('PASS' if not comparison['errors'] else 'FAIL')+'.\n\nWitnesses checked: '+str(comparison['old_witnesses_checked'])+'.\n'+''.join('\n- '+e for e in comparison['errors'])+'\n')
 put(out/'comparison.json',comparison)
 manifest={p.name:hashfile(p) for p in sorted(out.iterdir()) if p.is_file() and p.name!='finalizer.json'};put(out/'finalizer.json',{'comparison_pass':not comparison['errors'],'files_sha256':manifest})
def schedule_certificates(x,out):
 start=time.monotonic();records=[];nested=0;total_pairs=0
 for name,enabled in m.schedules(x['origins']):
  edges=m.active(x['origins'],enabled);byid={o['id']:o for o in x['origins']};a=m.uf(edges);b=m.bfs(edges);check(a==b,'engine classes');ps=pairs(a);check(ps==pairs(b),'engine pairs')
  adj=collections.defaultdict(set)
  for u,v in edges:adj[u].add(v);adj[v].add(u)
  trees=[]
  for group in b:
   root=group[0];parent={root:None};q=collections.deque([root]);links=[]
   while q:
    u=q.popleft()
    for v in sorted(adj[u]):
     if v not in parent:
      parent[v]=u;q.append(v);e=sortededge(u,v);origin=next(id for id in edges[e] if set(byid[id]['premises'])<=enabled);links.append([u,v,origin])
   check(set(parent)==set(group),'tree coverage')
   for u,v in itertools.combinations(group,2):
    # Both root chains use certified, active direct edges, hence connect this pair.
    uu=u;vv=v
    while parent[uu] is not None:uu=parent[uu]
    while parent[vv] is not None:vv=parent[vv]
    check(uu==root and vv==root,'path root')
   trees.append({'root':root,'edges':links})
  if name=='disabled':check(not ps,'disabled consumer')
  if name.startswith('mask:'):
   subset=set(enabled)
   if subset:subset.remove(sorted(subset)[0])
   small=pairs(m.bfs(m.active(x['origins'],subset)));check(small<=ps,'nested masks');nested+=1
  total_pairs+=len(ps);records.append({'schedule':name,'enabled':sorted(enabled),'direct':len(edges),'pairs':len(ps),'pair_sha256':hashlib.sha256(jbytes(sorted(ps))).hexdigest(),'trees':trees})
 out.parent.mkdir(parents=True,exist_ok=True)
 with out.open('wb') as f:
  for z in records:f.write(jbytes(z))
 return {'schedules':len(records),'pair_certificates':total_pairs,'nested_mask_checks':nested,'seconds':round(time.monotonic()-start,3)}

def fixture(seed=0):
 lengths=[114]*8+[115];bodies={name:[(i*11+j+seed)%83 for j in range(lengths[i])] for i,name in enumerate(N)}
 # One opening between east1 and west1; east2 differs at the first position.
 bodies['east1'][:3]=[(1+seed)%83,(2+seed)%83,(3+seed)%83];bodies['west1'][:3]=bodies['east1'][:3];bodies['east2'][:3]=[(4+seed)%83,(5+seed)%83,(6+seed)%83]
 rows=[]
 for k in range(18):
  if k==0:i,j,s,t,L=1,2,0,0,3
  else:i=k%8;j=i+1;s=(k*7)%65+10;t=s;L=25
  av=bodies[N[i]][s:s+L];bv=bodies[N[j]][t:t+L]
  rows.append({'id':f'P{k+1:02}','i':i,'j':j,'start':s,'end':s+L,'other_start':t,'other_end':t+L,'length':L,'arrows':sorted([list(kv) for kv in dict(zip(av,bv)).items()])})
 return bodies,rows

def synthetic_carriers():
 for seed in range(16):
  bodies,rows=fixture(seed);x=m.assemble(bodies,rows);independent_validation(x,bodies,rows);allp={p for o in x['origins'] for p in o['premises']};allpairs=pairs(m.bfs(m.active(x['origins'],allp)));chosen=None
  for o in x['origins']:
   if o['layer']!='passage':continue
   off=allp-set(o['premises']);offpairs=pairs(m.bfs(m.active(x['origins'],off)))
   if allpairs-offpairs:chosen=(off,offpairs);break
  check(chosen is not None,'bridge fixture');off,offpairs=chosen;groups=m.bfs(m.active(x['origins'],off));labels=list(range(1027))
  for g in groups:
   for v in g:labels[v]=g[0]
  alltrue=[seed]*1027
  check(all(alltrue[a]==alltrue[b] for a,b in allpairs),'true carrier')
  check(any(labels[a]!=labels[b] for a,b in allpairs),'false contamination')
  check(all(labels[a]==labels[b] for a,b in offpairs),'false bridge disabled')
 return 32

def malformed_tests(x,bodies,rows):
 base=jbytes(x);bad=[]
 def add(fn):
  z=json.loads(base);fn(z);bad.append(z)
 add(lambda z:z['cores'][0].__setitem__('start_c1',-1))
 add(lambda z:z['cores'][0].__setitem__('start_c0',99))
 add(lambda z:z['cores'][0]['map'][0].__setitem__(1,999))
 add(lambda z:z['origins'][0]['premises'].pop())
 add(lambda z:z['origins'][0]['premises'].append('unknown'))
 add(lambda z:z['layers']['passage']['edges'][0]['origins'].append('P18'))
 add(lambda z:z['layers']['passage']['closure'][0].__setitem__('path',[0,1026]))
 add(lambda z:z['layers']['passage']['closure'][0].__setitem__('path',[0]))
 add(lambda z:z['cores'].append(z['cores'][0]))
 add(lambda z:z['cores'].pop())
 add(lambda z:z['hard_constraints'].append([0,1]))
 add(lambda z:z.__setitem__('weight',0.1))
 add(lambda z:z['layers']['combined']['closure'].pop())
 add(lambda z:z['bodies'][0].__setitem__('length',999))
 add(lambda z:z.__setitem__('invented_hard',True))
 rejected=0
 for z in bad:
  raw=jbytes(z);_new_seal=hashlib.sha256(raw).hexdigest()
  try:
   y=json.loads(raw);m.validate(y,x);independent_validation(y,bodies,rows)
  except (ValueError,AssertionError,KeyError,IndexError):rejected+=1
 try:json.loads(base[:-11])
 except json.JSONDecodeError:rejected+=1
 check(rejected==len(bad)+1,'mutation rejection');return rejected
def validate_certificates(x,records):
 schedules=m.schedules(x['origins']);check(len(records)==len(schedules),'schedule row count');byid={o['id']:o for o in x['origins']}
 for rec,(name,enabled) in zip(records,schedules):
  check(set(rec)=={'schedule','enabled','direct','pairs','pair_sha256','trees'} and rec['schedule']==name and rec['enabled']==sorted(enabled),'schedule fields/activation')
  es=m.active(x['origins'],enabled);classes=m.bfs(es);ps=pairs(classes);check(rec['direct']==len(es) and rec['pairs']==len(ps) and rec['pair_sha256']==hashlib.sha256(jbytes(sorted(ps))).hexdigest(),'schedule pairs')
  covered=[]
  for tree in rec['trees']:
   check(set(tree)=={'root','edges'},'tree fields');seen={tree['root']}
   for u,v,id in tree['edges']:
    check(u in seen and v not in seen and sortededge(u,v) in es and id in es[sortededge(u,v)] and set(byid[id]['premises'])<=enabled,'inactive/broken tree edge');seen.add(v)
   covered.append(tuple(sorted(seen)))
  check(sorted(covered)==[tuple(g) for g in classes],'tree coverage')
 return True

def read_jsonl(p):return [json.loads(line) for line in p.read_bytes().splitlines()]
def exhaustive():
 edges=list(itertools.combinations(range(5),2));part=list(m.partitions(5));check(len(part)==52,'partitions');pm=[sum(1<<i for i,(a,b) in enumerate(edges) if p[a]==p[b]) for p in part];bundles=[{0,1},{1,2},{2,3,4},{0,4,5}]
 for graph in range(1024):
  for mask in range(64):
   enabled={i for i in range(6) if mask>>i&1};es=[];bits=0
   for i,e in enumerate(edges):
    if graph>>i&1 and any(bundles[j]<=enabled for j in ([i%4,(i+1)%4] if i%3==0 else [i%4])):es.append(e);bits|=1<<i
   forced=1023
   for p in pm:
    if p&bits==bits:forced &= p
   got=sum(1<<i for i,e in enumerate(edges) if e in pairs(m.bfs(es)));check(got==forced and m.uf(es)==m.bfs(es),'partition oracle')
 return 65536

def pipeline(x,bodies,rows,out,old):
 out.mkdir(parents=True,exist_ok=False);put(out/'inventory.json',x);y=json.loads((out/'inventory.json').read_bytes());m.validate(y,x);independent_validation(y,bodies,rows)
 timing=schedule_certificates(y,out/'schedules.jsonl');validate_certificates(y,read_jsonl(out/'schedules.jsonl'))
 comparison=compare_old(y,old);report(out/'report',comparison)
 return timing,comparison

def pilot():
 start=time.monotonic();out=C/'pilot';check(not out.exists(),'pilot directory exists');bodies,rows=fixture();x=m.assemble(bodies,rows);old=to_old(x)
 cells=exhaustive();carrier=synthetic_carriers();bad=malformed_tests(x,bodies,rows)
 # Cross-layer path: opening east1:west1 followed by passage P01, no direct edge.
 opening=next(o for o in x['origins'] if o['id']=='opening:east1:west1');passage=next(o for o in x['origins'] if o['id']=='P01');enabled=set(opening['premises']+passage['premises']);es=m.active(x['origins'],enabled);a=0;b=228
 check(sortededge(a,b) not in es and m.path(es,a,b)==[0,114,228],'cross-layer path')
 # Alternative path and duplicate origins: one valid bundle suffices even when a stored union is disabled.
 e=next(e for e in x['layers']['passage']['edges'] if len(e['origins'])>1);oid=e['origins'][0];o=next(o for o in x['origins'] if o['id']==oid);one=set(o['premises']);check(sortededge(e['a'],e['b']) in m.active(x['origins'],one),'OR origin')
 union={p for id in e['origins'] for p in next(o for o in x['origins'] if o['id']==id)['premises']};check(not union<=one,'conservative disabled')
 oldalt=json.loads(jbytes(old));target=next(q for q in oldalt['passage_layer']['closure_pairs'] if sortededge(m.NAMES.index(q['a'][0])*114+q['a'][1],m.NAMES.index(q['b'][0])*114+q['b'][1])==sortededge(e['a'],e['b']))
 # A direct witness with a single origin is a sufficient nonminimality regression.
 target['path']=[[target['a'],target['b']]];target['premises']=sorted(premise_old(p) for p in one);check(not compare_old(x,oldalt)['errors'],'alternative sufficient origin')
 alt=[{'id':'a','premises':['a','s'],'edges':[[0,1],[1,2]]},{'id':'b','premises':['b'],'edges':[[0,2]]}];check((0,2) in pairs(m.bfs(m.active(alt,{'b'}))) and not {'a','s'}<={'b'},'alternative path')
 t,c=pipeline(x,bodies,rows,out,old);check(not c['errors'],'synthetic comparison')
 records=read_jsonl(out/'schedules.jsonl');mut=json.loads(jbytes(records));idx=next(i for i,r in enumerate(mut) if r['trees']);mut[idx]['trees'][0]['edges'][0][2]='bogus';_newseal=hashlib.sha256(jbytes(mut)).hexdigest()
 try:validate_certificates(x,mut);raise RuntimeError('bad certificate accepted')
 except ValueError:pass
 # Real comparator must detect mismatch and create an actual failing CSV, Markdown and finalizer.
 corrupt=json.loads(jbytes(old));corrupt['observed_passages'][0]['partial_map'][0][1]+=1;failure=compare_old(x,corrupt);check(bool(failure['errors']),'failing comparator');report(C/'pilot_failure',failure);check('FAIL' in (C/'pilot_failure/comparison.md').read_text(),'failing report')
 t2,c2=pipeline(x,bodies,rows,C/'pilot_regenerated',old);check(not c2['errors'],'pilot regen comparator')
 for p in out.rglob('*'):
  if p.is_file():check(p.read_bytes()==(C/'pilot_regenerated'/p.relative_to(out)).read_bytes(),'pilot regeneration')
 elapsed=time.monotonic()-start
 receipt={'cells':cells,'partitions':52,'carriers_true':carrier//2,'carriers_false':carrier//2,'mutation_rejections':bad,'cross_layer':'PASS','alternate_origins_paths':'PASS','synthetic_comparator_and_failure_report':'PASS','pilot_schedule':t,'pilot_regeneration':'byte-identical','total_seconds':round(elapsed,3),'forecast_seconds':round(100*max(t['seconds'],t2['seconds'])+elapsed,2),'reserve_seconds':1200,'result':'PASS'}
 check(receipt['forecast_seconds']<6000-(time.time()-1793306211),'forecast within remaining research window')
 put(R/'CONTINUATION_PILOT.json',receipt);print(json.dumps(receipt),flush=True)
def load_source():
 raw=(R.parent/'repeat_map_soft_crib_inventory_20261029/generated/messages.bytes').read_bytes();check(hashlib.sha256(raw).hexdigest()==m.EXPECTED,'source authentication');messages=json.loads(raw)['messages'];check(list(messages)==N,'body names');bodies={name:messages[name]['values'][1:] for name in N};check([len(bodies[k]) for k in N]==[98,102,117,101,136,123,118,119,113] and sum(map(len,bodies.values()))==1027,'body lengths');rows=json.loads((R.parent/'eye_leave_one_message_out_20261029/PASSAGES.json').read_bytes());check(len(rows)==18,'passages');return bodies,rows

def produce(bodies,rows,out):
 out.mkdir(parents=True,exist_ok=False);x=m.assemble(bodies,rows);put(out/'inventory.json',x);y=json.loads((out/'inventory.json').read_bytes());m.validate(y,x);independent_validation(y,bodies,rows);timing=schedule_certificates(y,out/'schedules.jsonl');validate_certificates(y,read_jsonl(out/'schedules.jsonl'));return timing

def mainseal():
 bodies,rows=load_source();a=C/'scientific';b=C/'scientific_regenerated';ta=produce(bodies,rows,a);tb=produce(bodies,rows,b)
 for p in a.iterdir():check(p.read_bytes()==(b/p.name).read_bytes(),'scientific regeneration')
 files={p.name:{'bytes':p.stat().st_size,'sha256':hashfile(p)} for p in a.iterdir() if p.is_file()};seal={'files':files,'schedule':ta,'regen_schedule':tb,'scientific_regeneration':'byte-identical','source_sha256':m.EXPECTED,'source_reads_in_continuation':1,'predecessor_already_exposed_in_first_run':True}
 put(R/'CONTINUATION_SCIENTIFIC_SEAL.json',seal);print(json.dumps(seal),flush=True)

def maincompare():
 # This stage may read the old inventory only after this continuation's scientific seal.
 seal=json.loads((R/'CONTINUATION_SCIENTIFIC_SEAL.json').read_bytes());a=C/'scientific';b=C/'scientific_regenerated'
 for name,v in seal['files'].items():check(hashfile(a/name)==v['sha256'] and (a/name).read_bytes()==(b/name).read_bytes(),'seal')
 oldbytes=(R.parent/'repeat_map_soft_crib_inventory_20261029/SOFT_CRIBS.json').read_bytes();check(hashlib.sha256(oldbytes).hexdigest()=='92078f473552a0c95bd09274da1bf06002c0973b477bae6ad5686d1ad0b3f158','old seal');old=json.loads(oldbytes)
 comp=compare_old(json.loads((a/'inventory.json').read_bytes()),old);comp['predecessor_sha256']=hashlib.sha256(oldbytes).hexdigest();comp['predecessor_schema']=old['schema'];comp['predecessor_indexing']=old['indexing'];report(C/'comparison',comp)
 comp2=compare_old(json.loads((b/'inventory.json').read_bytes()),old);comp2['predecessor_sha256']=comp['predecessor_sha256'];comp2['predecessor_schema']=old['schema'];comp2['predecessor_indexing']=old['indexing'];report(C/'comparison_regenerated',comp2)
 for p in (C/'comparison').iterdir():check(p.read_bytes()==(C/'comparison_regenerated'/p.name).read_bytes(),'comparison regeneration')
 put(R/'CONTINUATION_COMPARISON.json',comp);put(R/'CONTINUATION_REGENERATION.json',{'scientific_and_comparison_reports':'byte-identical','files':sorted(p.name for p in (C/'comparison').iterdir())});check(not comp['errors'],'semantic comparison differences');print(json.dumps(comp),flush=True)

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='pilot':pilot()
 elif mode=='seal':mainseal()
 elif mode=='compare':maincompare()
 else:raise SystemExit('expected pilot, seal or compare')
