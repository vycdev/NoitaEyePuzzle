import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS']: os.environ[k]='1'
import json, pathlib, hashlib, collections, itertools, statistics, time, math, random
import numpy as np
from scipy.stats import rankdata
from second685 import verify
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon34_20261030'); P=SRC/'generated/pilot'
L=[98,102,117,101,136,123,118,119,113]; OFF=[sum(L[:i]) for i in range(9)]
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
ROLES=['K0','PORTAL41','LATIN_SAFE','R_6_3','K0_INDEPENDENT','K0_NULL','PORTAL41_NULL','LATIN_SAFE_NULL']
def save(name,obj): (D/name).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def readlines(p):
 with p.open() as f:
  for s in f: yield json.loads(s)
def pin(p):
 b=p.read_bytes(); return dict(path=str(p),size=len(b),sha256=hashlib.sha256(b).hexdigest())
def edges(H):
 for h in H:
  for t in range(h['length']): yield OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t
def uf(es,n=1027):
 parent=list(range(n)); sz=[1]*n
 def root(x):
  while x!=parent[x]: x=parent[x]
  return x
 for a,b in es:
  a=root(a);b=root(b)
  if a!=b: parent[b]=a;sz[a]+=sz[b]
 sizes=[sz[i] for i in range(n) if parent[i]==i and sz[i]>1];return (sum(sizes),len(sizes),sum(x-1 for x in sizes))
def bfs(es,n=1027):
 adj=collections.defaultdict(set)
 for a,b in es: adj[a].add(b);adj[b].add(a)
 seen=set();sizes=[]
 for a in adj:
  if a in seen: continue
  stack=[a];seen.add(a);count=0
  while stack:
   x=stack.pop();count+=1
   for y in adj[x]-seen:seen.add(y);stack.append(y)
  if count>1:sizes.append(count)
 return sum(sizes),len(sizes),sum(x-1 for x in sizes)
def lags(S):
 hits=[0]*64;ops=[0]*64
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j];n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]:d+=1
  if d==0 or d==n:continue
  for lag in range(1,min(64,n-d-1)+1):
   ops[lag-1]+=1;hits[lag-1]+=int(a[d+lag]==b[d+lag])
 return hits,ops
def lags2(S):
 matches=[[] for _ in range(64)]
 for i in range(len(S)):
  for j in range(i):
   a,b=S[i],S[j];n=min(len(a),len(b));d=next((k for k in range(n) if a[k]!=b[k]),n)
   if 0<d<n:
    for p in range(d+1,min(n,d+65)):matches[p-d-1].append(a[p]==b[p])
 return [sum(x) for x in matches],[len(x) for x in matches]
def metrics(values,k):
 n=len(values);c=collections.Counter(values);assert all(0<=x<k for x in c)
 return dict(x2=sum((c.get(i,0)-n/k)**2/(n/k) for i in range(k)),collision=sum(v*(v-1) for v in c.values())/(n*(n-1)),distinct=len(c),flatness=sum(v*v for v in c.values()))
def calc(p,source):
 H=p['H'];g=uf(edges(H));assert g==bfs(edges(H));hits,op=lags(p['S']);assert (hits,op)==lags2(p['S'])
 om=metrics(sum(p['S'],[]),83);sm=metrics(sum(source,[]),27 if p['language']=='en' else 30)
 return dict(id=p['id'],trial=p['trial'],language=p['language'],book=p['book']['id'],R=g[0],J=g[1],M=g[2],S2=sum(hits[:32]),P=len(H),extras=sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE for h in H),passage_support=sum(h['length'] for h in H),max_length=max((h['length'] for h in H),default=0),output_x2=om['x2'],output_collision=om['collision'],output_distinct=om['distinct'],output_flatness=om['flatness'],source_x2=sm['x2'],source_collision=sm['collision'],source_distinct=sm['distinct'],source_flatness=sm['flatness'],lag_counts=hits,opportunities=op)
def corr(a,b):
 if len(a)<2:return None
 x=rankdata(a,method='average');y=rankdata(b,method='average');x=x-x.mean();y=y-y.mean();d=np.sqrt(np.dot(x,x)*np.dot(y,y));return float(np.dot(x,y)/d) if d else None
def strat(rows,metric,groups):
 xx=[];yy=[];undef=0
 for key,gs in itertools.groupby(sorted(rows,key=lambda r:tuple(r[g] for g in groups)),key=lambda r:tuple(r[g] for g in groups)):
  v=[r for r in gs if r.get(metric) is not None and r.get('J') is not None]
  if len(v)<2:undef+=1;continue
  x=rankdata([r['J'] for r in v]);y=rankdata([r[metric] for r in v]);xx.extend(x-x.mean());yy.extend(y-y.mean());undef+=int(len(set(x))==1 or len(set(y))==1)
 if not xx:return None,undef
 x=np.array(xx);y=np.array(yy);d=np.sqrt(x@x*(y@y));return (float(x@y/d) if d else None),undef
def clock(stage):
 now=time.time(); remaining=10800-(now-1793364399)
 print(stage,time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"remaining",remaining,flush=True)
 assert remaining>1200
 return remaining

def fixture():
 rows=[]
 for role in ROLES:
  n=64 if role.endswith('_NULL') else 256
  for i in range(n): rows.append(dict(id=role,language='en' if i%2==0 else 'fi',J=i//2,x=i//2,book=i%9))
 for role in ROLES:
  v=[r for r in rows if r['id']==role];assert abs(strat(v,'x',['language'])[0]-1)<1e-12
 # In every language each role has 32 or 128 observations, divisible by four.
 for r in rows:
  a=r['J']%4;r['J']=r['J']%4+100*ROLES.index(r['id']);r['x']=[2,4,1,3][a]+100*ROLES.index(r['id'])
 val,_=strat(rows,'x',['id','language']);assert abs(val)<1e-12
 pooled=corr([r['J'] for r in rows],[r['x'] for r in rows]);assert pooled>.9
 save('FIXTURES.json',dict(allocation={role:sum(r['id']==role for r in rows) for role in ROLES},within_arm_planted_rho=1,arm_mean_only_pooled=pooled,arm_language_centered=val,oracle='Literal four-rank permutation 1,2,3,4 versus 2,4,1,3 has zero centered dot product; equal ranks give one.'))
def controls():
 for es,want in [([], (0,0,0)), ([(0,1),(2,3)],(4,2,2)), ([(0,1),(1,2)],(3,1,2)), ([(0,1),(1,2),(0,1)],(3,1,2))]:assert uf(es,4)==bfs(es,4)==want
 assert corr([1,1],[1,2]) is None and abs(corr([1,2,2],[1,2,2])-1)<1e-12 and abs(corr([1,2,3],[3,2,1])+1)<1e-12
 S=[[1,2,3,4,5],[1,9,3,8],[0,2,3]];h,o=lags(S);assert h[:3]==[1,0,0] and o[:3]==[1,1,0] and (h,o)==lags2(S)
 # Actual faulty consumers must differ on targeted fixtures.
 assert sum([2,4])/2 != sum([2,4])/3 # denominator
 assert corr([1,2,101,102],[2,1,102,101])!=strat([dict(id='a',J=1,x=2),dict(id='a',J=2,x=1),dict(id='b',J=101,x=102),dict(id='b',J=102,x=101)],'x',['id'])[0]
 mapping={(1,'A'):3};assert mapping.get(('A',1)) is None
 assert (0 if corr([1,1],[1,2]) is None else 1)!=corr([1,1],[1,2])
 save('CONTROLS.json',dict(graph='pass',fork_unequal='pass',tied_constant_ranks='pass',faults=['denominator','pooling','tuple_key_swap','constant_to_zero'],limitations='Fault expressions rather than full serialized faulty report consumers; no claimed complete consumer mutation test.'))
def authenticate():
 manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text()); wanted=['generated/pilot/jobs.json','generated/pilot/packets.jsonl','generated/pilot/rows.jsonl']
 for e in manifest['files']:
  if any(e['path'].endswith(x) for x in wanted) or '/generated/public/' in e['path']:
   p=SRC.parent.parent / e['path'];q=pin(p);assert q['size']==e['bytes'] and q['sha256']==e['sha256'];
 pins=[pin(SRC/x) for x in ['THEORY.md','PROTOCOL.json','REPRODUCE.md','GENERATED_MANIFEST.json','PILOT_TABLES.md','PILOT_EXTENDED.md','INPUTS.json','worker685.cjs','reference685.cjs']]+[pin(P/x) for x in ['jobs.json','packets.jsonl','rows.jsonl']]
 save('INPUT_PINS.json',pins)
def nullcheck(p,parent):
 perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
 for i,(s,t) in enumerate(zip(p['S'],parent['S'])):
  def lcp(a,b):return next((x for x in range(min(len(a),len(b))) if a[x]!=b[x]),min(len(a),len(b)))
  opening=max(lcp(t,v) for j,v in enumerate(parent['S']) if i!=j)
  assert collections.Counter(s)==collections.Counter(t) and s[:opening+1]==t[:opening+1] and all(a!=b for a,b in zip(s,s[1:]))
 for h in parent['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert p['S'][i][start:start+h['length']]==[perm[x] for x in parent['S'][i][start:start+h['length']]]
def discovery(S):
 cuts=[]
 for i,a in enumerate(S):
  cuts.append(max([0]+[next((k for k in range(min(len(a),len(b))) if a[k]!=b[k]),min(len(a),len(b))) for b in S[:i]]))
 out=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j]
  for delta in range(1-len(a),len(b)):
   lo=max(cuts[i],cuts[j]-delta,0,-delta);hi=min(len(a),len(b)-delta);last=-1
   if hi-lo<24:continue
   for start in range(lo,hi):
    f={};rev={};end=start;eq=0
    while end<hi:
     x,y=a[end],b[end+delta]
     if (x in f and f[x]!=y) or (y in rev and rev[y]!=x):break
     f[x]=y;rev[y]=x;eq+=x==y;end+=1
    length=end-start
    if end!=last and length>=24 and 4*eq<=length and length-len(f)>=3:
     out.append(dict(i=i,j=j,start=start,end=end,other_start=start+delta,other_end=end+delta,offset=delta,length=length,strength=length-len(f),distinct=len(f),literal_equalities=eq,arrows=[list(x) for x in sorted(f.items())]))
    last=end
 return out
METRICS=['S2','P','extras','passage_support','max_length','source_x2','source_collision','source_distinct','output_x2','output_collision','output_distinct']
def quant(v):
 if not v:return None
 return [float(x) for x in np.quantile(v,[0,.25,.5,.75,1])]
def report(rows):
 result={};by=collections.defaultdict(list)
 for r in rows:by[r['id']].append(r)
 for role in ROLES:
  rs=by[role];ass={}
  for m in METRICS:
   v=[r for r in rs if r.get(m) is not None];val,u=strat(v,m,['language']);ass[m]=dict(pooled=corr([r['J'] for r in v],[r[m] for r in v]),language_rank_centered=val,undefined_language_strata=u,missing=len(rs)-len(v),constant_J=len(set(r['J'] for r in v))<2,constant_metric=len(set(r[m] for r in v))<2)
  dist={s:{m:quant([r[m] for r in rs if s=='all' or r['language']==s]) for m in ['J','S2','P','extras','source_x2','source_collision','source_distinct','output_x2','output_collision','output_distinct']} for s in ['all','en','fi']}
  bins={}
  for metric,intervals in [('S2',[(0,44),(45,95),(96,999999)]),('P',[(0,2),(3,17),(18,999999)])]:
   bins[metric]=[dict(range=[lo,hi if hi<999999 else None],n=len(v),J=quant([r['J'] for r in v])) for lo,hi in intervals for v in [[r for r in rs if lo<=r[metric]<=hi]]]
  result[role]=dict(n=len(rs),books=dict(collections.Counter(str(r['book']) for r in rs)),languages=dict(collections.Counter(r['language'] for r in rs)),distributions=dist,associations=ass,bins=bins)
 original=[r for r in rows if r['id'] in ROLES[:4]]
 result['pooled_primary']={m:dict(pooled=corr([r['J'] for r in original],[r[m] for r in original]),arm_language_rank_centered=strat(original,m,['id','language'])[0]) for m in METRICS}
 # fixed whole-block paired bootstrap; all arms resampled using the same index per stratum.
 lookup={(r['id'],r['trial']):r for r in rows};trials=sorted({r['trial'] for r in by['K0']});groups=collections.defaultdict(list)
 for t in trials:groups[(lookup['K0',t]['language'],lookup['K0',t]['book'])].append(t)
 rng=np.random.default_rng(70820261030);draws=[[int(x) for ts in groups.values() for x in rng.choice(ts,size=len(ts),replace=True)] for _ in range(2000)]
 paired={}
 for a,b in [(x,'K0') for x in ROLES[1:5]]+[(x,x+'_NULL') for x in ['K0','PORTAL41','LATIN_SAFE']]:
  valid={t for t in trials if (a,t) in lookup and (b,t) in lookup};diff={t:lookup[a,t]['J']-lookup[b,t]['J'] for t in valid}
  # null subset gets its own fixed strata, preserving all associated null roles together.
  if len(valid)<len(trials):
   ng=[list(set(ts)&valid) for ts in groups.values()];ng=[sorted(x) for x in ng if x]; nr=np.random.default_rng(70820261031);samples=[[int(x) for ts in ng for x in nr.choice(ts,size=len(ts),replace=True)] for _ in range(2000)]
  else:samples=draws
  boot=[float(np.mean([diff[t] for t in draw])) for draw in samples]
  paired[a+' - '+b]=dict(n=len(valid),mean=float(np.mean(list(diff.values()))),median=float(np.median(list(diff.values()))),mean_bootstrap95=[float(x) for x in np.quantile(boot,[.025,.975])])
 result['paired']=paired;result['R_6_3_NULL']='NOT_GENERATED';return result

def main():
 start=time.monotonic();clock("controls_before");controls();fixture();authenticate();clock("authentication_checkpoint");ps=list(readlines(P/'packets.jsonl'));jobs=json.loads((P/'jobs.json').read_text());by={(p['id'],p['trial']):p for p in ps};assert len(by)==len(ps)==1472
 trials=list(dict.fromkeys(q['trial'] for q in jobs));assert len(trials)==256
 assert collections.Counter(p['id'] for p in ps)=={**{x:256 for x in ROLES[:5]},**{x:64 for x in ROLES[5:]}}
 for t in trials:
  group=[by[x,t] for x in ROLES[:5]];source=group[0]['pt'];assert all(p['pt']==source and p['source_hash']==group[0]['source_hash'] and p['book']==group[0]['book'] and p['language']==group[0]['language'] for p in group)
  assert group[0]['key_hash']!=group[4]['key_hash'];assert all(p['key']['deck']==group[0]['key']['deck'] for p in group[:4]);assert group[4]['key']['deck']!=group[0]['key']['deck']
  for p in group:
   digest=hashlib.sha256(json.dumps(p['pt'],separators=(',',':')).encode()).hexdigest();assert digest==p['source_hash']
   digest=hashlib.sha256(json.dumps(p['key'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest();assert digest==p['key_hash']
   if (p['id']+'_NULL',t) in by:
    n=by[p['id']+'_NULL',t];assert n['parent_id']==p['id'] and n['source_hash']==p['source_hash'];nullcheck(n,p)
 save('AUTHENTICATION.json',dict(carriers=len(ps),blocks=len(trials),roles=dict(collections.Counter(p['id'] for p in ps)),source_equality_and_key_hashes=True,independent_key_distinct=True,null_constraints=True,books=dict(collections.Counter(str(by['K0',t]['book']['id']) for t in trials)),jobs=len(jobs),elapsed=time.monotonic()-start))
 clock('pilot_before');sample=trials[:18];t0=time.monotonic();pilot=[]
 for t in sample:
  print('pilot_block',t,flush=True)
  for role in ROLES:
   p=by[role,t];r=calc(p,by['K0',t]['pt']);assert discovery(p['S'])==p['H'];
   if not p['control']:verify(p)
   pilot.append(r)
 report(pilot);pilot_elapsed=time.monotonic()-t0;remaining=clock('pilot_checkpoint');forecast=pilot_elapsed*2+3000;save('PILOT.json',dict(trials=sample,packets=len(pilot),elapsed=pilot_elapsed,forecast_seconds=forecast,twice_forecast_plus_reserve=2*forecast+1200,remaining=remaining));assert 2*forecast+1200<remaining
 clock('census_before');t0=time.monotonic();rs=[];physical=0
 for p in ps:
  rs.append(calc(p,by['K0',p['trial']]['pt']))
  if not p['control']:physical+=verify(p)
 with (G/'own_rows.jsonl').open('w') as f:
  for r in rs:f.write(json.dumps(r,sort_keys=True)+'\n')
 save('CENSUS_CHECKPOINT.json',dict(rows=len(rs),physical_characters=physical,elapsed=time.monotonic()-t0));clock('census_checkpoint')
 old={(r['id'],r['trial']):r for r in readlines(P/'rows.jsonl')};mismatches=[]
 for r in rs:
  o=old[r['id'],r['trial']]
  for k,ok in [('J','J'),('R','R'),('M','M'),('S2','S2'),('P','passages'),('extras','extras'),('lag_counts','lag_counts'),('opportunities','opportunities')]:
   if r[k]!=o[ok]:mismatches.append(dict(id=r['id'],trial=r['trial'],metric=k,own=r[k],archived=o[ok]))
 save('COMPARISON.json',dict(compared=len(rs),fields=8,mismatches=mismatches))
 clock('report_before');t0=time.monotonic();result=report(rs);save('TABLES.json',result);save('TIMING.json',dict(total_seconds=time.monotonic()-start,report_seconds=time.monotonic()-t0,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())))
if __name__=='__main__':main()
