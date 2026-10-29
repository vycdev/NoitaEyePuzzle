import os,sys,json,hashlib,math,statistics,itertools,random,time,datetime,subprocess,collections,copy
from pathlib import Path
from fractions import Fraction
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
O=Path(__file__).resolve().parent; G=O/'generated'; ROOT=O.parents[1]
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='366000000')
sys.dont_write_bytecode=True
import block_null_366 as null
START=datetime.datetime.fromisoformat('2026-10-29T23:25:44+00:00')
NAMES=('F_early','F_late','slope','E8','ratio')
REF=(Fraction(4,66),Fraction(34,66),.010473108393564188,Fraction(227,1000),.4958886780518659)
EDGES=((0,4),(4,8),(8,16),(16,32),(32,64))
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds(); print(s,now.isoformat(),elapsed,flush=True)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=now.isoformat(),elapsed=elapsed))+'\n')
 if elapsed>=10800:raise RuntimeError('three-hour limit')
 return elapsed
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def write(path,x):Path(path).write_bytes(canon(x)+b'\n')
def pin(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def jobs(base,n,offset,stage):
 return [dict(id='TB3',trial=t,source_trial=366400000-366400000%9+9*(offset+i)+t%9,key_trial=366500000+offset+i,m=16,level=3,c=.015673386,stage=stage) for i,t in enumerate(balanced(base,n))]
def count(S):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  d=0
  while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
  if d==0 or d==min(len(a),len(b)):continue
  for k in range(1,min(65,len(a)-d,len(b)-d)):
   o[k-1]+=1;h[k-1]+=a[d+k]==b[d+k]
 return {'h':h,'o':o}
def recount(S):
 h=[];o=[]
 for k in range(1,65):
  pairs=[]
  for i in range(len(S)):
   for j in range(i+1,len(S)):
    a,b=S[i],S[j]; d=next((x for x in range(min(len(a),len(b))) if a[x]!=b[x]),min(len(a),len(b)))
    if 0<d<min(len(a),len(b)) and d+k<min(len(a),len(b)):pairs.append(a[d+k]==b[d+k])
  h.append(sum(pairs));o.append(len(pairs))
 return {'h':h,'o':o}
def metrics(v):
 h,o=v['h'],v['o']; assert len(h)==len(o)==64 and all(isinstance(x,int) and 0<=x<=y for x,y in zip(h,o)) and all(isinstance(y,int) and y>=0 for y in o)
 c=[sum(h[a:b]) for a,b in EDGES]; w=[sum(o[a:b]) for a,b in EDGES];n=sum(c[:4]); out={k:None for k in NAMES}
 if n:out['E8']=float(Fraction(c[0]+c[1],n))
 if n and all(w[:4]):
  out['F_early']=float(Fraction(c[0],n));out['F_late']=float(Fraction(c[3],n))
  x=(2.5,6.5,12.5,24.5);y=[math.log((c[i]+.5)/w[i]) for i in range(4)]; W=sum(w[:4]);xm=math.fsum(w[i]*x[i] for i in range(4))/W;ym=math.fsum(w[i]*y[i] for i in range(4))/W
  out['slope']=math.fsum(w[i]*(x[i]-xm)*(y[i]-ym) for i in range(4))/math.fsum(w[i]*(x[i]-xm)**2 for i in range(4))
  early=Fraction(c[0]*sum(w[1:4]),w[0]*sum(c[1:4])) if sum(c[1:4]) else None
  flat=Fraction(c[3]*sum(w[1:3]),w[3]*sum(c[1:3])) if sum(c[1:3]) else None
  if early is not None and flat is not None:
   if flat:out['ratio']=float(early/flat)
   elif early:out['ratio']='+Infinity'
 return {'S2':n,'C':c,'O':w,'values':out}
def val(x):return math.inf if x=='+Infinity' else x
def stats(vals,ref):
 a=sorted(val(x) for x in vals if x is not None);n=len(a)
 if not n:return dict(n_valid=0,missing=len(vals),infinite=0,interval=None,median=None,contains=False,lower_rank=None,upper_rank=None)
 lo=(n+39)//40;hi=(39*n+39)//40
 def enc(x):return '+Infinity' if math.isinf(x) else x
 med=statistics.median(a)
 return dict(n_valid=n,missing=len(vals)-n,infinite=sum(math.isinf(x) for x in a),endpoint_ranks=[lo,hi],interval=[enc(a[lo-1]),enc(a[hi-1])],median=enc(med),contains=a[lo-1]<=float(ref)<=a[hi-1],lower_rank=[1+sum(x<=float(ref) for x in a),n+1],upper_rank=[1+sum(x>=float(ref) for x in a),n+1])
def summarize(rows,draws):
 out={}
 for arm in ('original','null'):
  out[arm]={}
  for stratum in ('pooled','en','fi'):
   subset=[r for r in rows if r['arm']==arm and (stratum=='pooled' or r['language']==stratum)]; ids={r['trial']:r for r in subset}; z={}
   for name,ref in zip(NAMES,REF):
    s=stats([r['metrics']['values'][name] for r in subset],ref); bv=[]
    for draw in draws:
     d=[ids[i] for i in draw if i in ids]; t=stats([r['metrics']['values'][name] for r in d],ref)
     if t['n_valid']:bv.append((t['median'],*t['interval']))
    def pct(a):
     a=sorted(val(x) for x in a);n=len(a)
     if not n:return None
     def enc(x):return '+Infinity' if math.isinf(x) else x
     return [enc(a[(n+39)//40-1]),enc(a[(39*n+39)//40-1])]
    s['bootstrap_95']={k:pct([v[i] for v in bv]) for i,k in enumerate(('median','lower_endpoint','upper_endpoint'))};s['bootstrap_valid']=len(bv);z[name]=s
   z['E8_historical_15_over_66']=stats([r['metrics']['values']['E8'] for r in subset],Fraction(15,66));out[arm][stratum]=z
 return out
def draws(js):
 en=[j['trial'] for j in js if j['trial']%9<3];fi=[j['trial'] for j in js if j['trial']%9>=3];assert len(en)==len(fi)
 r=random.Random(366200000); out=[]
 for _ in range(2000):
  d=[r.choice(en) for _ in en]+[r.choice(fi) for _ in fi];assert len(d)==len(js) and sum(collections.Counter(d).values())==len(js);out.append(d)
 return out
def physical(q):
 k=q['key'];assert len(set(k['deck']))==83 and len(set(k['read']))==len(k['read']);assert all(sorted(a)==list(range(83)) for a in k['actions']);assert all(k['actions'][a][site]!=k['read'][a] for a in range(len(k['read'])) for site in k['read'])
 for pt,ct in zip(q['pt'],q['S']):
  pos=[0]*83
  for site,label in enumerate(k['deck']):pos[label]=site
  decoded=[];enc=[];prev=None
  for a,c in zip(pt,ct):
   assert prev is None or pos[prev] not in k['read']
   site=pos[c];assert site in k['read'];decoded.append(k['read'].index(site));enc.append(pos.index(k['read'][a]));inv=[0]*83
   for dst,src in enumerate(k['actions'][a]):inv[src]=dst
   pos=[inv[p] for p in pos];prev=c
  assert decoded==pt and enc==ct and all(a!=b for a,b in zip(ct,ct[1:]))
 assert sum(map(len,q['S']))==1027 and q['rejections']['opening_tree']==len(q['rejected_plans'])==q['structural_attempts']-1
 return True
def generate(js,dest):
 dest.mkdir(parents=True,exist_ok=False);write(dest/'jobs.json',js)
 deadline=time.time()+max(1,10800-clock('worker start')-1200)
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker_366.cjs'),'batch',str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(deadline)],check=True,timeout=max(1,deadline-time.time()),env=os.environ.copy())
 packets=[json.loads(x) for x in (dest/'packets.jsonl').read_text().splitlines()];assert len(packets)==len(js)
 rows=[];nulls=[]
 for q,j in zip(packets,js):
  assert all(q[k]==v for k,v in j.items());physical(q);assert q['language']==('en' if q['trial']%9<3 else 'fi')
  T,info=null.make(q['S'],q['H'],q['trial'],'TB3');null.audit(q['S'],T,q['H'],info['permutation']);nulls.append({'trial':q['trial'],'S':T,'info':info})
  for arm,S in [('original',q['S']),('null',T)]:
   v=count(S);assert v==recount(S);rows.append({'trial':q['trial'],'language':q['language'],'arm':arm,'lag':v,'metrics':metrics(v)})
 write(dest/'nulls.json',nulls);write(dest/'rows.json',rows);return packets,rows
def validate(rows,js,packets,nulls):
 assert len(rows)==2*len(js) and len(packets)==len(nulls)==len(js)
 assert len({(r['trial'],r['arm']) for r in rows})==len(rows)
 by={(r['trial'],r['arm']):r for r in rows}
 for q,t,j in zip(packets,nulls,js):
  assert q['trial']==t['trial']==j['trial'];physical(q);null.audit(q['S'],t['S'],q['H'],t['info']['permutation'])
  for arm,S in [('original',q['S']),('null',t['S'])]:
   z=by[j['trial'],arm];assert z['language']==q['language'] and z['lag']==count(S) and z['metrics']==metrics(z['lag'])
 return True
def fixtures(folder="fixture_empty"):
 assert count([[1,2],[1,3]])=={'h':[0]*64,'o':[0]*64}
 for limit in (1,8,32,64):
  a=[0,1]+[3]*limit;b=[0,2]+[3]*limit;v=count([a,b]);assert v['o']==[int(i<limit) for i in range(64)] and v['h']==v['o'] and v==recount([a,b])
 assert count([[1,2],[1,2,3],[9,2]])['o']==[0]*64
 z={'h':[0]*64,'o':[1]*64};assert all(v is None for v in metrics(z)['values'].values())
 z['h'][0]=1;z['h'][4]=1;assert metrics(z)['values']['ratio']=='+Infinity'
 assert stats([None,1,1,'+Infinity'],1)['infinite']==1 and stats([None,1,1,'+Infinity'],1)['contains']
 # Actual serialized pipeline and n64 report instrument, with count shifts in both directions.
 js=jobs(366100000,64,8,'fixture');ds=draws(js);rows=[]
 for j in js:
  for arm in ('original','null'):
   v={'h':[0]*64,'o':[36]*64}
   for i in (4,5,6,7,8,9,10,11,12,13,14,15,16,17,18):v['h'][i]=1
   v['h'][0]=j['trial']%2
   rows.append({'trial':j['trial'],'language':'en' if j['trial']%9<3 else 'fi','arm':arm,'lag':v,'metrics':metrics(v)})
 dest=G/folder;dest.mkdir(exist_ok=False);write(dest/'rows.json',rows);write(dest/'draws.json',ds)
 baseline=summarize(json.loads((dest/'rows.json').read_text()),json.loads((dest/'draws.json').read_text()));write(dest/'report.json',baseline);assert json.loads((dest/'report.json').read_text())==baseline
 def shifted(direction):
  a=copy.deepcopy(rows)
  for q in a:
   h=q['lag']['h'];h[0]=h[0]+1 if direction>0 else 0;h[16]=0 if direction>0 else 3;q['metrics']=metrics(q['lag'])
  write(dest/('shift_'+str(direction)+'.json'),a);return summarize(json.loads((dest/('shift_'+str(direction)+'.json')).read_text()),ds)
 up=shifted(1);down=shifted(-1)
 for k in ('F_early','F_late','E8','slope'):
  a=baseline['original']['pooled'][k];u=up['original']['pooled'][k];d=down['original']['pooled'][k];assert u['interval']!=a['interval'] and d['interval']!=a['interval'],k
 assert up['original']['pooled']['F_early']['contains']!=down['original']['pooled']['F_early']['contains'] or baseline['original']['pooled']['F_early']['contains']!=down['original']['pooled']['F_early']['contains']
 write(dest/'up_report.json',up);write(dest/'down_report.json',down)
 return {'status':'PASS','clipped_lags':[1,8,32,64],'zero_prefix_identical_prefix_only':True,'zero_denominator':True,'ties_missing_infinity':True,'instrument_n':64,'up_down_slope':True}
def independent_summary(v):
 h,o=v['h'],v['o'];c=[sum(h[a:b]) for a,b in EDGES];w=[sum(o[a:b]) for a,b in EDGES];n=sum(c[:4]);e=(c[0]+c[1])/n if n else None
 if not n or not all(w[:4]):return [None,None,None,e,None]
 x=[2.5,6.5,12.5,24.5];y=[math.log((c[i]+.5)/w[i]) for i in range(4)];W=sum(w[:4]);xm=sum(w[i]*x[i] for i in range(4))/W;ym=sum(w[i]*y[i] for i in range(4))/W;s=sum(w[i]*(x[i]-xm)*(y[i]-ym) for i in range(4))/sum(w[i]*(x[i]-xm)**2 for i in range(4))
 early=(c[0]/w[0])/(sum(c[1:4])/sum(w[1:4])) if sum(c[1:4]) else None;flat=(c[3]/w[3])/(sum(c[1:3])/sum(w[1:3])) if sum(c[1:3]) else None
 ratio=early/flat if early is not None and flat else ('+Infinity' if early and flat==0 else None)
 return [c[0]/n,c[3]/n,s,e,ratio]
def check_independent(rows):
 for q in rows:
  x=q['metrics']['values'];y=independent_summary(q['lag'])
  for k,b in zip(NAMES,y):
   a=x[k];assert a==b or (isinstance(a,(int,float)) and isinstance(b,(int,float)) and abs(a-b)<1e-12),(k,a,b)
def old_replay():
 base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated');jobs0=json.loads((base/'pilot_v2_jobs.json').read_text())[:16];expect=[json.loads(x) for x in (base/'pilot_v2_packets.jsonl').read_text().splitlines()][:16]
 d=G/'historical_replay';d.mkdir(exist_ok=False);write(d/'jobs.json',jobs0);env=os.environ.copy();env['EDIT_NAMESPACE']='234000000'
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker_366.cjs'),'batch',str(d/'jobs.json'),str(d/'packets.jsonl'),str(time.time()+600)],env=env,check=True,timeout=600)
 got=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];assert got==expect
 return {'records':len(got),'status':'PASS'}
def seal(paths):return [pin(p) for p in paths]
def report_phase(dest,js,rows):
 ds=draws(js);write(dest/'draws.json',ds);write(dest/'status.json',{'groups':len(js),'rows':len(rows),'strata':dict(collections.Counter(j['trial']%9<3 and 'en' or 'fi' for j in js)),'denominators':{a:{l:sum(r['arm']==a and (l=='pooled' or r['language']==l) for r in rows) for l in ('pooled','en','fi')} for a in ('original','null')}})
 write(dest/'closed_seal.json',seal([dest/'jobs.json',dest/'packets.jsonl',dest/'nulls.json',dest/'rows.json',dest/'draws.json',dest/'status.json']))
 result=summarize(rows,ds);write(dest/'report.json',result);return result
def negative_checks(js,packets,rows,dest):
 ts=json.loads((dest/'nulls.json').read_text());validate(rows,js,packets,ts)
 tests=[]
 for case in ('missing','duplicate','stratum','count','opportunity','physical','null'):
  a=copy.deepcopy(rows);p=copy.deepcopy(packets);n=copy.deepcopy(ts)
  if case=='missing':a.pop()
  if case=='duplicate':a[1]=copy.deepcopy(a[0])
  if case=='stratum':a[0]['language']='fi' if a[0]['language']=='en' else 'en'
  if case=='count':a[0]['lag']['h'][0]+=1
  if case=='opportunity':a[0]['lag']['o'][0]+=1
  if case=='physical':p[0]['S'][0][0]=(p[0]['S'][0][0]+1)%83
  if case=='null':n[0]['S'][0][0]=(n[0]['S'][0][0]+1)%83
  try:validate(a,js,p,n)
  except (AssertionError,ValueError,KeyError,IndexError):tests.append(case)
  else:raise AssertionError('failed negative '+case)
 return tests
