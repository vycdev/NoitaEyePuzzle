#!/Users/vycdev/eyeloop/venv/bin/python
"""Synthetic-only independent graph red-team; original discovery is shared."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import collections as C, datetime as dt, hashlib, itertools as it, json, pathlib, sys, time, subprocess, random
try: os.nice(10)
except OSError: pass
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; START=dt.datetime.fromisoformat('2026-10-30T11:14:23+00:00')
OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/disjoint_lower_tail_census_20261030')
ARMS={'582':['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'],'597':['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'],'598':['K0','LF4_TC6'],'632':['R_6_3','R_6_3_NULL']}
def save(name,x): (D/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc); elapsed=(now-START).total_seconds(); rec={'stage':stage,'utc':now.isoformat(),'elapsed':elapsed}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
 if elapsed>=9600: raise RuntimeError('delivery reserve reached')
def window(h):
 i,j,a,b,n=(h[k] for k in ('i','j','start','other_start','length'))
 return (i,j,a,b,n) if i<j else (j,i,b,a,n)
def disjoint(a,b):
 return all(not (max(a[2+a[:2].index(x)],b[2+b[:2].index(x)])<min(a[2+a[:2].index(x)]+a[4],b[2+b[:2].index(x)]+b[4])) for x in set(a[:2])&set(b[:2]))
def partition(edges):
 adjacent=[set() for _ in range(83)]
 for a,b in edges: adjacent[a].add(b);adjacent[b].add(a)
 left=set(range(83)); groups=[]
 while left:
  queue=[min(left)];left.remove(queue[0]);group=[]
  while queue:
   x=queue.pop();group.append(x)
   for y in adjacent[x]&left: left.remove(y);queue.append(y)
  groups.append(sorted(group))
 return sorted(groups)
def pack(edges):
 groups=partition(edges);return {'edges':sorted(map(list,edges)),'groups':groups,'component':max(map(len,groups))}
def index_graph(H):
 supports=C.defaultdict(set)
 for h in H:
  w=window(h)
  for edge in h['arrows']:supports[tuple(sorted(edge))].add(w)
 a=set(supports);b={e for e,ws in supports.items() if len(ws)>1};f={e for e,ws in supports.items() if any(disjoint(x,y) for x,y in it.combinations(ws,2))}
 return dict(zip('ABF',map(pack,(a,b,f))))
def pair_graph(H):
 W={}
 for h in H:W.setdefault(window(h),set()).update(tuple(sorted(e)) for e in h['arrows'])
 a=set().union(*W.values()) if W else set();b=set();f=set()
 for (u,x),(v,y) in it.combinations(W.items(),2):
  both=x&y;b.update(both)
  overlap=False
  for body in u[:2]:
   if body in v[:2]:
    i=u[2+u[:2].index(body)];j=v[2+v[:2].index(body)]
    if i<j+v[4] and j<i+u[4]:overlap=True
  if not overlap:f.update(both)
 return dict(zip('ABF',map(pack,(a,b,f))))
def h(i=0,j=1,a=0,b=0,e=(0,1)):
 return dict(i=i,j=j,start=a,other_start=b,length=10,arrows=[list(e)])
def controls():
 clock('controls_before')
 cases={'absent':([], [1,1,1]),'overlap':([h(),h(a=5,b=5)],[2,2,1]),'contact':([h(),h(a=10,b=10)],[2,2,2]),'one_shared_overlap':([h(),h(j=2,a=5)],[2,2,1]),'one_shared_contact':([h(),h(j=2,a=10)],[2,2,2]),'both_shared_one_overlap':([h(),h(a=10,b=5)],[2,2,1]),'no_shared':([h(),h(i=2,j=3)],[2,2,2]),'duplicate':([h(),h()],[2,1,1]),'reverse':([h(),h(i=1,j=0)],[2,1,1]),'loop':([h(e=(7,7))],[1,1,1])}
 got={}
 for name,(hs,exp) in cases.items():
  g=index_graph(hs);assert g==pair_graph(hs);assert [g[k]['component'] for k in 'ABF']==exp
  assert sum(len(c) for c in g['A']['groups'])==83
  renamed=[dict(x,arrows=[[(19*a+7)%83,(19*b+7)%83] for a,b in x['arrows']]) for x in hs]
  assert [index_graph(renamed)[k]['component'] for k in 'ABF']==exp
  got[name]=exp
 assert not disjoint(window(h()),window(h(a=10,b=5)))
 assert len(index_graph([h(),h()])['B']['edges'])==0
 assert len(partition(set()))==83
 carriers=json.loads((G/'carriers.json').read_text());checked={}
 for name,expected,vertices in [('hand',[4,4,1],list(range(4))),('guaranteed',[42,42,42],list(range(41,83))),('cross',[48,48,48],list(range(48)))]:
  graph=index_graph(carriers[name]['H']);assert graph==pair_graph(carriers[name]['H']);assert [graph[k]['component'] for k in 'ABF']==expected
  assert max(graph['A']['groups'],key=len)==vertices
  checked[name]={'components':expected,'A_vertices':vertices}
 lengths=[98,102,117,101,136,123,118,119,113];rng=random.Random(65298)
 S=[[rng.randrange(4,83) for _ in range(n)] for n in lengths]
 for i in (0,1):S[i][:36]=[2*i+t%2 for t in range(36)]
 src=G/'fixture_input.jsonl';out=G/'fixture_discovery.jsonl';src.write_text(json.dumps({'study':'fixture','id':'hand','trial':0,'S':S})+'\n')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'discover676.cjs'),str(src),str(out)],check=True)
 H=json.loads(out.read_text())['H'];plant=index_graph(H);assert plant==pair_graph(H) and plant['A']['component']>=4 and plant['F']['component']<=3
 save('CONTROLS.json',{'tiny':got,'physical_carriers':checked,'nine_body':{'passages':len(H),'components':[plant[k]['component'] for k in 'ABF']},'status':'PARTIAL','limitations':'Not yet exercised: consumer and explicit faulty implementations.'})
 clock('controls_checkpoint')
def load_packets(s):
 inp=json.loads((OLD/'INPUTS.json').read_text())['studies'][s]['files'];p=next(pathlib.Path(x['path']) for x in inp if x['path'].endswith('/packets.jsonl'))
 with p.open() as f:
  for line in f:
   q=json.loads(line)
   if q['id'] in ARMS[s]:yield q
def pilot():
 clock('pilot_before');design=json.loads((OLD/'DESIGN.json').read_text());times={};issues=[]
 for s,d in design.items():
  ts=d['trials'];en=[t for t in ts if t%9<3][:2];fi=[t for t in ts if t%9>=3][:2];selected=set(en+fi);t=time.monotonic();n=0
  for q in load_packets(s):
   if q['trial'] not in selected:continue
   a=index_graph(q['H']);b=pair_graph(q['H']);assert a==b;n+=1
  times[s]={'carriers':n,'seconds':time.monotonic()-t,'trials':sorted(selected)}
  assert n==4*len(ARMS[s])
 save('PILOT.json',{'status':'INCOMPLETE','graph_routes':times,'limitations':'Pilot does not exercise physical/null, discovery, floors, seed replay or consumers; no runtime authorization for full census.'})
 clock('pilot_checkpoint')
if __name__=='__main__': globals()[sys.argv[1]]()
