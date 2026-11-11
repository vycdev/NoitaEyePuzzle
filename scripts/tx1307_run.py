"""TCCHRON1307: timed synthetic-only tied warm-start experiment."""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, signal, subprocess, time, unicodedata
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
ROOT=Path(__file__).resolve().parents[1]; G=ROOT/'generated/tx1307'; R=ROOT/'results/tcchron_1307_20261111'
PR=ROOT/'results/tcties_1301_20261111'; PG=ROOT/'generated/ti1301'
OLD=ROOT/'results/tcladder_1283_20261110/v2'; OG=ROOT/'generated/tq1283/v2'
START=dt.datetime.fromisoformat('2026-11-11T06:45:47+00:00'); LIMIT=12600; PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz '; L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for d in ('tmp','cache','inputs','answers','outputs','ties'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest());tmp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
 with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,solver=False,**kw):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
 event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw));assert elapsed<LIMIT,'THREE_AND_HALF_HOUR_LIMIT'
 if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed
def defs(path,names,ns):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names];assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
base_certificate=certificate
defs(ROOT/'scripts/tq1283_model.py',{'source','Union','lm_score','make'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'parse'},globals())
defs(ROOT/'scripts/ti1301_run.py',{'violations','partition','opening_edges','groups_for','propagated','native_input','build'},globals())
def certificate(p,key,text):return base_certificate(p,key,text) and not violations(text,p['ties'])
def child(args,tag,timeout):
 clock('launch_'+tag,solver=True);beg=time.monotonic();log=G/'tmp'/(tag+'.log')
 with log.open('w')as fd:
  c=subprocess.Popen([str(x)for x in args],stdout=fd,stderr=subprocess.STDOUT);event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,timeout=timeout))
  try:rc=c.wait(timeout=min(timeout,LIMIT-clock('child_deadline')-90))
  except BaseException:c.kill();c.wait();raise
  finally:
   if c.poll()is None:c.kill();c.wait()
   event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
 assert rc==0,(tag,rc,log.read_text()[-1500:]);return rc

def clean_shuffle(groups,p,seed):
 fixed={tuple(c)for g in partition(opening_edges())if len(g)>1 for c in g}
 fixed|={(6,70),(7,83)}
 # Protect the ENTIRE true class of each supplied letter. No shuffled
 # member can receive a propagated supplied letter, even indirectly.
 for g in groups:
  if any(p['crib'][b][t]is not None for b,t in g):fixed.update(map(tuple,g))
 cells=[(b,t)for b,n in enumerate(L)for t in range(n)if(b,t)not in fixed]
 perm=cells[:];random.Random(seed).shuffle(perm);mapping=dict(zip(cells,perm))
 out=sorted([sorted([list(mapping.get(tuple(c),tuple(c)))for c in g])for g in groups],key=lambda g:g[0])
 assert sorted(map(len,out))==sorted(map(len,groups))
 for g in out:
  if any(p['crib'][b][t]is not None for b,t in g):assert g in groups and all(tuple(c)in fixed for c in g)
 assert all(len(g)==1 for g in out if [6,70]in g or [7,83]in g)
 return out

def prepare_dev(tag,lang,fraction,arm,seed):
 p=read(G/'inputs'/f'p29_{lang}.json');ans=read(G/'answers'/f'p29_{lang}.json')
 p['crib']=[[x if t<int(fraction*len(rr))else None for t,x in enumerate(rr)]for rr in ans['plaintext']]
 true=read(G/'ties'/'TRUE.json')['groups']
 groups=partition([])if arm=='NONE'else clean_shuffle(true,p,13070000+(lang=='fi')*1000+int(fraction*100))if arm=='SHUFFLED'else read(G/'ties'/(arm+'.json'))['groups']
 p.update(ties=groups,arm=arm,fraction=fraction,seed=seed); pp=propagated(p)
 write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
 event('INPUTS',dict(tag=tag,input=pin(G/'inputs'/(tag+'.json')),ties_sha256=hashlib.sha256(json.dumps(groups,separators=(',',':')).encode()).hexdigest(),classes=len(groups),profile=dict(collections.Counter(map(len,groups))),known=sum(x is not None for rr in p['crib']for x in rr),propagated=sum(x is not None for rr in pp['crib']for x in rr)))
 return tag

def setup():
 clock('stage0_before',solver=True)
 dump('START',dict(utc=START.isoformat(),hard_seconds=LIMIT,initial_free_bytes=14320000*1024,workers=2,synthetic_only=True,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),owned=['scripts/tx1307*','generated/tx1307','results/tcchron_1307_20261111','notes/TCCHRON_20261111.md','notes/IDEAS.md','data/research-map.json'],allowlist='Exact 1301/1283 committed sources, pins, receipts and synthetic dev packets; public corpus bodies in1283 SOURCES; public1279 S3 geometry only; pending ledger rows. No other-lane paths, Eye ciphertext or private fixture.'))
 dump('SOURCES',read(OLD/'SOURCES.json'))
 defs(ROOT/'scripts/tz1294_run.py',{'restore_check'},globals());restore_check();build()
 assert pin(G/'search.cpp')['sha256']==read(PR/'NATIVE_PATCH.json')['derived']['sha256']
 rows=read(PR/'SUMMARY.json')['rows'];expected=[]
 for r in rows:
  rr=next(x for x in read(PR/('GRADE_positive75.json'if r['tag']=='positive75'else'GRADE_pilot_en_TRUE_pilot_en_SHUFFLED_pilot_fi_TRUE_pilot_fi_SHUFFLED.json'))['rows']if x['tag']==r['tag']);assert rr==r
  expected.append({k:r[k]for k in ('tag','correct','certificate','selected_LM','true_LM')})
 dump('OLD1301_REPLAY',dict(status='PASS',receipt_only=True,rows=expected,no_reruns=True))
 for arm in ('TRUE','DETECTED'):
  groups=read(PG/'ties'/('en_'+arm+'.json'))['groups']
  assert len(groups)==(651 if arm=='TRUE' else 697)
  for lang in ('en','fi'):assert violations(read(G/'answers'/f'p29_{lang}.json')['plaintext'],groups)==0
  write(G/'ties'/(arm+'.json'),dict(groups=groups))
 trips=[]
 for j in range(3):
  # Reuse the authorized 1301 synthetic known-key controls, never a target.
  p=read(PG/'inputs'/f'roundtrip{j}.json');ans=read(PG/'answers'/f'roundtrip{j}.json');p['ties']=read(G/'ties'/'TRUE.json')['groups']
  stem=G/'tmp'/f'key{j}';native_input(p,str(stem)+'.in');Path(str(stem)+'.warm').write_text(' '.join(map(str,ans['key']['q']+sum(ans['key']['T'],[]))))
  child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.out','0','1283',str(stem)+'.warm'],'roundtrip'+str(j),20)
  out=parse(str(stem)+'.out');assert out['plaintext']==ans['plaintext']and certificate(p,out['key'],out['plaintext'])
  trips.append(dict(case=j,correct=1027,certificate=True,tie_violations=0))
 dump('ROUNDTRIPS',dict(status='PASS',rows=trips,characters=3081))
 # All tie sets for all potential rungs are hashed before any graded run.
 for lang in ('fi','en'):
  for frac in (.25,.1,0):
   for arm in ('NONE','TRUE','SHUFFLED','DETECTED'):
    for seed in (1307001,1307002):prepare_dev(f'{lang}_{int(frac*100)}_{arm}_{seed}',lang,frac,arm,seed)
 prepare_dev('positive75','en',.75,'TRUE',1307001)
 p=read(G/'inputs'/'positive75.json');p['crib']=read(G/'answers'/'p29_en.json')['plaintext'];write(G/'tmp'/'whole.json',p)
 setup_soft();from tx1307_soft import chronological
 P,_,_=initialise(p,1307001);Q,_,_=bootstrap(p);npz=np.load(G/'lm_en.npz')
 pt,_,meta=chronological(p,P,Q,[npz[f'lp{i}']for i in range(1,5)],soft_api(npz))
 assert pt==p['crib'];dump('WHOLE_TEXT',dict(status='PASS',correct=1027,**meta))
 # Exercise no-known-letter execution for every arm without answer grading.
 smoke=[]
 for arm in ('NONE','TRUE','SHUFFLED','DETECTED'):
  p=read(G/'inputs'/f'en_0_{arm}_1307001.json');P,_,_=initialise(p,1307001);Q,_,_=bootstrap(p)
  text,_,meta=chronological(p,P,Q,[npz[f'lp{i}']for i in range(1,5)],soft_api(npz));assert violations(text,p['ties'])==0
  smoke.append(dict(arm=arm,**meta))
 dump('ZERO_KNOWN_SMOKE',dict(status='PASS',rows=smoke))
 dump('PROTOCOL',dict(utc=utc(),source=pin(Path(__file__)),smoother=pin(ROOT/'scripts/tx1307_soft.py'),native=pin(G/'search.cpp'),seeds=[1307001,1307002],call_seconds=900,zero_seconds=1500,smoother_seconds=120,positive_seconds=900,version='Narrow L1249, names unknown,p29,A27; unchanged1301 annealer,objective,rounding,certifier',success='>=1007/1027 plus exact legal all-nine independent replay and ties; all residual differences certified equivalent',lift='TRUE has at least one more passing seed OR median correct >= NONE median+150; apply identical rule to SHUFFLED',stage2='Only lifted cells: SHUFFLED2seeds; structural only if same lift rule. Descend lifted languages TRUE2/NONE1 at10 then0, stop first rung with no TRUEpass. Lowest TRUEpass: DETECTED2 plus TRUE shuffle-corpus null1. No fresh cohort.',shuffle='Entire true classes touching supplied letters, opening tree and edit cells protected; only remaining positions permuted. No supplied letter propagates into a shuffled class.',smoother_method='<=60s inherited prefix initialization; full chronological whole-class emission/EM sweeps to120s. Later members forced, backward class scores from previous sweep. All P/Q shared globally; prefix and class candidates exact rounded, then selected by unchanged1301 key objective. Projected intermediate/output text always tied; only exact replay certifies.',inputs=pin(R/'INPUTS.jsonl')))
 clock('stage0_setup_checkpoint');print('SETUP PASS',flush=True)

def setup_soft():
 defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals());defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
def soft_api(npz):return dict(npz=npz,Path=Path,write=write,violations=violations,**{k:globals()[k]for k in ('evidence','joint_relax','initialise','bootstrap','joint_step','sinkhorn')})
def solve(tag,cap):
 beg=time.monotonic();p=read(G/'inputs'/(tag+'.json'));stem=G/'outputs'/tag
 try:os.nice(10)
 except PermissionError:pass
 qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
 if qos:qos(9,0)
 native_input(p,str(stem)+'.in');setup_soft();from tx1307_soft import prepare
 paths=prepare(propagated(p),stem,min(120.,cap-30),p['seed'],soft_api(np.load(G/f'lm_{p["language"]}.npz')))
 assert read(str(stem)+'.smoother.json')['seconds']<=120.,'SMOOTHER_120_SECOND_LIMIT'
 candidates=[]
 for label,soft in paths:
  warm=str(stem)+'.'+label+'.warm';outpath=str(stem)+'.'+label+'.initial'
  child([G/'search','--round',soft,warm],tag+'_'+label+'_round',30)
  vals=list(map(int,Path(warm).read_text().split()));key=dict(q=vals[:29],T=[vals[29+j*29:29+(j+1)*29]for j in range(27)]);assert legal(key,29)
  child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',outpath,'0',str(p['seed']),warm],tag+'_'+label+'_initial',10)
  out=parse(outpath);assert not violations(out['plaintext'],p['ties']);candidates.append((out['objective'],label,warm,out))
 _,label,warm,initial=max(candidates,key=lambda z:z[0]);write(str(stem)+'.warm.json',dict(selected=label,candidates=[dict(label=z[1],objective=z[0],reader_hits=z[3]['reader_hits'],lm=z[3]['lm'])for z in candidates],**initial))
 remaining=cap-(time.monotonic()-beg)-3;assert remaining>0
 child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.native',str(remaining),str(p['seed']),warm],tag+'_native',remaining+1)
 out=parse(str(stem)+'.native');assert legal(out['key'],29)and not violations(out['plaintext'],p['ties'])
 out.update(certificate=certificate(p,out['key'],out['plaintext']),seconds=time.monotonic()-beg,tie_violations=0);write(G/'outputs'/(tag+'.json'),out)

def batch(tags,cap=900):
 assert len(tags)<=2;clock('batch_before',solver=True,tags=tags);assert LIMIT-clock('batch_budget')>cap+200
 cs=[]
 try:
  for tag in tags:
   fd=(G/'outputs'/(tag+'.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',__file__,'solve',tag,str(cap)],stdout=fd,stderr=subprocess.STDOUT);event('CONTROLLERS',dict(event='launch',tag=tag,pid=c.pid,cap=cap));cs.append((tag,c,fd,beg))
  for tag,c,fd,beg in cs:
   rc=c.wait(timeout=max(1,cap+15-(time.monotonic()-beg)));fd.close();event('CONTROLLERS',dict(event='reap',tag=tag,pid=c.pid,returncode=rc,reaped=True));assert rc==0,(tag,rc,(G/'outputs'/(tag+'.log')).read_text()[-2000:])
 finally:
  for tag,c,fd,beg in cs:
   if c.poll()is None:c.terminate();c.wait(timeout=10)
   fd.close()
 dump('SEAL_'+'_'.join(tags),dict(utc=utc(),outputs=[pin(G/'outputs'/(t+'.json'))for t in tags]))
 clock('batch_checkpoint',tags=tags)

def grade(tags):
 rows=[]
 for tag in tags:
  p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'));warm=read(G/'outputs'/(tag+'.warm.json'));sm=read(G/'outputs'/(tag+'.smoother.json'))
  def correct(text):return sum(x==y for rr,tt in zip(ans['plaintext'],text)for x,y in zip(rr,tt))
  cert=certificate(p,out['key'],out['plaintext']);assert cert==out['certificate'];assert abs(lm_score(out['plaintext'],p['language'])-out['lm'])<1e-7
  rows.append(dict(tag=tag,language=p['language'],arm=p['arm'],fraction=p['fraction'],seed=p['seed'],known=sum(x is not None for rr in p['crib']for x in rr),correct=correct(out['plaintext']),names_correct=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q'])),certificate=cert,success=cert and correct(out['plaintext'])>=1007,true_LM=lm_score(ans['plaintext'],p['language']),selected_LM=out['lm'],warm_correct=correct(warm['plaintext']),smoother_correct=correct(sm['plaintext']),warm_selected=warm['selected'],warm_tie_violations=violations(warm['plaintext'],p['ties']),smoother_tie_violations=violations(sm['plaintext'],p['ties']),tie_violations=violations(out['plaintext'],p['ties']),seconds=out['seconds']))
 dump('GRADE_'+'_'.join(tags),dict(rows=rows));return rows
def lift(rows,lang,comparison='NONE',fraction=.25):
 import statistics
 true=[r for r in rows if r['language']==lang and r['arm']=='TRUE'and r['fraction']==fraction];other=[r for r in rows if r['language']==lang and r['arm']==comparison and r['fraction']==fraction]
 return sum(r['success']for r in true)>sum(r['success']for r in other)or statistics.median(r['correct']for r in true)>=statistics.median(r['correct']for r in other)+150
def positive():
 tag='positive75_strict';clock('stage0_positive_before');batch([tag]);r=grade([tag])[0];dump('STAGE0',dict(status='PASS'if r['success']else'FAIL',positive=r));clock('stage0_checkpoint',passed=r['success']);print(json.dumps(r),flush=True)
def pilot():
 assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before');tags=[]
 for lang in ('fi','en'):
  for seed in (1307001,1307002):
   pair=[f'{lang}_25_{arm}_{seed}'for arm in ('NONE','TRUE')];batch(pair);tags+=pair
 dump('PILOT_SEAL',dict(utc=utc(),outputs=[pin(G/'outputs'/(t+'.json'))for t in tags]));rows=grade(tags);lifts={lang:lift(rows,lang)for lang in ('fi','en')}
 dump('STAGE1',dict(rows=rows,lift=lifts));clock('stage1_checkpoint',lift=lifts);print(json.dumps(read(R/'STAGE1.json')),flush=True)
if __name__=='__main__':
 if sys.argv[1]=='setup':setup()
 elif sys.argv[1]=='solve':solve(sys.argv[2],float(sys.argv[3]))
 elif sys.argv[1]=='positive':positive()
 elif sys.argv[1]=='pilot':pilot()
