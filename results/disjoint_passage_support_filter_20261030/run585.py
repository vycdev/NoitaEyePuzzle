import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,sys,pathlib,collections,itertools,statistics,datetime,subprocess,hashlib,time
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; START=datetime.datetime.fromisoformat('2026-10-30T07:57:11+00:00')
sys.dont_write_bytecode=True
sys.path.insert(0,str(D))
from second523 import verify

def save(n,x): (D/n).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc); t=(now-START).total_seconds(); assert t<10680
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':now.isoformat(),'charged_seconds':t})+'\n')
 return t

def key(h):
 i,j=h['i'],h['j'];a,b=h['start'],h['other_start']; l=h['length']
 return (i,j,a,b,l) if i<j else (j,i,b,a,l)
def compatible(a,b):
 da={a[0]:(a[2],a[2]+a[4]),a[1]:(a[3],a[3]+a[4])};db={b[0]:(b[2],b[2]+b[4]),b[1]:(b[3],b[3]+b[4])}
 return all(da[x][1]<=db[x][0] or db[x][1]<=da[x][0] for x in da.keys()&db.keys())
def components(edges,n=83):
 parent=list(range(n))
 def root(x):
  while parent[x]!=x:x=parent[x]
  return x
 for x,y in edges:
  a,b=root(x),root(y);parent[a]=b
 c=collections.Counter(root(i) for i in range(n));return max(c.values())
def calc(H,details=None,blocks=None):
 sup=collections.defaultdict(set); guarantees=set();loc=set()
 for idx,h in enumerate(H):
  w=key(h)
  for x,y in h['arrows']:sup[tuple(sorted((x,y)))].add(w)
  if details:
   for v in details[idx]['edges']:
    e=tuple(sorted((v['x'],v['y'])))
    if v['guaranteed']:guarantees.add(e)
    if v['equal_input_witness']:loc.add(e)
 sets={'A':set(sup),'B':{e for e,s in sup.items() if len(s)>=2},'F_DISJOINT':{e for e,s in sup.items() if any(compatible(a,b) for a,b in itertools.combinations(sorted(s),2))},'F_MULTIPAIR':{e for e,s in sup.items() if len({w[:2] for w in s})>=2}}
 out={}
 for k,es in sets.items():
  cross={e for e in es if blocks and blocks[e[0]]!=blocks[e[1]]}
  out[k]={'component':components(es),'edges':len(es),'cross':len(cross),'guaranteed':len(es&guarantees),'local_equal':len(es&loc)}
 return out,{'edges':[{'edge':list(e),'windows':[list(w) for w in sorted(s)],'guaranteed':e in guarantees,'local_equal':e in loc,'cross':bool(blocks and blocks[e[0]]!=blocks[e[1]]),'retained':[k for k,v in sets.items() if e in v]} for e,s in sorted(sup.items())]}
def oracle(H):
 # Literal per-edge incidence scan and independent BFS, deliberately quadratic.
 ws={key(h) for h in H}; edges={tuple(sorted(e)) for h in H for e in h['arrows']}; result={}
 for typ in ('A','B','F_DISJOINT','F_MULTIPAIR'):
  selected=[]
  for e in edges:
   ss={key(h) for h in H if e in {tuple(sorted(x)) for x in h['arrows']}}
   pairs=list(itertools.combinations(ss,2))
   if typ=='A' or typ=='B' and len(ss)>1 or typ=='F_DISJOINT' and any(compatible(a,b) for a,b in pairs) or typ=='F_MULTIPAIR' and any(a[:2]!=b[:2] for a,b in pairs):selected.append(e)
  adj=[set() for _ in range(83)]
  for x,y in selected:adj[x].add(y);adj[y].add(x)
  unseen=set(range(83));sizes=[]
  while unseen:
   stack=[unseen.pop()]; size=0
   while stack:
    x=stack.pop();size+=1
    for y in adj[x]&unseen:unseen.remove(y);stack.append(y)
   sizes.append(size)
  result[typ]=(len(selected),max(sizes))
 return result

def blocks(k):
 b=[0]*83
 if k['id']!='K0':
  for i,g in enumerate(k['voices']):
   for x in range(g['n']):b[k['D'][g['offset']+x]]=i
 return b

def rank(d):
 v=[x for x in d if x];w=[2*sum(abs(y)<abs(x) for y in v)+sum(abs(y)==abs(x) for y in v)+1 for x in v];obs=sum(a if x>0 else -a for a,x in zip(w,v)); dp={0:1}
 for a in w:
  nd=collections.Counter()
  for s,c in dp.items():nd[s+a]+=c;nd[s-a]+=c
  dp=nd
 n=sum(c for s,c in dp.items() if s>=obs);return {'differences':d,'numerator':n,'denominator':2**len(v),'p':n/2**len(v)}
def gate(rows):
 out={}
 for f in ('F_DISJOINT','F_MULTIPAIR'):
  x=[r[f]['component'] for r in rows if r['id']=='DICE24'];y=[r[f]['component'] for r in rows if r['id']=='K0'];z=rank([b-a for a,b in zip(x,y)]);sep=max(x)<min(y);out[f]={'dice':x,'k0':y,'strict':sep,'rank':z,'pass':sep or z['p']<=.01}
 chosen=next((f for f in out if out[f]['pass']),None);return {'status':'PASS' if chosen else 'NOT_SEPARABLE','selected':chosen,'filters':out}
def classify(ok,pilot,main):return 'FAILED_CONTROL' if not ok else 'NOT_SEPARABLE' if not pilot else 'MISSING_MAIN' if main is None else 'FILTER_SEPARATES' if main<=.01 else 'FILTER_NOT_CONFIRMED'
def controls():
 clock('controls_before')
 def h(i,j,a,b,l=10):return dict(i=i,j=j,start=a,other_start=b,length=l,arrows=[[0,1]])
 cases={'overlap':[h(0,1,0,0),h(0,1,5,5)],'nonoverlap':[h(0,1,0,0),h(0,1,10,10)],'multipair_overlap':[h(0,1,0,0),h(0,2,5,0)],'disjoint_pairs':[h(0,1,0,0),h(2,3,0,0)],'duplicate_reverse':[h(0,1,0,0),h(1,0,0,0)]}
 expected={'overlap':(0,0),'nonoverlap':(1,0),'multipair_overlap':(0,1),'disjoint_pairs':(1,1),'duplicate_reverse':(0,0)};out={}
 for name,H in cases.items():
  z,_=calc(H);o=oracle(H);assert all((z[k]['edges'],z[k]['component'])==o[k] for k in o);assert tuple(z[k]['edges'] for k in ('F_DISJOINT','F_MULTIPAIR'))==expected[name];out[name]=z
 assert components([(0,1)],83)==components([(0,1)],84)==2
 assert [classify(*x) for x in [(True,True,.001),(True,False,None),(False,True,.001),(True,True,None)]]==['FILTER_SEPARATES','NOT_SEPARABLE','FAILED_CONTROL','MISSING_MAIN']
 # exact 546 detector-generated fixtures and A/B declarations
 p=G/'fixtures.json';subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'controls546.cjs'),str(p)],check=True)
 fixture=json.loads(p.read_text());assert (fixture['hand_packet']['graph']['a'],fixture['hand_packet']['graph']['b'])==(4,4)
 # controls546 stores the packet, regenerate H using detector through a local exporter.
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'fixtures585.cjs'),str(G/'fixture_windows.json')],check=True)
 fs=json.loads((G/'fixture_windows.json').read_text()); fresults={}
 for name,v in fs.items():
  z,_=calc(v['H']); o=oracle(v['H']);assert all((z[k]['edges'],z[k]['component'])==o[k] for k in o)
  assert (z['A']['component'],z['B']['component'])==tuple(v['expected_ab'])
  H2=[dict(h,arrows=[[(7*x+3)%83,(7*y+3)%83] for x,y in h['arrows']]) for h in v['H']]; zz,_=calc(H2);assert all(z[k]==zz[k] for k in z)
  fresults[name]=z
 save('CONTROLS.json',{'status':'PASS','incidence':out,'frozen_546':fresults,'literal_oracle_and_BFS':'PASS','isolate':'PASS','relabel':'PASS','branches':['FILTER_SEPARATES','NOT_SEPARABLE','FAILED_CONTROL','MISSING_MAIN']});clock('controls_checkpoint')

def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  j=0 if base%9<3 else 1
  if len(a[j])<n//2:a[j].append(base)
  base+=1
 return [t for pair in zip(*a) for t in pair]
def generate(stage,base,n,output=None):
 clock(stage+'_before'); dest=G/(output or stage);dest.mkdir(exist_ok=False)
 jobs=[{'id':a,'trial':t,'stage':stage} for t in balanced(base,n) for a in ('DICE24','K0')];(dest/'jobs.json').write_text(json.dumps(jobs))
 env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker585.cjs'),str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(START.timestamp()+10400)],cwd=ROOT,env=env,check=True)
 clock(stage+'_generated');return dest

def process(dest,slow=False):
 qs=[json.loads(x) for x in (dest/'packets.jsonl').read_text().splitlines()]; scores=[json.loads(x) for x in (dest/'packets.jsonl.scores.jsonl').read_text().splitlines()];rows=[];provs=[];chars=0
 for q,old in zip(qs,scores):
  chars+=verify(q);z,p=calc(q['H'],q['details'],blocks(q['key']))
  assert z['A']['component']==old['a'] and z['B']['component']==old['b'] and z['A']['cross']==old['c'] and z['B']['cross']==old['c_multi']
  if slow:
   o=oracle(q['H']);assert all((z[k]['edges'],z[k]['component'])==o[k] for k in o)
  rows.append(dict(id=q['id'],trial=q['trial'],language=q['language'],book=q['book'],**z));provs.append(p)
 (dest/'rows.json').write_text(json.dumps(rows,sort_keys=True));(dest/'provenance.json').write_text(json.dumps(provs,sort_keys=True));return rows,chars
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='controls':controls()
 elif mode=='pilot':
  t=time.monotonic();dest=generate('pilot',585000000,8);rows,chars=process(dest,True);g=gate(rows);g['physical_verified_characters']=chars;g['elapsed_seconds']=time.monotonic()-t;g['twice_main_forecast_seconds']=g['elapsed_seconds']*8
  if g['status']=='PASS' and g['twice_main_forecast_seconds']>5400:g['status']='BUDGET_STOP'
  save('PILOT_GATE.json',g);save('PILOT_ROWS.json',rows);clock('pilot_checkpoint')
 elif mode=='main':
  g=json.loads((D/'PILOT_GATE.json').read_text());assert g['status']=='PASS';dest=generate('main',585100000,32);rows,chars=process(dest,True);save('MAIN_ROWS.json',rows);save('MAIN_RESULT.json',{'selected':g['selected'],'rank':rank([b[g['selected']]['component']-a[g['selected']]['component'] for a,b in zip(rows[::2],rows[1::2])]),'physical_verified_characters':chars});clock('main_checkpoint')
 elif mode=='replay':
  name=sys.argv[2];base=585000000 if name=='pilot' else 585100000;n=8 if name=='pilot' else 32;old=G/name;dest=generate(name,base,n,'replay_'+name);r,c=process(dest,True)
  for f in ('jobs.json','packets.jsonl','packets.jsonl.scores.jsonl','rows.json','provenance.json'):assert (old/f).read_bytes()==(dest/f).read_bytes(),f
  save('REPLAY.json',{'status':'PASS','stage':name,'carriers':len(r),'physical_characters':c,'packet_graph_score_provenance_byte_equal':True,'slow_oracle_all':True});clock('replay_checkpoint')
