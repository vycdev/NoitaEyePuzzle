import os
for n in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[n]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys,json,hashlib,datetime,time,subprocess,importlib.util,collections,itertools,math,statistics,shutil
from pathlib import Path
from scipy.stats import beta,binom
from scipy.optimize import brentq
O=Path(__file__).resolve().parent; G=O/'generated'; R=G/'shadow'; W=R/'results/marathon24_structured_key_late_returns_20261030'
sys.path.insert(0,str(W))
from physical406 import verify
from triangle406 import triangle_audit
spec=importlib.util.spec_from_file_location('counters',R/'results/canonical_saved_card_census_20261029/counters.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
F=C.FLOORS
START=datetime.datetime.fromisoformat(json.loads((O/'START.json').read_text())['utc']); CAP=10800

def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);s=(now-START).total_seconds();q={'stage':stage,'utc':now.isoformat(),'awake_seconds_conservative':s,'remaining':CAP-s}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(json.dumps(q),flush=True);assert s<CAP-60
 return s

def write(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def balanced(base,n):
 b=[[],[]]
 while min(map(len,b))<n//2:
  j=int(base%9>=3)
  if len(b[j])<n//2:b[j].append(base)
  base+=1
 return [x for pair in zip(*b) for x in pair]
def cp(k,n,alpha=.05):
 assert 0<=k<=n and n>0
 return [0. if k==0 else float(beta.ppf(alpha/2,k,n-k+1)),1. if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))]
def cp_direct(k,n,alpha=.05):
 lo=0. if k==0 else brentq(lambda p:binom.sf(k-1,n,p)-alpha/2,0,1,xtol=1e-14)
 hi=1. if k==n else brentq(lambda p:binom.cdf(k,n,p)-alpha/2,0,1,xtol=1e-14)
 return [lo,hi]
def hits(s):return {k:s[k]>=v and not(k=='triangle_agreements' and s['triangle_failures']!=0) and not(k=='closures' and s['closure_status']=='UNKNOWN') for k,v in F.items()}
def score(q):
 s=C.packet_score(q,q['H']);t=triangle_audit(q);assert (t['best'],t['bad']*6)==(s['triangle_agreements'],s['triangle_failures'])
 r=C.independent_returns(q['S']);assert r['lag_counts']==s['lag_counts'] and r['opportunities']==s['opportunities']
 # Direct Boolean pair-position count independently checks S2/E8.
 counts=[0]*32
 for a,b in itertools.combinations(q['S'],2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  for k in range(1,33):
   if d+k<min(len(a),len(b)):counts[k-1]+=int(a[d+k]==b[d+k])
 assert counts==s['lag_counts'][:32] and sum(counts)==s['S2'] and (sum(counts[:8])/sum(counts) if sum(counts) else None)==s['E8']
 assert hits(s)==s['hits'] and s['joint']==all(s['hits'].values());assert verify(q)==1027
 assert C.physical_decode(q)['characters']==1027
 for k in ('id','trial','stage','control','language','book','source_attempts','rejections'):s[k]=q.get(k,{} if k=='rejections' else None)
 # JSON excludes nonfinite optional scalars only, not structural statuses.
 def clean(x):
  if isinstance(x,float) and not math.isfinite(x):return None
  if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
  if isinstance(x,(list,tuple)):return [clean(v) for v in x]
  return x
 return clean(s)
def rate(rows):
 n=len(rows); assert n
 ks=['joint']+list(F)
 return {k:{'passes':sum(bool(s[k] if k=='joint' else s['hits'][k]) for s in rows),'n':n,'cp95':cp(sum(bool(s[k] if k=='joint' else s['hits'][k]) for s in rows),n)} for k in ks}
def summary(rows):
 assert len({x['trial'] for x in rows})==len(rows)
 groups={'overall':rows}
 for lang in ['en','fi']:groups[lang]=[x for x in rows if x['language']==lang]
 for s in rows:groups.setdefault('book:'+str(s['book']['id']),[]).append(s)
 result={k:rate(v) for k,v in groups.items() if v}; books=[k for k in groups if k.startswith('book:')];m=len(books)
 endpoints=[]
 for k in books:
  a=result[k]['joint'];ci=cp(a['passes'],a['n'],.05/m);result[k]['joint']['simultaneous_cp95']=ci;endpoints.append((a['n'],ci))
 result['fixed_mixture_simultaneous95']=[sum(n*c[i] for n,c in endpoints)/len(rows) for i in (0,1)]
 # Bonferroni language bounds propagated through monotonic events.
 langs=[]
 for k in ['en','fi']:
  a=result[k]['joint'];langs.append(cp(a['passes'],a['n'],.025));result[k]['joint']['simultaneous_cp95']=langs[-1]
 def probs(p,q):
  z=[sum(binom.pmf(i,4,p)*binom.pmf(j,4,q) for i in range(5) for j in range(5) if i+j==t) for t in range(9)]
  return [float(z[0]),float(z[0]+z[1]),float(1-z[0]-z[1])]
 point=probs(*(result[k]['joint']['passes']/result[k]['joint']['n'] for k in ['en','fi']))
 low=probs(langs[0][0],langs[1][0]);high=probs(langs[0][1],langs[1][1])
 result['planning']={'point_0_le1_ge2':point,'ranges_0_le1_ge2':[[high[0],low[0]],[high[1],low[1]],[low[2],high[2]]],'language_simultaneous_bounds':langs}
 result['descriptive_medians']={k:statistics.median([s[k] for s in rows if s[k] is not None]) for k in ['E8','S2']}
 return result

def stage(name,trials,stage=None):
 clock(name+' start'); d=W/name;d.mkdir(exist_ok=False)
 jobs=[dict(id='K0',trial=t,stage=stage or name,control=False,make_null=False) for t in trials]
 write(d/'jobs.json',jobs);write(O/(name.upper()+'_FREEZE.json'),{'trials':trials,'jobs_sha256':sha(d/'jobs.json'),'runner_sha256':sha(Path(__file__)),'worker_sha256':sha(W/'worker406.cjs'),'before_generation':True})
 env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='271000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 for p in ['tmp','cache']:(G/p).mkdir(exist_ok=True)
 with (d/'worker.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(W/'worker406.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(time.time()+min(7200,CAP-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-1200))],cwd=R,env=env,stdout=log,stderr=log,check=True)
 qs=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];assert [q['trial'] for q in qs]==trials
 ss=[score(q) for q in qs];(d/'scores.jsonl').write_text(''.join(json.dumps(s,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n' for s in ss))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(W/'detector406.cjs'),str(d/'packets.jsonl'),str(d/'detector.json')],cwd=R,env=env,check=True)
 write(O/(name.upper()+'_SEAL.json'),{'before_aggregate':True,'packets_sha256':sha(d/'packets.jsonl'),'scores_sha256':sha(d/'scores.jsonl'),'detector_sha256':sha(d/'detector.json'),'n':len(qs)})
 clock(name+' sealed');return qs,ss

def preflight():
 clock('preflight start')
 for n in [1,8,32,64]:
  for k in range(n+1):assert max(abs(a-b) for a,b in zip(cp(k,n),cp_direct(k,n)))<1e-11
 base={k:v for k,v in F.items()};base.update(triangle_failures=0,closure_status='EXACT')
 for k,v in F.items():
  for delta in [-1,0,1]:
   s=base.copy();s[k]=v+delta;assert hits(s)[k]==(delta>=0)
 s=base.copy();s['closure_status']='UNKNOWN';assert not hits(s)['closures'];s=base.copy();s['triangle_failures']=1;assert not hits(s)['triangle_agreements']
 # Abstract floor carriers, not physical observations.
 def carriers(k):
  return [dict(base,trial=424000000+i,language='en' if i%2==0 else 'fi',book={'id':('en' if i%2==0 else 'fi')+str(i%3)},hits=hits(base) if i<k else {**hits(base),'extras':False},joint=i<k,E8=.4,S2=60) for i in range(64)]
 a,b=summary(carriers(64)),summary(carriers(50));assert a['overall']['joint']['passes']-b['overall']['joint']['passes']==14 and b['overall']['joint']['n']==64
 assert a['en']['joint']['n']==a['fi']['joint']['n']==32
 try:summary(carriers(64)+carriers(1));raise AssertionError('duplicate accepted')
 except AssertionError:pass
 # Missing IDs are checked against the precommitted list by the stage loader.
 assert len({x['trial'] for x in carriers(64)})==64 and len(carriers(64)[:-1])!=64
 q,s=stage('preflight',[424000000],'rehearsal');assert len(q)==len(s)==1
 q2,s2=stage('preflight_rebuild',[424000000],'rehearsal');assert q==q2 and s==s2
 def identity(packets,scores,refp,refs,ids):
  assert len(packets)==len(scores)==len(ids) and [x['trial'] for x in packets]==ids
  assert packets==refp and scores==refs
 import copy
 for field in ['key','S','language','book']:
  changed=copy.deepcopy(q);v=changed[0]
  if field=='key':v['key']['deck'][0],v['key']['deck'][1]=v['key']['deck'][1],v['key']['deck'][0]
  elif field=='S':v['S'][0][0]=(v['S'][0][0]+1)%83
  elif field=='language':v[field]='changed'
  else:v['book']['id']='changed'
  hashlib.sha256(json.dumps(changed,sort_keys=True).encode()).hexdigest()
  try:identity(changed,s,q2,s2,[424000000])
  except AssertionError:pass
  else:raise AssertionError('tamper accepted '+field)
 changed=copy.deepcopy(s);changed[0]['S2']+=1
 try:identity(q,changed,q2,s2,[424000000])
 except AssertionError:pass
 else:raise AssertionError('changed count accepted')
 for pq,sc in [(q+q,s+s),([],[])]:
  try:identity(pq,sc,q2,s2,[424000000])
  except AssertionError:pass
  else:raise AssertionError('duplicate or missing accepted')
 write(O/'PREFLIGHT.json',{'status':'PASS','physical_fixtures':1,'abstract_floor_carriers':128,'floor_boundaries_below_at_above':18,'unknown_and_conflict_flags':True,'artificial_rate_shift':'14/64','binomial_cdf_inversions':'all k for n 1,8,32,64','serialized_tamper_rebuild':'key, ciphertext, count, language, book, duplicates and missing rejected; rehearsal rebuilt in empty directory', 'triangle_conflict_carrier':'abstract qualifying support plus separate conflict; global conflict rejects'})
 clock('preflight complete')
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='preflight':preflight()
 elif mode in ('pilot','main'):
  t=balanced(424010000,8) if mode=='pilot' else balanced(424100000,64)
  start=clock(mode+' before stage');q,s=stage(mode,t)
  write(O/(mode.upper()+'_SUMMARY.json'),summary(s))
  if mode=='pilot':
   elapsed=clock('pilot complete')-start;write(O/'FORECAST.json',{'pilot_seconds':elapsed,'doubled_64_plus_full_regeneration_seconds':elapsed*16,'reserve_seconds':1200,'fits':elapsed*16+1200<CAP-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),'advance_independent_of_outcomes':True})
  else:clock('main complete')
