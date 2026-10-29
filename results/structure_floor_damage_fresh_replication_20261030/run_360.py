"""Fresh synthetic TB3 damage experiment. Serial controller; no Eye inputs."""
import os,sys,json,hashlib,time,datetime,subprocess,collections,statistics,copy,random,itertools
from pathlib import Path
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent;ROOT=O.parents[1];G=O/'generated';G.mkdir(exist_ok=True)
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='234000000',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
sys.path.insert(0,str(ROOT/'results/canonical_saved_card_census_20261029'));import counters as C
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts');import marathon8b_card_20261029 as A
import damage as D
START=datetime.datetime.fromisoformat('2026-10-29T23:18:30+00:00')
KEYS=list(C.FLOORS)+['joint']
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),elapsed=elapsed)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z,sort_keys=True)+'\n')
 print(json.dumps(z),flush=True)
 if elapsed>=10800-1200:raise RuntimeError('delivery reserve reached')
 return elapsed
def dump(p,obj):Path(p).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def write(p,rows):
 with Path(p).open('w') as f:
  for x in rows:f.write(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def read(p):
 with Path(p).open() as f:return [json.loads(x) for x in f if x.strip()]
def sha(p):
 b=Path(p).read_bytes();return {'path':str(Path(p).relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def node_detect(packets,tag,independent=False):
 inp=G/(tag+'_in.jsonl');out=G/(tag+'_out.jsonl');write(inp,[{'uid':i,'S':s} for i,s in enumerate(packets)])
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/('independent_282.cjs' if independent else 'detect_282.cjs')),str(inp),str(out)],check=True,timeout=1800)
 ret=read(out);assert len(ret)==len(packets) and all(x['uid']==i for i,x in enumerate(ret));return ret
def generate(stage,dest):
 jobs=json.loads((O/'SELECTORS.json').read_text())[stage];f=G/(dest+'_jobs.json');dump(f,jobs);out=G/(dest+'_packets.jsonl')
 if out.exists():out.unlink()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker_360.cjs'),'batch',str(f),str(out),str(time.time()+max(1,9600-clock(dest+' generator start')))],check=True,timeout=max(1,9600-clock(dest+' generator timeout')))
 qs=read(out);assert len(qs)==len(jobs)
 for q,j in zip(qs,jobs):
  assert all(q[k]==v for k,v in j.items());physical(q)
 return qs
def physical(q):
 k=q['key'];assert sorted(k['deck'])==list(range(83)) and len(set(k['read']))==len(k['read'])
 inv=[]
 for a in k['actions']:
  assert sorted(a)==list(range(83));x=[0]*83
  for i,v in enumerate(a):x[v]=i
  inv.append(x)
 for plain,cipher in zip(q['pt'],q['S']):
  deck=k['deck'][:];pos=[0]*83
  for i,label in enumerate(deck):pos[label]=i
  forward=[];decoded=[]
  for a,c in zip(plain,cipher):
   forward.append(deck[k['read'][a]])
   decoded.append(k['read'].index(pos[c]))
   deck=[deck[x] for x in k['actions'][a]];pos=[inv[a][x] for x in pos]
  assert forward==cipher and decoded==plain
 assert tuple(map(len,q['S']))==C.LENGTHS and tuple(C.lcp(a,b) for a,b in itertools.combinations(q['S'],2))==C.PREFIX
 assert all(not t['guards'] for t in q['trace']) and not any(a==b for s in q['S'] for a,b in zip(s,s[1:]))
def score(s,h):
 z=C.structure_count(s,h)
 if z['closure_status']=='UNKNOWN':
  z['hits']['closures']=None;z['joint']=False if False in z['hits'].values() else None
 return z
def produce(qs,tag):
 ds=node_detect([q['S'] for q in qs],tag+'_original');obs=[]
 for q,d in zip(qs,ds):
  H=d['H'];assert H==q['H'] and all(D.kernel(q['S'],h) for h in H)
  for quota in D.QUOTAS:
   s,log,broken=D.damage(q['S'],H,q['trial'],quota)
   obs.append(dict(trial=q['trial'],language=q['language'],book=q['book'],quota=list(quota),M=len(H),selected=len(H)*quota[0]//quota[1],order=D.order(q['trial'],len(H))[:len(H)*quota[0]//quota[1]],S=s,log=log,broken_original=broken,edits=sum(len(e['edits']) for e in log),doubles=sum(a==b for row in s for a,b in zip(row,row[1:]))))
 detected=node_detect([v['S'] for v in obs],tag+'_damaged')
 by={q['trial']:q for q in qs}
 for v,d in zip(obs,detected):
  v.update(H=d['H'],cuts=d['cuts']);v['score']=score(v['S'],v['H'])
  identity=lambda h:tuple(h[k] for k in ('i','j','start','end','other_start','other_end'))
  old=set(map(identity,by[v['trial']]['H']));v['new_passages']=sum(identity(h) not in old for h in v['H'])
 write(G/(tag+'_observations.jsonl'),obs);return obs

def verify(obs,qs,redetect=True):
 by={q['trial']:q for q in qs};assert len(by)==len(qs) and len(obs)==5*len(qs)
 assert len({(x['trial'],tuple(x['quota'])) for x in obs})==len(obs)
 if redetect:
  ds=node_detect([v['S'] for v in obs],'verify_'+str(time.time_ns()))
 else:ds=[None]*len(obs)
 for v,det in zip(obs,ds):
  q=by[v['trial']];assert v['language']==q['language'] and v['book']==q['book'];quota=tuple(v['quota']);assert quota in D.QUOTAS
  h=q['H'];assert v['M']==len(h) and v['selected']==len(h)*quota[0]//quota[1] and v['order']==D.order(v['trial'],len(h))[:v['selected']]
  # Replay edits without invoking the selector/editor and enforce protected coordinates.
  reconstructed=[row[:] for row in q['S']];limits=D.protection(q['S'])
  assert [e['id'] for e in v['log']]==v['order']
  for e in v['log']:
   w=h[e['id']];before=D.kernel(reconstructed,w)
   assert (e['status']=='already_broken' and not before) or (e['status'] in ('broken','UNBREAKABLE') and before)
   for j,t,old,new in e['edits']:
    assert j==w['j'] and max(limits[j],w['other_start'])<=t<w['other_end'] and reconstructed[j][t]==old and 0<=new<83 and new!=old
    reconstructed[j][t]=new
   if e['status']=='broken':assert e['edits'] and not D.kernel(reconstructed,w)
   else:assert not e['edits']
  assert reconstructed==v['S']
  assert [i for i,w in enumerate(h) if not D.kernel(reconstructed,w)]==v['broken_original']
  expected,logs,broken=D.damage(q['S'],h,q['trial'],quota)
  assert (expected,logs,broken)==(v['S'],v['log'],v['broken_original'])
  assert v['edits']==sum(len(e['edits']) for e in logs) and v['doubles']==sum(a==b for row in expected for a,b in zip(row,row[1:]))
  assert all(D.kernel(expected,h0) for h0 in v['H'])
  if det:assert det['H']==v['H'] and det['cuts']==v['cuts']
  assert v['score']==score(expected,v['H'])
  ids=lambda h0:tuple(h0[k] for k in ('i','j','start','end','other_start','other_end'))
  old=set(map(ids,h));assert v['new_passages']==sum(ids(h0) not in old for h0 in v['H'])
 return True

def certificates(v):
 h=v['H'];s=v['S'];sc=v['score'];maps=[dict(x['arrows']) for x in h];nc=[]
 for i,f in enumerate(maps):
  for j,g in enumerate(maps[:i]):
   if A.exact_ae(h[i]) and A.exact_ae(h[j]):continue
   for x in sorted(f.keys()&g.keys()):
    if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:nc.append([i,j,x,f[g[x]],g[f[x]]])
 assert len(nc)==sc['noncommuting'];edges=A.directed(h);adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 paths=[];nodes=0;capped=False
 def dfs(root,at,seen,delta,lo,hi,path):
  nonlocal nodes,capped
  nodes+=1
  if nodes>20000000:capped=True;return
  for e in adj[at]:
   a,b,l,r,d,_,code=e
   if code==path[-1]^1:continue
   l=max(lo,l-delta);r=min(hi,r-delta)
   if l>=r:continue
   if b==root:
    if len(path)+1<=8 and delta+d==0 and path[0]<(code^1):paths.append({'edges':path+[code],'interval':[l,r]})
   elif len(path)+1<8 and b>root and b not in seen:dfs(root,b,seen|{b},delta+d,l,r,path+[code])
   if capped or len(paths)>=69:return
 for root in range(len(s)):
  for e in adj[root]:
   if e[1]>root:dfs(root,e[1],{root,e[1]},e[4],e[2],e[3],[e[6]])
   if capped or len(paths)>=69:break
  if capped or len(paths)>=69:break
 status='UNKNOWN' if capped else 'AT_LEAST' if len(paths)>=69 else 'EXACT'
 assert (len(paths),status)==(sc['closures'],sc['closure_status'])
 t,bad,tri,_=A.triangles(s,h);assert (t,bad)==(sc['triangle_agreements'],sc['triangle_failures'])
 return dict(trial=v['trial'],quota=v['quota'],closure_status=status,closure_count=len(paths),closure_witnesses=paths,noncommuting_witnesses=nc[:119],triangle=tri)
def checkcert(v,c):
 h=v['H'];s=v['S'];sc=v['score'];es=A.directed(h);assert (v['trial'],v['quota'])==(c['trial'],c['quota']);seen=set()
 for path in c['closure_witnesses']:
  codes=path['edges'];assert 2<=len(codes)<=8;edges=[es[k] for k in codes];root=edges[0][0];at=root;off=0;lo=-10000;hi=10000;visited={root}
  for i,e in enumerate(edges):
   a,b,l,r,d,_,code=e;assert a==at and (i==0 or code!=codes[i-1]^1)
   lo=max(lo,l-off);hi=min(hi,r-off);off+=d;at=b
   if i<len(edges)-1:assert b>root and b not in visited;visited.add(b)
  assert at==root and off==0 and lo<hi and [lo,hi]==path['interval'] and codes[0]<(codes[-1]^1) and tuple(codes) not in seen;seen.add(tuple(codes))
 assert len(seen)==c['closure_count']==sc['closures'] and c['closure_status']==sc['closure_status']
 for i,j,x,a,b in c['noncommuting_witnesses']:
  f=dict(h[i]['arrows']);g=dict(h[j]['arrows']);assert i>j and not(A.exact_ae(h[i]) and A.exact_ae(h[j])) and f[g[x]]==a and g[f[x]]==b and a!=b
 assert len(c['noncommuting_witnesses'])==min(119,sc['noncommuting']) and len(set(map(tuple,c['noncommuting_witnesses'])) )==len(c['noncommuting_witnesses'])
 t=c['triangle']
 if t:
  e,z,q=[es[x] for x in t['codes']];lo,hi=t['overlap'];assert e[1]==z[0] and z[1]==q[0] and q[1]==e[0] and e[4]+z[4]+q[4]==0
  assert lo==max(e[2],z[2]-e[4],q[2]-e[4]-z[4]) and hi==min(e[3],z[3]-e[4],q[3]-e[4]-z[4]) and lo<hi
  vals=[q[5][z[5][e[5][x]]] == x for x in set(s[e[0]][lo:hi])];assert all(vals) and sum(vals)==t['agree']==sc['triangle_agreements']
 else:assert sc['triangle_agreements']==0
 return True

def audit(obs,tag):
 ds=node_detect([x['S'] for x in obs],tag+'_independent',True);unknown=0
 for v,d in zip(obs,ds):
  assert d['H']==v['H'] and d['cuts']==v['cuts'];old=v['score'];h=d['H'];s=v['S']
  nc,_=A.noncommuting(h);tri,bad,_,_=A.triangles(s,h);cl,status,_=A.closures(s,h,69,10)
  offsets=collections.defaultdict(set)
  for x in h:offsets[x['i'],x['j']].add(x['offset'])
  assert (len(h),sum(not A.exact_ae(x) for x in h),max(map(len,offsets.values()),default=0),nc,tri,bad)==tuple(old[k] for k in ('passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures'))
  if status=='UNKNOWN':unknown+=1
  elif old['closure_status']!='UNKNOWN':assert (cl,status)==(old['closures'],old['closure_status'])
 return dict(rows=len(obs),independent_closure_unknown=unknown,closure_cap_seconds=10,status='PASS')

def tables(obs):
 base={v['trial']:v for v in obs if v['quota']==[0,1]};books=sorted({str(v['book']['id']) for v in obs});out={}
 def dist(xs):
  xs=[x for x in xs if x is not None];return dict(n=len(xs),min=min(xs),median=statistics.median(xs),max=max(xs)) if xs else dict(n=0,min=None,median=None,max=None)
 def hit(v,k):return v['score']['joint'] if k=='joint' else v['score']['hits'][k]
 for group in ['pooled','en','fi']+['book:'+b for b in books]:
  out[group]={}
  for q in D.QUOTAS:
   rows=[v for v in obs if v['quota']==list(q) and (group=='pooled' or group==v['language'] or group=='book:'+str(v['book']['id']))]
   metrics={}
   for k in KEYS:
    vals=[hit(v,k) for v in rows];metrics[k]=dict(hit=vals.count(True),valid=len(vals)-vals.count(None),unknown=vals.count(None),gain=sum(hit(base[v['trial']],k) is False and hit(v,k) is True for v in rows),loss=sum(hit(base[v['trial']],k) is True and hit(v,k) is False for v in rows))
   out[group][f'{q[0]}/{q[1]}']=dict(n=len(rows),floors=metrics,selected_fraction=dist([v['selected']/v['M'] if v['M'] else None for v in rows]),selected_broken_fraction=dist([sum(e['final_broken'] for e in v['log'])/v['selected'] if v['selected'] else None for v in rows]),original_broken_fraction=dist([len(v['broken_original'])/v['M'] if v['M'] else 0 for v in rows]),edit_fraction=dist([v['edits']/sum(map(len,v['S'])) for v in rows]),edits=dist([v['edits'] for v in rows]),restorations=sum(e['status'] in ('broken','already_broken') and not e['final_broken'] for v in rows for e in v['log']),unbreakable=sum(e['status']=='UNBREAKABLE' for v in rows for e in v['log']),new_passages=sum(v['new_passages'] for v in rows),closure_status=dict(collections.Counter(v['score']['closure_status'] for v in rows)))
 return out

def render(t,path):
 lines=['# Step 360 fresh damage study','', '| Group | Quota | '+' | '.join(KEYS)+' |','|---|---|'+ '---:|'*len(KEYS)]
 for group,qs in t.items():
  for quota,v in qs.items():lines.append('| '+' | '.join([group,quota]+[str(v['floors'][k]['hit'])+'/'+str(v['floors'][k]['valid']) for k in KEYS])+' |')
 Path(path).write_text('\n'.join(lines)+'\n')
def report(obs,qs,path):
 verify(obs,qs,False);t=tables(obs);render(t,path);return t

def verify_freeze():
 frozen=json.loads((O/'FREEZE_360.json').read_text())
 for row in frozen['files']:
  p=Path(row['path']);b=p.read_bytes();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],p
 for row in json.loads((O/'INPUT_CLOSURE.json').read_text())['files']:
  p=Path(row['path']);b=p.read_bytes();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],p

def main_stage(stage,dest):
 clock(dest+' start');verify_freeze();start=time.monotonic();qs=generate(stage,dest);obs=produce(qs,dest);assert verify(read(G/(dest+'_observations.jsonl')),qs)
 cert=[certificates(v) for v in obs];assert all(checkcert(v,c) for v,c in zip(obs,cert));write(G/(dest+'_certificates.jsonl'),cert)
 if stage=='pilot':chosen=obs
 else:
  ids=[]
  for lang in ('en','fi'):ids.extend(q['trial'] for q in [q for q in qs if q['language']==lang][:8])
  chosen=[v for v in obs if v['trial'] in ids]
 aud=audit(chosen,dest);t=report(read(G/(dest+'_observations.jsonl')),qs,G/(dest+'_report.md'));dump(G/(dest+'_tables.json'),t)
 elapsed=time.monotonic()-start;dump(G/(dest+'_audit.json'),aud);clock(dest+' checkpoint');return elapsed
if __name__=='__main__':
 stage=sys.argv[1];dest=sys.argv[2] if len(sys.argv)>2 else stage
 if stage in ('pilot','main'):
  elapsed=main_stage(stage,dest);print('elapsed',elapsed,flush=True)
 else:raise ValueError(stage)
