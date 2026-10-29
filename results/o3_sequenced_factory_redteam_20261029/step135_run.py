import os,sys
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
import hashlib,json,math,random,statistics,subprocess,time,datetime,collections
from pathlib import Path
from scipy.stats import beta
import step135_scatter as V,step135_onset as O
import importlib.util
spec=importlib.util.spec_from_file_location('shape140','/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_lag_profile_20261029/shape.py'); shape=importlib.util.module_from_spec(spec); spec.loader.exec_module(shape)
P=Path(__file__).resolve().parent; G=P/'generated'; HIST=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029'); ROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4'); START=datetime.datetime.fromisoformat('2026-10-29T15:07:14+00:00'); CAP=10800
sys.path.insert(0,str(ROOT/'scripts'));import marathon8b_card_20261029 as C
OPEN=[24,24,24,5,9,5,20,20,20]
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); z=dict(stage=stage,utc=now.isoformat(),elapsed=elapsed,remaining=CAP-elapsed)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if elapsed>=CAP-1200:raise RuntimeError('delivery reserve reached')
 return elapsed
def pin(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def rows(p):
 with open(p) as f:return [json.loads(x) for x in f if x.strip()]
def verify():
 q=json.loads((P/'PROTOCOL.json').read_text());assert pin(P/'PROTOCOL.json')['sha256']==(P/'PROTOCOL.sha256').read_text().strip()
 for x in q['pins']:assert pin(x['path'])==x,x['path']
 return q
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def node(jobs,stage,ns):
 clock(stage+' before worker'); e=os.environ.copy();e.update(STEP135_NAMESPACE=str(ns),NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
 jf=G/(stage+'_jobs.json');out=G/(stage+'_packets.jsonl');dump(jf,jobs)
 remaining=CAP-1200-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 with (G/(stage+'.log')).open('w') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(P/'worker.cjs'),str(jf),str(out),str(time.time()+remaining)],cwd=P,env=e,stdout=f,stderr=f,timeout=remaining,check=True)
 clock(stage+' packets checkpoint');return rows(out)
def score(q):
 s=C.score(q)[0];s.update({k:q[k] for k in ['id','trial','language','book','source_hash','base_source_hash','key_hash']});o=O.recount(q['S']);assert o['S2']==q['values']['S2'];s.update(S2=o['S2'],E8=o['E8'],P8=o['P8'],C6=q['values']['C6']);s['corner']=s['b']>=110.9041095890411 and s['S2']<=66;s['triple']=s['corner'] and s['C6']>=32.5091324;s['onset_corner']=s['triple'] and s['E8'] is not None and s['E8']<=.227;return s
def scores(stage,packets):
 clock(stage+' before scores');out=[]
 with (G/(stage+'_scores.jsonl')).open('x') as f:
  for q in packets:
   s=score(q);out.append(s);f.write(json.dumps(s)+'\n')
 clock(stage+' scores checkpoint');return out
def eq(a,b,path=''):
 if isinstance(a,int) and not isinstance(a,bool) and isinstance(b,int) and not isinstance(b,bool):assert a==b,(path,a,b)
 elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
  assert abs(a-b)<=1e-9,(path,a,b)
 elif isinstance(a,dict) and isinstance(b,dict):
  assert a.keys()==b.keys(),(path,a.keys(),b.keys())
  for k in a:eq(a[k],b[k],path+'/'+k)
 elif isinstance(a,list) and isinstance(b,list):
  assert len(a)==len(b),path
  for i,(x,y) in enumerate(zip(a,b)):eq(x,y,path+'/'+str(i))
 else:assert a==b,(path,a,b)
def precheck():
 verify();clock('binding precheck begin');shape.fixtures(); subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',"if(require('./factory.cjs').fixture()!=='PASS')process.exit(1)"],cwd=P,check=True,env=dict(os.environ,NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle'))
 original=rows(HIST/'generated/confirm_packets.jsonl'); selected=[q for q in original if q['id']=='O3'][:16]+[q for q in original if q['id']=='TC'][:8]; origscores={(q['id'],q['trial']):q for q in rows(HIST/'generated/confirm_scores.jsonl')};jobs=[{k:q[k] for k in ['id','trial','stage','cross_mean']} for q in selected]
 new=node(jobs,'precheck',124000000);assert len(new)==24
 schemas={'packet':sorted(selected[0]),'score':sorted(origscores[selected[0]['id'],selected[0]['trial']]),'onset':sorted(O.recount(selected[0]['S']))}; max_error=0
 for a,b in zip(new,selected):
  eq(O.recount(a['S']),O.recount(b['S']));eq(a,b);assert V.decode(a)==a['pt'];v=V.measure(a,OPEN);s=score(a);eq(s,origscores[a['id'],a['trial']]);
  for k,x in v.items():eq(x,s[k],k)
 dump(P/'PRECHECK_PASS.json',dict(status='PASS',historical_namespace=124000000,packets=24,O3=16,TC=8,fixture='PASS',schemas=schemas, comparison='Recursive exact schema and every stored packet and score field; independently recounted all 64 lag counts and opportunities; numeric tolerance 1e-9'))
 (P/'PRECHECK_PASS.sha256').write_text(pin(P/'PRECHECK_PASS.json')['sha256']+'\n');clock('binding precheck PASS checkpoint')
def generate(stage,n,base):
 assert (P/'PRECHECK_PASS.sha256').exists();verify();jobs=[dict(id=c,trial=t,stage=stage,cross_mean=0.854198803) for t in balanced(base,n) for c in ['O3','TC']];return node(jobs,stage,151000000)
def group(ss,id):return [x for x in ss if x['id']==id]
def perm(a,b,seed):
 ds=[x-y for x,y in zip(a,b)]; observed=sum(ds);rng=random.Random(seed);count=0
 for i in range(9999):count+=sum(d*(1 if rng.getrandbits(1) else -1) for d in ds)<=observed+1e-12
 return dict(observed_sum=observed,p=(count+1)/10000,extreme=count,permutations=9999,seed=seed)
def pilot():
 verify();clock('fresh pilot before draw');start=time.monotonic();pp=generate('pilot',32,151010000);ss=scores('pilot',pp);a=group(ss,'O3');b=group(ss,'TC');assert all(x['source_hash']==y['source_hash'] for x,y in zip(a,b));assert all(x['E8'] is not None for x in ss),'missing E8: pilot fails';tests={k:perm([x[k] for x in a],[x[k] for x in b],151030000+i) for i,k in enumerate(['S2','E8'])};hits={k:sum(x['hits'][k] is True for x in a) for k in C.THRESHOLDS};ok=all(x['p']<.01 for x in tests.values()) and all(x>=4 for x in hits.values()) and all(x['doubles']==0 for x in ss);elapsed=time.monotonic()-start; forecast=elapsed*8*1.5;remaining=CAP-1200-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();z=dict(status='PASS' if ok else 'STOP TOO WEAK',tests=tests,structure_hits=hits,pairs=32,zero_doubles=True,exact_roundtrips=True,seconds=elapsed,forecast_confirmation_seconds=forecast,remaining_before_delivery_reserve=remaining,forecast_fits=forecast<remaining)
 dump(P/'PILOT.json',z);clock('pilot checkpoint '+z['status']);assert ok and forecast<remaining,'pilot stop or forecast exceeds reserve'
def dist(xs,eye):
 a=sorted(x for x in xs if x is not None);n=len(a);lo=math.ceil(.025*n);hi=math.ceil(.975*n);return dict(n=n,missing=len(xs)-n,median=statistics.median(a),central95=[a[lo-1],a[hi-1]],ranks=[lo,hi],contains=a[lo-1]<=eye<=a[hi-1],le=sum(x<=eye for x in a))
def interval(k,n):return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def cell(a):
 z={'n':len(a),'card':C.summarize(a)}
 for k in ['corner','triple','onset_corner']:
  h=sum(x[k] for x in a);z[k]={'hits':h,'exact_95_binomial':interval(h,len(a))}
 for k,eye in [('S2',66),('E8',15/66)]:z[k]=dist([x[k] for x in a],eye)
 return z
def accounting(q,physical=False):
 S=q['S'];pt=q['pt']; hist=None
 if physical:
  d,hist=V.decode(q,True);assert d==pt
 out={f'{eq}-{lo}-{hi}':{'opportunities':0,'returns':0} for eq in ['equal','unequal'] for lo,hi in O.BINS}
 for i in range(9):
  for j in range(i+1,9):
   d=V.lcp(S[i],S[j]);end=min(len(S[i]),len(S[j]));
   if not 0<d<end:continue
   for k in range(1,min(64,end-d-1)+1):
    t=d+k;lo,hi=next((lo,hi) for lo,hi in O.BINS if lo<=k<=hi);typ='equal' if pt[i][t]==pt[j][t] else 'unequal';z=out[f'{typ}-{lo}-{hi}'];z['opportunities']+=1;hit=S[i][t]==S[j][t];z['returns']+=hit
    if physical:assert (hist[i][t][q['key']['read'][pt[i][t]]]==hist[j][t][q['key']['read'][pt[j][t]]])==hit
 return out
def confirm():
 assert json.loads((P/'PILOT.json').read_text())['status']=='PASS';clock('confirmation before draw');p=generate('confirm',256,151100000);s=scores('confirm',p);seal={x.name:pin(x) for x in [G/'confirm_packets.jsonl',G/'confirm_scores.jsonl']};dump(P/'SEAL.json',seal);(P/'SEAL.sha256').write_text(pin(P/'SEAL.json')['sha256']+'\n');clock('confirmation sealed before aggregation')
 a=group(s,'O3');b=group(s,'TC');assert all(x['source_hash']==y['source_hash'] for x,y in zip(a,b));cells={k:cell(group(s,k)) for k in ['O3','TC']};o=cells['O3'];success=o['corner']['hits']>=180 and o['triple']['hits']>=56 and o['onset_corner']['hits']>=20 and o['card']['pass'] and o['E8']['median']<=.35 and o['S2']['central95'][1]<66
 languages={c:{lang:cell([x for x in group(s,c) if x['language']==lang]) for lang in ['en','fi']} for c in ['O3','TC']};books=sorted({str(x['book']['id']) for x in s});lobo={c:{book:cell([x for x in group(s,c) if str(x['book']['id'])!=book]) for book in books} for c in ['O3','TC']}
 acc={c:{} for c in ['O3','TC']}
 for c in acc:
  for q in [q for q in p if q['id']==c]:
   for key,z in accounting(q).items():
    r=acc[c].setdefault(key,{'opportunities':0,'returns':0});r['opportunities']+=z['opportunities'];r['returns']+=z['returns']
 shape_results={}
 for c in ['O3','TC']:
  subset=[(q,ss) for q,ss in zip(p,s) if q['id']==c]; shape_values=[shape.from_lags(O.recount(q['S'])['lag_counts'],O.recount(q['S'])['opportunities']) for q,_ in subset];shape_results[c]={'D66':dist([x['shape'] for x in shape_values],shape.EYE['shape']), 'inside':sum(x['inside'] for x in shape_values),'onset_and_shape':sum(sc['onset_corner'] and x['inside'] for (q,sc),x in zip(subset,shape_values)),'n':len(subset)}
 dump(P/'RESULTS.json',dict(shape140=shape_results, reading='REPLICATED LOW-RETURN RESULT' if success else 'MIXED OR DISCREPANT',cells=cells,languages=languages,book_omissions=lobo,accounting=acc));clock('confirmation aggregation checkpoint')
def validation():
 verify();clock('validation before physical audit');p=rows(G/'confirm_packets.jsonl');ss={(s['id'],s['trial']):s for s in rows(G/'confirm_scores.jsonl')};chosen=[q for q in p if q['id']=='O3'][:32];maxerr=0
 for q in chosen:
  assert V.decode(q)==q['pt'];v=V.measure(q,OPEN);s=ss[q['id'],q['trial']]
  for k,x in v.items():
   if x is not None:maxerr=max(maxerr,abs(x-s[k]))
   eq(x,s[k],k)
  eq(accounting(q),accounting(q,True))
 for q in [q for q in p if q['id']=='TC'][:32]:eq(accounting(q),accounting(q,True))
 replay=chosen[:8];jobs=[{k:q[k] for k in ['id','trial','stage','cross_mean']} for q in replay];actual=node(jobs,'replay',151000000)
 for a,b in zip(actual,replay):eq(a,b)
 dump(P/'VALIDATION.json',dict(status='PASS',physical_packets=32,scatter_rescore_packets=32,seed_replays=8,max_error=maxerr,physical='both independent scatter decks, each supplied-token equality event and bin'));clock('validation PASS checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
