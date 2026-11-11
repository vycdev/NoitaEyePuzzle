"""TCCHRON2 1309: fixed-work synthetic-only tied warm-start experiment."""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, signal, subprocess, time, unicodedata
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
ROOT=Path(__file__).resolve().parents[1]; G=ROOT/'generated/tc1309'; R=ROOT/'results/tcchron2_1309_20261111'
PR=ROOT/'results/tcties_1301_20261111'; PG=ROOT/'generated/ti1301'
OLD=ROOT/'results/tcladder_1283_20261110/v2'; OG=ROOT/'generated/tq1283/v2'
START=dt.datetime.fromisoformat('2026-11-11T07:29:00+00:00'); LIMIT=12600; PY='/Users/vycdev/eyeloop/venv/bin/python'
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
 if solver:
  assert free>=6*1024**3,'DISK_BELOW_6_GIB'
  assert sum(p.stat().st_size for p in G.rglob('*') if p.is_file())<1024**3,'BULK_OVER_1_GIB'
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

def setup_soft():
 defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals())
 defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
def soft_api(npz):return dict(npz=npz,Path=Path,write=write,violations=violations,**{k:globals()[k]for k in ('evidence','initialise','bootstrap','joint_step','sinkhorn')})
def priority():
 try:os.nice(10)
 except PermissionError:pass
 qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
 if qos:qos(9,0)

def fixed_native():
 text=(ROOT/'generated/tx1307/search.cpp').read_text()
 assert hashlib.sha256(text.encode()).hexdigest()==read(ROOT/'results/tcchron_1307_20261111/NATIVE_PATCH.json')['derived']['sha256']
 before=text
 text=text.replace('rng.seed(stoull(argv[5]));','bool fixed=cap<=0;long long work=fixed?llround(-cap):0;long long every=max(1LL,work/8);rng.seed(stoull(argv[5]));')
 text=text.replace('while(elapsed()<cap){','while(fixed?iterations<work:elapsed()<cap){')
 text=text.replace('bestwhen=elapsed();','bestwhen=fixed?iterations:elapsed();').replace('certwhen=elapsed();','certwhen=fixed?iterations:elapsed();')
 text=text.replace('if(now-lastlog>=30.){','if(fixed?(iterations%every==0||iterations==work):now-lastlog>=30.){')
 text=text.replace('save(argv[3],bk,full,iterations,accepted,restarts,now,bestwhen);','save(argv[3],bk,full,iterations,accepted,restarts,fixed?iterations:now,bestwhen);\n   if(fixed)save(string(argv[3])+".cp"+to_string(iterations),bk,full,iterations,accepted,restarts,iterations,bestwhen);')
 text=text.replace('elapsed(),bestwhen);return 0;','fixed?iterations:elapsed(),bestwhen);return 0;')
 assert text!=before
 (G/'search.cpp').write_text(text)
 child(['clang++','-O3','-std=c++17',G/'search.cpp','-o',G/'search'],'compile',120)
 dump('NATIVE_PATCH',dict(base=pin(ROOT/'generated/tx1307/search.cpp'),derived=pin(G/'search.cpp'),binary=pin(G/'search'),fixed_mode='negative cap specifies exact proposals; checkpoint every one-eighth of work; native file clock fields encode proposal index for bitwise reproducibility; real duration in child receipts',assertions_enabled=True))

def setup():
 priority();clock('stage0_before',solver=True)
 dump('START',dict(utc=START.isoformat(),hard_seconds=LIMIT,free_bytes=shutil.disk_usage(ROOT).free,workers=2,synthetic_only=True,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),owned=['scripts/tc1309*','generated/tc1309','results/tcchron2_1309_20261111','notes/TCCHRON2_20261111.md','notes/IDEAS.md','research map outputs'],allowlist='Exact1307/1301/1283 code,pins,synthetic packets and public source pins; pending ledger only. No lane2/lane3/longjob paths, Eye data or private fixture.'))
 verified=[]
 old=ROOT/'results/tcchron_1307_20261111'
 for pp in read(old/'RESTORE.json')['pins']+read(old/'RESTORE.json')['public_bodies']:
  assert pin(ROOT/pp['path'])==pp;verified.append(pp)
 for pp in read(old/'FREEZE.json')['sources']:
  assert pin(ROOT/pp['path'])==pp;verified.append(pp)
 for lang in ('en','fi'):
  for ext in ('bin','npz'):
   src=ROOT/f'generated/tx1307/lm_{lang}.{ext}';shutil.copyfile(src,G/src.name)
  assert pin(G/f'lm_{lang}.bin')['sha256']==next(x['table']['sha256']for x in read(old/'RESTORE.json')['language_tables']if x['language']==lang)
  for folder in ('inputs','answers'):
   src=ROOT/f'generated/tx1307/{folder}/p29_{lang}.json';shutil.copyfile(src,G/folder/src.name)
 for arm in ('TRUE','DETECTED'):shutil.copyfile(ROOT/f'generated/tx1307/ties/{arm}.json',G/'ties'/(arm+'.json'))
 dump('RESTORE',dict(status='PASS',pins=verified,LMs=[pin(G/f'lm_{l}.bin')for l in ('en','fi')]))
 fixed_native()
 p=read(PG/'inputs/roundtrip0.json');ans=read(PG/'answers/roundtrip0.json');p['ties']=read(G/'ties/TRUE.json')['groups'];stem=G/'tmp/roundtrip'
 native_input(p,str(stem)+'.in');Path(str(stem)+'.warm').write_text(' '.join(map(str,ans['key']['q']+sum(ans['key']['T'],[]))))
 child([G/'search',str(stem)+'.in',G/'lm_en.bin',str(stem)+'.out','0','1309001',str(stem)+'.warm'],'roundtrip',15)
 out=parse(str(stem)+'.out');assert out['plaintext']==ans['plaintext']and certificate(p,out['key'],out['plaintext'])
 bad=[r[:]for r in out['plaintext']];g=next(g for g in p['ties']if len(g)>1);b,t=g[-1];bad[b][t]=(bad[b][t]+1)%27
 assert violations(bad,p['ties'])>0 and not certificate(p,out['key'],bad)
 dump('ROUNDTRIP',dict(status='PASS',characters=1027,broken_tie_rejected=True,all_native_proposals_assert_ties=True))
 for lang in ('fi','en'):
  for frac in (.25,.1,0):
   for arm in ('NONE','TRUE','SHUFFLED','DETECTED'):
    for seed in (1309001,1309002):prepare_dev(f'{lang}_{int(frac*100)}_{arm}_{seed}',lang,frac,arm,seed)
 for tag,seed in [('positive1',1309001),('repeat1',1309001),('positive2',1309002),('positive3',1309003),('prefix1',1309001),('cal1',1309001),('cal2',1309001)]:prepare_dev(tag,'en',.75,'TRUE',seed)
 # Freeze the clean1307 shuffled ties before graded calls; confirm no wrong
 # supplied-letter propagation even in the shuffled controls.
 checks=[]
 for pp in sorted((G/'inputs').glob('*SHUFFLED*.json')):
  p=read(pp);a=read(G/'answers'/(pp.stem+'.json'));pr=propagated(p)
  wrong=sum(x is not None and x!=y for rr,tt in zip(pr['crib'],a['plaintext'])for x,y in zip(rr,tt));assert wrong==0
  checks.append(dict(tag=pp.stem,wrong_propagated=wrong))
 dump('CLEAN_SHUFFLE',dict(rows=checks,status='PASS'))
 dump('PRECALIBRATION',dict(utc=utc(),prefix_steps=20,chrono_steps=10,proposals=100000,calibrate_once=True,seeds=[1309001,1309002,1309003],success='>=1007/1027 AND legal all-nine physical replay satisfying crib and arm ties',stage1='At least2of3 TRUE seeds; one prefix-only seed1309001. Failure stops all lower stages.',stage2a='EN/FI25,10,0; NONE/TRUE/cleanSHUFFLED;2seeds warm only',stage2b='FI25 and EN25 NONE/TRUE2seeds; lift=one more passing seed OR median correct+150',stage3='SHUFFLED2 on lifted cells, same lift rule; TRUE10 then0, stop first rung without pass; at lowest TRUE pass DETECTED2 plus shuffled-corpus TRUE null; time permitting',source=pin(Path(__file__)),smoother=pin(ROOT/'scripts/tc1309_soft.py')))
 clock('stage0_setup_checkpoint')

def warm(tag,counts,prefix_only=False):
 p=read(G/'inputs'/(tag+'.json'));stem=G/'outputs'/tag;native_input(p,str(stem)+'.in');setup_soft()
 from tc1309_soft import prepare
 paths=prepare(propagated(p),stem,min(480,counts['prefix_steps']*(2 if prefix_only else 1)),counts['chrono_steps']*(2 if not any(x is not None for rr in p['crib']for x in rr)else 1),p['seed'],soft_api(np.load(G/f'lm_{p["language"]}.npz')),prefix_only)
 candidates=[]
 for label,soft in paths:
  wp=str(stem)+'.'+label+'.warm';op=str(stem)+'.'+label+'.initial'
  child([G/'search','--round',soft,wp],tag+'_'+label+'_round',30)
  child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',op,'0',str(p['seed']),wp],tag+'_'+label+'_initial',15)
  out=parse(op);assert legal(out['key'],29)and not violations(out['plaintext'],p['ties']);candidates.append((out['objective'],label,wp,out))
 _,label,wp,initial=max(candidates,key=lambda z:z[0]);write(str(stem)+'.warm.json',dict(selected=label,candidates=[dict(label=z[1],objective=z[0],reader_hits=z[3]['reader_hits'],lm=z[3]['lm'])for z in candidates],**initial))
 return wp

def solve(tag,mode):
 def interrupted(*_):raise TimeoutError('OWN_CONTROLLER_TERMINATED')
 signal.signal(signal.SIGTERM,interrupted)
 priority();clock('solve_before',solver=True,tag=tag,mode=mode);beg=time.monotonic()
 counts=dict(prefix_steps=20,chrono_steps=10,proposals=100000)if mode=='cal'else read(R/'WORK.json')
 wp=warm(tag,counts,mode=='prefix');stem=G/'outputs'/tag;p=read(G/'inputs'/(tag+'.json'))
 if mode!='warm':
  child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.native',str(-counts['proposals']),str(p['seed']),wp],tag+'_native',max(1,LIMIT-clock('native_budget')-180))
  out=parse(str(stem)+'.native')
 else:out=read(str(stem)+'.warm.json')
 assert legal(out['key'],29)and not violations(out['plaintext'],p['ties'])
 out.update(certificate=certificate(p,out['key'],out['plaintext']),seconds=time.monotonic()-beg,mode=mode)
 write(G/'outputs'/(tag+'.json'),out)
 clock('solve_checkpoint',tag=tag,seconds=out['seconds'])

def batch(tags,mode='full'):
 assert len(tags)<=2;clock('batch_before',solver=True,tags=tags,mode=mode);cs=[]
 try:
  for tag in tags:
   clock('controller_launch',solver=True,tag=tag)
   fd=(G/'outputs'/(tag+'.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',__file__,'solve',tag,mode],stdout=fd,stderr=subprocess.STDOUT);event('CONTROLLERS',dict(event='launch',tag=tag,pid=c.pid));cs.append((tag,c,fd,beg))
  for tag,c,fd,beg in cs:
   rc=c.wait(timeout=max(1,LIMIT-clock('controller_deadline')-120));fd.close();event('CONTROLLERS',dict(event='reap',tag=tag,pid=c.pid,returncode=rc,reaped=True));assert rc==0,(tag,rc,(G/'outputs'/(tag+'.log')).read_text()[-2000:])
 finally:
  for tag,c,fd,beg in cs:
   if c.poll()is None:c.terminate();c.wait(timeout=15)
   fd.close()
 dump('SEAL_'+'_'.join(tags),dict(utc=utc(),outputs=[pin(G/'outputs'/(t+'.json'))for t in tags],native_and_checkpoints=[pin(pp)for t in tags for pp in sorted((G/'outputs').glob(t+'.native*'))],warm_and_smoother=[pin(G/'outputs'/(t+suffix))for t in tags for suffix in ('.warm.json','.smoother.json')]))
 clock('batch_checkpoint',tags=tags)

def calibrate():
 clock('calibration_before');batch(['cal1','cal2'],'cal')
 samples=[]
 for tag in ('cal1','cal2'):
  sm=read(G/'outputs'/(tag+'.smoother.json'));o=read(G/'outputs'/(tag+'.json'))
  rr=[json.loads(x)for x in (R/'CHILDREN.jsonl').read_text().splitlines()];native=next(r['seconds']for r in rr if r.get('tag')==tag+'_native'and r['event']=='reap')
  samples.append(dict(tag=tag,prefix_seconds=sm['prefix_seconds'],chrono_seconds=sm['chrono_seconds'],native_seconds=native,rounding_and_overhead=o['seconds']-sm['seconds']-native))
 # Conservative paired timing calibration, once. Counts stay frozen thereafter.
 ps=max(1,min(480,round(60/(max(s['prefix_seconds']for s in samples)/20))))
 cs=max(1,min(480,round(60/(max(s['chrono_seconds']for s in samples)/10))))
 overhead=max(s['rounding_and_overhead']for s in samples)
 proposals=round((1200-120-overhead)/(max(s['native_seconds']for s in samples)/100000))
 work=dict(prefix_steps=ps,chrono_steps=cs,proposals=proposals,target_seconds=1200,samples=samples,utc=utc(),calibration='Two identical concurrent fixed-work samples, counts calibrated once with maximum phase timings; no answer grading; freeze all future calls. Prefix-only uses twice the prefix work.',native=pin(G/'search.cpp'),source=pin(Path(__file__)),smoother=pin(ROOT/'scripts/tc1309_soft.py'))
 dump('WORK',work);clock('calibration_checkpoint');print(json.dumps(work),flush=True)

def grade(tags):
 rows=[]
 for tag in tags:
  p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(tag+'.json'));o=read(G/'outputs'/(tag+'.json'));w=read(G/'outputs'/(tag+'.warm.json'));sm=read(G/'outputs'/(tag+'.smoother.json'))
  def correct(text):return sum(x==y for rr,tt in zip(a['plaintext'],text)for x,y in zip(rr,tt))if text is not None else None
  def metrics(out):
   cert=certificate(p,out['key'],out['plaintext']);assert not violations(out['plaintext'],p['ties'])
   return dict(correct=correct(out['plaintext']),names_correct=sum(x==y for x,y in zip(a['key']['q'],out['key']['q'])),certificate=cert,reader_hits=out['reader_hits'],lm=out['lm'],objective=out['objective'])
  checkpoints=[dict(phase='warm',proposals=0,**metrics(w))]
  for pp in sorted((G/'outputs').glob(tag+'.native.cp*'),key=lambda z:int(z.name.split('.cp')[-1])):
   cp=parse(pp);checkpoints.append(dict(phase='anneal',proposals=cp['proposals'],**metrics(cp)))
  checkpoints.append(dict(phase='final',proposals=o['proposals'],**metrics(o)))
  mt=metrics(o);assert mt['certificate']==o['certificate'];assert abs(lm_score(o['plaintext'],p['language'])-o['lm'])<1e-7
  rows.append(dict(tag=tag,language=p['language'],arm=p['arm'],fraction=p['fraction'],seed=p['seed'],mode=o['mode'],known=sum(x is not None for rr in p['crib']for x in rr),propagated=sum(x is not None for rr in propagated(p)['crib']for x in rr),**mt,success=mt['certificate']and mt['correct']>=1007,warm_correct=correct(w['plaintext']),smoother_correct=correct(sm['plaintext']),warm_selected=w['selected'],warm_names_correct=metrics(w)['names_correct'],true_lm=lm_score(a['plaintext'],p['language']),seconds=o['seconds'],smoother_seconds=sm['seconds'],checkpoints=checkpoints))
 dump('GRADE_'+'_'.join(tags),dict(rows=rows));return rows

def repeat():
 clock('repeat_before');assert clock('stage0_budget')<1800
 batch(['positive1','repeat1'])
 comparisons=[]
 for suffix in ('.native','.warm.json','.prefix.soft.txt','.chronological.soft.txt','.prefix.warm','.chronological.warm'):
  x=(G/'outputs'/('positive1'+suffix)).read_bytes();y=(G/'outputs'/('repeat1'+suffix)).read_bytes()
  assert x==y,('NOT_REPRODUCIBLE',suffix);comparisons.append(dict(suffix=suffix,sha256=hashlib.sha256(x).hexdigest(),bytes=len(x)))
 dump('REPRODUCIBILITY',dict(status='PASS',seed=1309001,bitwise_equal=True,comparisons=comparisons,seconds=[read(G/'outputs'/(t+'.json'))['seconds']for t in ('positive1','repeat1')],no_answer_grading=True))
 clock('stage0_checkpoint');print('REPRODUCIBLE PASS',flush=True)

def positive():
 clock('stage1_before');batch(['positive2','positive3']);batch(['prefix1'],'prefix')
 rows=grade(['positive1','positive2','positive3','prefix1']);passed=sum(r['success']for r in rows if r['mode']=='full')
 dump('STAGE1',dict(status='PASS'if passed>=2 else'FAIL_STOP',passes=passed,seeds=3,rows=rows,repeat_not_a_seed=True));clock('stage1_checkpoint',passes=passed);print(json.dumps(read(R/'STAGE1.json')),flush=True)

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='setup':setup()
 elif mode=='calibrate':calibrate()
 elif mode=='solve':solve(sys.argv[2],sys.argv[3])
 elif mode=='repeat':repeat()
 elif mode=='positive':positive()
