import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='475000000',PYTHONDONTWRITEBYTECODE='1')
import collections,copy,datetime,hashlib,itertools,json,random,statistics,subprocess,sys,time
from pathlib import Path
import counters as C
from physical import verify
from measure492 import score,null_verify
D=Path(__file__).resolve().parent;G=D/'generated';START=datetime.datetime.fromisoformat('2026-10-30T04:49:33+00:00');CAP=10800;ARMS=['K0','W4','W6','W8','W12','W16']; W=[4,6,8,12,16]
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
def dump(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);remaining=CAP-(now-START).total_seconds();q=dict(stage=stage,utc=now.isoformat(),remaining=remaining)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(q,flush=True)
 if remaining<=900:raise TimeoutError('delivery reserve')
 return remaining
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  j=0 if base%9<3 else 1
  if len(a[j])<n//2:a[j].append(base)
  base+=1
 return [i for pair in zip(*a) for i in pair]
def jobs(base,n,stage):return [dict(trial=t,stage=stage) for t in balanced(base,n)]
def node(script,*args):subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],check=True,timeout=max(1,clock('node_'+script)-900))
def rows(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def calc(qs,js):
 expect={(q['trial'],a) for q in js for a in ARMS for a in (a,a+'_NULL')};by={(q['trial'],q['id']):q for q in qs}
 assert len(qs)==len(expect) and set(by)==expect
 out=[]
 for q in qs:
  if not q['control']:
   assert hashlib.sha256(json.dumps(q['key'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==q['key_hash']
   assert hashlib.sha256(json.dumps(q['pt'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==q['source_hash']
   assert q['id']=='K0' or q['key']['window']==int(q['id'][1:])
   assert verify(q)==1027
  else:null_verify(q,by[q['trial'],q['parent_id']])
  z=score(q);z['literal']=sum(all(a==b for a,b in h['arrows']) for h in q['H']);z['nonliteral']=len(q['H'])-z['literal'];out.append(z)
 for job in js:
  pp=[by[job['trial'],a] for a in ARMS];assert len({p['source_hash'] for p in pp})==1
  keys=[{k:v for k,v in p['key'].items() if k!='window'} for p in pp[1:]];assert all(x==keys[0] for x in keys)
 return out
def summary(ss,n):
 by=collections.defaultdict(list)
 for r in ss:
  for k,v in C.FLOORS.items():assert r['hits'][k]==(r[k]>=v and not(k=='closures' and r['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and r['triangle_failures']))
  assert r['joint']==all(r['hits'].values()) and r['S2']==sum(r['lag_counts'][:32]) and r['E8']==(sum(r['lag_counts'][:8])/r['S2'] if r['S2'] else None)
  by[r['id']].append(r)
 assert set(by)==set(ARMS+[a+'_NULL' for a in ARMS])
 out={}
 for arm,rr in sorted(by.items()):
  assert len(rr)==n and len({r['trial'] for r in rr})==n and collections.Counter(r['language'] for r in rr)=={'en':n//2,'fi':n//2}
  z={'n':n,'trials':[r['trial'] for r in rr],'floor_hits':{k:sum(r['hits'][k] for r in rr) for k in C.FLOORS},'joint':sum(r['joint'] for r in rr),'run13':sum(r['Lmax']>=13 for r in rr),'doubles':sum(r['doubles'] for r in rr),'undefined_E8':sum(r['E8'] is None for r in rr),'undefined_RF':sum(r['RF'] is None for r in rr),'pooled_lag_counts':[sum(r['lag_counts'][i] for r in rr) for i in range(64)],'pooled_opportunities':[sum(r['opportunities'][i] for r in rr) for i in range(64)]}
  for k in ('E8','S2','Lmax','N4','N8','RF','literal','nonliteral','passages','extras','max_offsets','closures','noncommuting','triangle_agreements'):
   v=[r[k] for r in rr];v2=[x for x in v if x is not None];z[k]={'values':v,'median':statistics.median(v2) if v2 else None}
  out[arm]=z
 return out
def paired(ss):
 b={(r['id'],r['trial']):r for r in ss};trials=sorted(t for a,t in b if a=='W8');rng=random.Random(492000492);indices=[[rng.randrange(len(trials)) for _ in trials] for _ in range(4000)];out={}
 for w in W:
  for suffix in ('','_NULL'):
   a='W'+str(w)+suffix;base='W8'+suffix;out[a]={}
   for key in ('E8','S2','Lmax','N4','N8','RF','joint'):
    pairs=[(b[a,t][key],b[base,t][key]) for t in trials];valid=[(x,y) for x,y in pairs if x is not None and y is not None];ds=[float(x)-float(y) for x,y in valid]
    samples=[]
    for ix in indices:
     d=[float(pairs[i][0])-float(pairs[i][1]) for i in ix if pairs[i][0] is not None and pairs[i][1] is not None]
     if d:samples.append(sum(d)/len(d))
    samples.sort();out[a][key]={'mean_difference':sum(ds)/len(ds) if ds else None,'n_defined':len(ds),'bootstrap_95':[samples[int(.025*(len(samples)-1))],samples[int(.975*(len(samples)-1))]] if samples else None}
 return out
def seal(g,files):return {str(p.relative_to(D)):sha(p) for p in files}
def stage(stage,js):
 clock(stage+'_before');g=G/stage;g.mkdir(parents=True,exist_ok=False);dump(g/'jobs.json',js);t=time.monotonic();node('worker492.cjs',g/'jobs.json',g/'packets.jsonl');qs=rows(g/'packets.jsonl');ss=calc(qs,js)
 with (g/'scores.jsonl').open('w') as f:
  for r in ss:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
 dump(D/(stage.upper()+'_SEAL.json'),{'jobs':js,'files':seal(g,[g/'jobs.json',g/'packets.jsonl',g/'scores.jsonl']),'characters':len(js)*6*1027})
 z=summary(ss,len(js));dump(g/'summary.json',z);dump(g/'paired.json',paired(ss));elapsed=time.monotonic()-t;clock(stage+'_checkpoint');return qs,ss,z,elapsed
def must_reject(fn):
 try:fn()
 except (AssertionError,ValueError,KeyError,IndexError):return
 raise AssertionError('fault was not detected')
def rehearsal(qs,ss,js):
 # Real serialized rows, deliberately corrupted and rehashed where relevant.
 p=G/'rehearsal.json';dump(p,{'packets':qs,'scores':ss});data=json.loads(p.read_text());qs=data['packets'];ss=data['scores'];n=len(js)
 for fault in ('missing','duplicate','swapped_window','key','physical','count','report'):
  a=copy.deepcopy(qs);b=copy.deepcopy(ss)
  if fault=='missing':a.pop()
  if fault=='duplicate':a[-1]=copy.deepcopy(a[0])
  if fault=='swapped_window':
   q=next(x for x in a if x['id']=='W4');q['key']['window']=6;q['key_hash']=hashlib.sha256(json.dumps(q['key'],separators=(',',':')).encode()).hexdigest()
  if fault=='key':
   q=next(x for x in a if x['id']=='W4');q['key']['D'][0],q['key']['D'][1]=q['key']['D'][1],q['key']['D'][0];q['key_hash']=hashlib.sha256(json.dumps(q['key'],separators=(',',':')).encode()).hexdigest()
  if fault=='physical':
   q=next(x for x in a if x['id']=='W4');q['pt'][0][0]=(q['pt'][0][0]+1)%q['key']['A'];q['source_hash']=hashlib.sha256(json.dumps(q['pt'],separators=(',',':')).encode()).hexdigest()
  if fault=='count':b[0]['S2']+=1
  if fault=='report':
   z=summary(b,n);z['K0']['joint']+=1
   must_reject(lambda: (summary(b,n)==z) or (_ for _ in ()).throw(AssertionError()));continue
  must_reject(lambda:summary(b,n) if fault=='count' else calc(a,js))
 # Exercise floor truth rules with serialized count records.
 for k in C.FLOORS:
  b=copy.deepcopy(ss);r=b[0];r[k]=C.FLOORS[k]-1;r['hits'][k]=False;r['joint']=False;summary(b,n)
  r['hits'][k]=True;must_reject(lambda:summary(b,n))
 for field,key in [('closure_status','closures'),('triangle_failures','triangle_agreements')]:
  b=copy.deepcopy(ss);r=b[0];r[key]=C.FLOORS[key];r[field]='UNKNOWN' if field=='closure_status' else 1;r['hits'][key]=False;r['joint']=False;summary(b,n);r['hits'][key]=True;must_reject(lambda:summary(b,n))
 b=copy.deepcopy(ss);r=b[0];r['lag_counts']=[0]*64;r['S2']=0;r['E8']=None;summary(b,n)
 from measure492 import runs
 S=[[0,1,2]+list(range(13)),[0,1,3]+list(range(13))];assert runs(S)['Lmax']==13
 dump(D/'REHEARSAL.json',{'serialized':True,'faults_rejected':['missing','duplicate','swapped_window','rehashed_key','rehashed_physical','count','report'],'floor_checks':list(C.FLOORS),'unknown_and_triangle_veto':True,'undefined_E8':True,'boundary_run':13})
def sign_p(d):
 d=[x for x in d if x];obs=abs(sum(d));return sum(abs(sum(x*s for x,s in zip(d,signs)))>=obs for signs in itertools.product((-1,1),repeat=len(d)))/2**len(d)
def instrument(qs,ss,g):
 node('instrument492.cjs',g/'packets.jsonl',g/'planted.jsonl');p=rows(g/'planted.jsonl');pl=[score(q) for q in p];b={(r['id'],r['trial']):r for r in ss+pl};trials=sorted(t for a,t in b if a=='K0')
 run=[b['RUN13',t]['Lmax']>=13 for t in trials];control=[b['K0',t]['Lmax']>=13 for t in trials];rp=sign_p([int(x)-int(y) for x,y in zip(run,control)])
 kills={}
 for k in ('passages','extras','triangle_agreements'):
  ds=[b['K0',t][k]-b['KILL',t][k] for t in trials];kills[k]={'p':sign_p(ds),'differences':ds}
 order=sorted(kills,key=lambda k:kills[k]['p']);alive=True
 for i,k in enumerate(order):alive=alive and kills[k]['p']<=.05/(3-i);kills[k]['holm_reject']=alive
 ok=rp<=.05 and all(run) and any(x['holm_reject'] for x in kills.values())
 dump(D/'INSTRUMENT.json',{'n':16,'run13_planted':sum(run),'run13_controls':sum(control),'paired_p':rp,'kill':kills,'pass':ok,'scope':'Explicit plants test the report instrument, not population power for an unknown window effect.'});assert ok
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='freeze':
  clock('freeze_before');main=jobs(492200000,16,'main');pilot=jobs(492010000,4,'pilot');ins=jobs(492900000,16,'instrument');allids=[x['trial'] for x in main+pilot+ins];assert len(set(allids))==len(allids)
  files=[p for p in D.rglob('*') if p.is_file() and 'generated' not in p.parts and p.name not in ('CLOCK.jsonl','FREEZE.json')]
  closure=json.loads((D/'INPUT_CLOSURE.json').read_text());books=[x for x in closure['files'] if x['path'].startswith('data/') or '/generated/sources/' in x['path']]
  for x in books:assert sha(Path(os.environ['NOITA_DATA_ROOT'])/x['path'])==x['sha256']
  assert sha(G/'inherited_toys.json')=='edc1fc0b5c489c8f6867cd18adf2a6694c016d0eb873d96094b76fd2c7b82e78'
  dump(D/'FREEZE.json',{'start_utc':START.isoformat(),'cap_seconds':CAP,'reserve_seconds':900,'pilot':pilot,'main':main,'instrument':ins,'windows':W,'salts':{'inherited_source_edit':475000000,'inherited_hash_and_null':475000000,'new_trial_ids':'492000000+', 'bootstrap':492000492},'book_root':os.environ['NOITA_DATA_ROOT'],'books':books,'files':seal(D,files),'formulas':{'history':'h=polynomial31(last w tokens) mod83; emit translated 2a bank with previous-face spare; then append token and truncate','S2':'sum lag counts 1..32','E8':'sum lag 1..8 / S2; undefined if S2=0','runs':'maximal adjacent equality runs at lag1..64 after opening divergence','RF':'return events in runs length>=2 / all lag1..64 returns','floors':C.FLOORS,'bootstrap':'4000 iid whole-group resamples, paired across arms and nulls; percentile95 descriptive','gate':'physical, counters, detector, nulls, w8 fidelity, planted instruments and doubled forecast plus reserve; no outcome trend gates'},'no_significance_claim':True})
  clock('freeze_checkpoint')
 elif mode=='instrument':
  f=json.loads((D/'FREEZE.json').read_text());qs,ss,z,elapsed=stage('instrument',f['instrument']);rehearsal(qs,ss,f['instrument']);instrument(qs,ss,G/'instrument');clock('instrument_checkpoint')
 elif mode=='pilot':
  f=json.loads((D/'FREEZE.json').read_text());assert json.loads((D/'INSTRUMENT.json').read_text())['pass'];qs,ss,z,elapsed=stage('pilot',f['pilot']);remaining=clock('pilot_gate');forecast=elapsed*4*2*2;passed=forecast+900<remaining
  dump(D/'PILOT_GATE.json',{'pass':passed,'groups':4,'elapsed_seconds':elapsed,'doubled_forecast_main_plus_rebuild_seconds':forecast,'remaining_seconds':remaining,'physical_counters_detector_null_w8_and_instrument':'pass','no_outcome_gate':True});assert passed
 elif mode=='main':
  assert json.loads((D/'PILOT_GATE.json').read_text())['pass'];f=json.loads((D/'FREEZE.json').read_text());stage('main',f['main'])
 elif mode=='rebuild':
  f=json.loads((D/'FREEZE.json').read_text());clock('empty_rebuild_before');g=G/'rebuild';g.mkdir(exist_ok=False);dump(g/'jobs.json',f['main']);node('worker492.cjs',g/'jobs.json',g/'packets.jsonl');assert (g/'packets.jsonl').read_bytes()==(G/'main/packets.jsonl').read_bytes();ss=calc(rows(g/'packets.jsonl'),f['main']);z=summary(ss,16);assert z==json.loads((G/'main/summary.json').read_text());assert paired(ss)==json.loads((G/'main/paired.json').read_text());assert ss==rows(G/'main/scores.jsonl');dump(D/'REBUILD.json',{'empty_directory':True,'jobs_packets_scores_summary_paired':'byte-identical packets; identical parsed scores, tables and paired resampling','originals_independently_replayed':96,'nulls_verified':96,'characters':98592});clock('empty_rebuild_checkpoint')
