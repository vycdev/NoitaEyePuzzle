import os,sys
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
import json,hashlib,time,datetime,random,statistics,subprocess,math,collections
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'; L4=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029');sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
import step136_independent as V,step136_onset as O
START=datetime.datetime.fromisoformat('2026-10-29T14:32:29+00:00');CAP=12600; OPEN=[24,24,24,5,9,5,20,20,20]
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds();q=dict(stage=s,utc=now.isoformat(),elapsed=elapsed,remaining=CAP-elapsed);print(json.dumps(q),flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 assert elapsed<CAP
 return elapsed
def save(name,v):(P/name).write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.resolve()),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):return json.loads(Path(p).read_text())
def rows(p):return [json.loads(s) for s in Path(p).read_text().splitlines()]
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def score(q):
 s=C.score(q)[0];o=O.recount(q['S']);s.update(S2=o['S2'],E8=o['E8'],C6=q['values']['C6']);s['corner']=s['b']>=110.9041095890411 and s['S2']<=66;s['triple']=s['corner'] and s['C6']>=32.5091324;s['onset']=s['triple'] and s['E8'] is not None and s['E8']<=.227
 return s
def precheck():
 clock('precheck start');manifest=read(L4/'GENERATED_MANIFEST.json');paths=[L4/'generated/pilot_packets.jsonl',L4/'generated/pilot_scores.jsonl'];
 for p in paths:
  expected=next(x for x in manifest['files'] if x['path']==str(p));assert pin(p)==expected
 a=rows(paths[0])[:16];b=rows(paths[1])[:16];checks=[]
 for q,s in zip(a,b):
  v=score(q); independent=V.measure(q,OPEN)
  for k in ['flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8']:
   assert (v[k] is None and s[k] is None) or abs(v[k]-s[k])<1e-9,(k,v[k],s[k]);assert (independent[k] is None and s[k] is None) or abs(independent[k]-s[k])<1e-9,k
  for k in ['doubles','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint']:assert v[k]==s[k],k
  assert V.decode(q)==q['pt'];checks.append(dict(id=q['id'],trial=q['trial']))
 env=dict(os.environ,NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle');z=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'step136_precheck.cjs'),str(paths[0])],env=env,capture_output=True,text=True,check=True);save('PRECHECK_PASS.json',dict(status='PASS',saved=checks,authenticated_inputs=[pin(x) for x in paths],checks=json.loads(z.stdout)));(P/'PRECHECK_PASS.sha256').write_text(pin(P/'PRECHECK_PASS.json')['sha256']+'\n');clock('precheck checkpoint')
def generate(stage,n,arms,base):
 elapsed=clock(stage+' before generation');assert CAP-elapsed>1200
 jobs=[dict(id=c,trial=t,stage=stage,cross_mean=.854198803) for t in balanced(base,n) for c in arms];src=G/(stage+'_jobs.json');dst=G/(stage+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');env=dict(os.environ,NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
 with (G/(stage+'.log')).open('w') as f:subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(P/'step136_worker.cjs'),str(src),str(dst),str(time.time()+CAP-elapsed-1200)],env=env,stdout=f,stderr=f,check=True,timeout=CAP-elapsed-1200)
 clock(stage+' generated checkpoint');return rows(dst)
def summarize(qs):
 ss=[score(q) for q in qs];card=C.summarize(ss);return dict(n=len(qs),card=card,b_median=statistics.median(s['b'] for s in ss),S2_median=statistics.median(s['S2'] for s in ss),E8_median=statistics.median([s['E8'] for s in ss if s['E8'] is not None]) if any(s['E8'] is not None for s in ss) else None,missing_E8=sum(s['E8'] is None for s in ss),corner=sum(s['corner'] for s in ss),triple=sum(s['triple'] for s in ss),onset=sum(s['onset'] for s in ss))
def pilot():
 start=time.monotonic();qs=generate('pilot',32,['C0','C1','C2'],136010000);clock('pilot scoring start');by={c:[q for q in qs if q['id']==c] for c in ['C0','C1','C2']};s={c:[score(q) for q in a] for c,a in by.items()};out={c:summarize(a) for c,a in by.items()};tests={};rng=random.Random(136099999)
 for c in ['C1','C2']:
  d=[x['S2']-y['S2'] for x,y in zip(s[c],s['C0'])];observed=sum(d);extreme=sum(sum(x*(1 if rng.getrandbits(1) else -1) for x in d)>=observed for _ in range(9999));p=(extreme+1)/10000;z=out[c];tests[c]=dict(p=p,observed_sum=observed,advance=p<.01 and z['b_median']>=95 and z['E8_median'] is not None and z['E8_median']<=.35 and all(v['hits'][0]>=4 for v in z['card']['structure'].values()))
 elapsed=time.monotonic()-start;remain=CAP-clock('pilot scored checkpoint');projected=elapsed*1.5*2;save('PILOT.json',dict(cells=out,tests=tests,seconds=elapsed,projected_main_validation_seconds=projected,delivery_reserve_seconds=1200,feasible=remain-1200>projected));return tests
if __name__=='__main__':globals()[sys.argv[1]]()
