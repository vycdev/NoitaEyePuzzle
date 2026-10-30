import hashlib,itertools,json,math,time,datetime,subprocess,pathlib,collections,sys
from ortools.sat.python import cp_model
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3'); R=P/'results/dice_parity_lock_20261030'; O=pathlib.Path('results/dice_parity_lock_redteam_20261030'); G=O/'generated'; G.mkdir(parents=True,exist_ok=True)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(name,x): (O/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def read(f):return json.loads((R/f).read_text())
def graph(bodies):
 v=set(); e=set(); masks={}
 for s in bodies:
  for i,x in enumerate(s):v.add(x);masks[x]=masks.get(x,0)|(1<<(i%2))
  for a,b in zip(s,s[1:]):e.add(tuple(sorted((a,b))))
 return v,e,sum(x==3 for x in masks.values())
def route2(bodies):
 occ=collections.defaultdict(set); ed=collections.defaultdict(list)
 for b,s in enumerate(bodies):
  for i,x in enumerate(s):occ[x].add(i%2)
  for i in range(len(s)-1):ed[tuple(sorted(s[i:i+2]))].append((b,i))
 return set(occ),set(ed),sum(len(x)==2 for x in occ.values())
def colour(v,e,d):
 adj={x:set() for x in v-set(d)}
 for a,b in e:
  if a in adj and b in adj:adj[a].add(b);adj[b].add(a)
 c={}
 for x in adj:
  if x in c:continue
  c[x]=0;stack=[x]
  while stack:
   a=stack.pop()
   for b in adj[a]:
    if b in c:
     if c[a]==c[b]:return None
    else:c[b]=1-c[a];stack.append(b)
 return c
def check(v,e,d,c,cycles,refs=None,bodies=None):
 d=set(d); c={int(k):int(x) for k,x in c.items()}
 assert d<=v and set(c)==v-d and set(c.values())<= {0,1}
 assert all(a in d or b in d or c[a]!=c[b] for a,b in e)
 seen=set()
 for j,cy in enumerate(cycles):
  assert len(cy)%2==1 and len(set(cy))==len(cy) and set(cy)<=v and not(seen & set(cy));seen.update(cy)
  for i,a in enumerate(cy):
   b=cy[(i+1)%len(cy)];assert tuple(sorted((a,b))) in e
   if refs is not None:
    bi,t=refs[j][i];assert 0<=bi<len(bodies) and 0<=t<len(bodies[bi])-1 and tuple(sorted(bodies[bi][t:t+2]))==tuple(sorted((a,b)))
 return True
def solve(v,e,cap,known=None):
 # Independent 3-state variable; allowed tuples enforce deleted or opposite colours.
 m=cp_model.CpModel(); x={a:m.new_int_var(0,2,'x'+str(a)) for a in v};d={a:m.new_bool_var('d'+str(a)) for a in v}
 for a in v:m.add(x[a]==2).only_enforce_if(d[a]);m.add(x[a]!=2).only_enforce_if(d[a].Not())
 allowed=[(a,b) for a in range(3) for b in range(3) if a==2 or b==2 or a!=b]
 for a,b in e:
  if a==b:m.add(x[a]==2)
  else:m.add_allowed_assignments([x[a],x[b]],allowed)
 if known:
  for a in v:m.add_hint(x[a],2 if a in known[0] else known[1][a]);m.add_hint(d[a],int(a in known[0]))
 m.minimize(sum(d.values()));s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=cap;s.parameters.random_seed=699
 st=s.solve(m);name=s.status_name(st);lo=math.ceil(s.best_objective_bound-1e-6) if st in (cp_model.FEASIBLE,cp_model.OPTIMAL) else 0
 deleted=[a for a in v if s.value(d[a])] if st in (cp_model.FEASIBLE,cp_model.OPTIMAL) else None
 return name,lo,deleted

def brute(v,e):
 for n in range(len(v)+1):
  for d in itertools.combinations(sorted(v),n):
   if colour(v,e,d) is not None:return n

def expect_fail(f):
 try:f()
 except (AssertionError,KeyError,IndexError,ValueError):return
 raise AssertionError('fault accepted')
def controls():
 ngraphs=0
 for n in range(1,6):
  v=set(range(n));pairs=list(itertools.combinations(v,2))
  for bits in range(1<<len(pairs)):
   e={p for i,p in enumerate(pairs) if bits>>i&1};b=brute(v,e);st,lo,d=solve(v,e,2);assert st=='OPTIMAL' and lo==len(d)==b;ngraphs+=1
 plants=[(1,{(0,0)},1),(3,{(0,1),(1,2),(0,2)},1),(5,{(0,1),(1,2),(2,3),(3,4),(0,4)},1),(4,set(itertools.combinations(range(4),2)),2),(6,{(0,1),(1,2),(0,2),(3,4),(4,5),(3,5)},2),(4,{(0,2),(0,3),(1,2),(1,3)},0)]
 for n,e,b in plants:
  v=set(range(n));st,lo,d=solve(v,e,2);assert st=='OPTIMAL' and lo==len(d)==b
  v2={n-1-a for a in v};e2={tuple(sorted((n-1-a,n-1-b))) for a,b in e};assert brute(v2,e2)==b
 bodies=[[0,1,2],[0,3]]; v,e,u=graph(bodies);assert u==0 and (0,2) not in e
 # Actual faulty routes: concatenated seam and continued parity.
 flat=sum(bodies,[]);assert graph([flat])[1]!=e and graph([flat])[2]!=u
 tri={(0,1),(1,2),(0,2)};v={0,1,2};c={0:0,1:1};d=[2]
 check(v,tri,d,c,[[0,1,2]])
 for cy in ([[0,1]],[[0,1,0]],[[0,1,2],[0,1,2]],[[0,1,3]]):expect_fail(lambda:check(v,tri,d,c,cy))
 expect_fail(lambda:check(v,tri,d,{0:0,1:0},[[0,1,2]]))
 expect_fail(lambda:check(v,{(0,1),(1,2)},d,c,[[0,1,2]]))
 return {'simple_graphs':ngraphs,'plants':len(plants),'faults':'passed','fixture_U':u}

def pin():
 names=['notes/DICE_PARITY_LOCK_20261030.md']+['results/dice_parity_lock_20261030/'+x for x in ['PROTOCOL.json','PROTOTYPES.json','REFERENCE_JOBS.json','REFERENCE_STATUS.json','REFERENCE_TABLE.json','REFERENCE_SEAL.json','GENERATED_MANIFEST.json','EYE_RECEIPT.json','design662.py','machines523.cjs','batch662.cjs']]
 pins={}
 for n in names:
  data=(P/n).read_bytes(); old=subprocess.check_output(['git','show','e374598c:'+n],cwd=P);assert data==old,n;pins[n]={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
 man=read('GENERATED_MANIFEST.json'); entries=man if isinstance(man,list) else man['files']
 for f in ['generated/reference.jsonl','generated/reference_rows.jsonl','generated/reference_rows_refined.json']:
  path='results/dice_parity_lock_20261030/'+f;data=(P/path).read_bytes();h=hashlib.sha256(data).hexdigest();item=next(x for x in entries if x['path']==path);assert h==item['sha256'] and len(data)==item['bytes'];pins[path]={'sha256':h,'bytes':len(data)}
 return pins

def prototypes():
 ps=read('PROTOTYPES.json')['prototypes']; result=[]
 for k in ps:
  if k['id'] not in ('DICE24','HARP83'):continue
  for j,g in enumerate(k['voices']):
   kind=g['kind'];els=g['elements'];sign=lambda p:sum(p[a]>p[b] for a in range(4) for b in range(a+1,4))%2
   if kind=='S4':
    assert all(sign(els[x])==0 for x in g['readers']);assert all(sign(els[row[j]])==1 for row in k['steps'])
    assert all(sign(els[g['mul'][a][b]])==sign(els[a])^sign(els[b]) for a in range(24) for b in range(24))
   if kind=='D16':
    assert all(els[x][0]==0 for x in g['readers']);assert all(els[row[j]][0]==1 for row in k['steps']);assert all(els[g['mul'][a][b]][0]==(els[a][0]^els[b][0]) for a in range(32) for b in range(32))
  result.append([k['id'],k['A'],k['replica']])
 assert len(result)==16;return result

def physical(q):
 k=q['key'];out=[]
 if q['id'] in ('DICE24','HARP83'):
  for body in q['pt']:
   s=k['initial'][:];z=[]
   for a in body:
    j=k['route'][a];g=k['voices'][j];z.append(k['D'][g['offset']+g['mul'][s[j]][k['read'][a]]]);s=[g['mul'][s[j]][k['steps'][a][j]] for j,g in enumerate(k['voices'])]
   out.append(z)
 elif q['id']=='R_BATCH_SUM':
  for body in q['pt']:
   z=[];phase=0;qv=0;batch=[]
   for a in body:
    z.append(k['L'][2*((a+qv)%k['m'])+phase%2]);batch.append(a)
    if phase==3:qv=(qv+sum(batch))%k['m'];batch=[]
    phase=(phase+1)%4
   out.append(z)
 else:return False
 assert out==q['S'];return True

def main():
 start=time.monotonic();dump('PINS.json',pin());dump('PROTOTYPE_CHECK.json',prototypes());dump('CONTROLS.json',controls());print('controls',now(),time.monotonic()-start,flush=True)
 packets=[json.loads(x) for x in (R/'generated/reference.jsonl').open()];rows=read('generated/reference_rows_refined.json');initial=[json.loads(x) for x in (R/'generated/reference_rows.jsonl').open()];jobs=read('REFERENCE_JOBS.json');assert len(packets)==len(rows)==len(initial)==len(jobs)==640
 by={(r['id'],r['trial']):r for r in rows};assert len(by)==640 and {(x['id'],x['trial']) for x in packets}==set(by)=={(x['id'],x['trial']) for x in jobs};assert sum(r['lower']==r['upper'] for r in rows)==278
 blocks=collections.defaultdict(list)
 for q in packets:blocks[q['block']].append(q)
 assert len(blocks)==64 and all(len(x)==10 and len({q['id'] for q in x})==10 for x in blocks.values())
 result=[];graphs={}
 for q in packets:
  key=(q['id'],q['trial']);r=by[key];v,e,u=graph(q['S']);assert (v,e,u)==route2(q['S']);assert (u,len(v),len(e))==(r['U'],r['vertices'],r['edges']);check(v,e,r['deleted'],r['colouring'],r['packing'],r['packing_references'],q['S']);assert len(r['packing'])==r['packing_lower']<=r['lower']<=r['upper']==len(r['deleted']);assert r['exact']==(r['lower']==r['upper']);graphs[key]=(v,e);result.append({'id':q['id'],'trial':q['trial'],'block':q['block'],'language':q['language'],'replica':q['replica'],'U':u,'old_lower':r['lower'],'old_upper':r['upper'],'lower':r['lower'],'upper':r['upper'],'packing_lower':r['packing_lower'],'deleted':r['deleted'],'colouring':r['colouring'],'attempts':[]})
 print('census checked',now(),time.monotonic()-start,flush=True);dump('CHECKPOINT_CENSUS.json',{'utc':now(),'groups':640,'blocks':64,'old_exact':278})
 # 16 distinct blocks covering languages and all rotations, replay locked arms.
 chosen=[blocks[i] for i in sorted(blocks) if i<8 or 32<=i<40];n=0
 for block in chosen:
  for q in block:n+=physical(q)
 assert n==48
 # Reset counterexample: same coordinate read at t=0 from states of opposite sign.
 assert graph([[0],[0]])[2]==0 and graph([[0],[1,0]])[2]==1
 dump('PHYSICAL.json',{'blocks':len(chosen),'locked_packets':n,'different_reset_counterexample':'one same coordinate at opposite body-position parity','utc':now()})
 # Pilot includes 16 graphs spread across arms and languages. It counts towards 2700 s solver allowance.
 index={(r['id'],r['trial']):r for r in result}; ordered=sorted([r for r in result if r['old_lower']<r['old_upper']],key=lambda r:(r['id'],r['trial']))
 pilot=[];arms=sorted(set(q['id'] for q in packets))
 for arm in arms:
  for lang in ('en','fi'):
   r=next(x for x in result if x['id']==arm and x['language']==lang);pilot.append(r)
 opt_start=time.monotonic()
 def attempt(r,cap):
  v,e=graphs[r['id'],r['trial']];known=(set(r['deleted']),{int(k):x for k,x in r['colouring'].items()});st,lo,d=solve(v,e,cap,known);lb=max(r['lower'],lo);ub=min(r['upper'],len(d) if d is not None else r['upper']);assert lb<=ub,(r['id'],r['trial'],lb,ub)
  if d is not None and len(d)<r['upper']:r['deleted']=d;r['colouring']=colour(v,e,d)
  r['lower']=lb;r['upper']=ub;r['attempts'].append({'status':st,'solver_lower':lo,'candidate_upper':len(d) if d is not None else None,'cap':cap})
 for r in pilot:attempt(r,0.2)
 elapsed=time.monotonic()-start;forecast=2*(2700+max(60,elapsed))+1200;assert forecast<10800-elapsed,('INCOMPLETE_RUNTIME',forecast,10800-elapsed)
 dump('PILOT.json',{'graphs':len(pilot),'arms':arms,'languages':['en','fi'],'elapsed':time.monotonic()-opt_start,'forecast_seconds':forecast,'remaining_hard_seconds':10800-elapsed,'schedule':'old bounded graphs 5s in arm/trial order; unresolved 30s in same order until 2700s total including pilot','utc':now()})
 for cap in (5,30):
  for r in ordered:
   remaining=2700-(time.monotonic()-opt_start)
   if remaining<=0:break
   if cap==30 and r['lower']==r['upper']:continue
   attempt(r,min(cap,remaining))
   if len(r['attempts'])%1==0:
    (G/'progress.json').write_text(json.dumps({'utc':now(),'arm':r['id'],'trial':r['trial'],'cap':cap,'spent':time.monotonic()-opt_start}))
   if time.monotonic()-start>9500:break
 dump('ROWS.json',result);dump('STAGE.json',{'utc':now(),'elapsed':time.monotonic()-start,'optimization_seconds':time.monotonic()-opt_start,'attempted_5':sum(any(a['cap']==5 for a in r['attempts']) for r in ordered),'attempted_30':sum(any(a['cap']>5 for a in r['attempts']) for r in ordered)})
if __name__=='__main__':main()
