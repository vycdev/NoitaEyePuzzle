"""One-worker BLANKSEEDS practice-puzzle experiment; no actual puzzle inputs."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,shutil,struct,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];SRC=Path(__file__).resolve().parent;R=SRC;G=ROOT/'generated/bs1368';OLD=ROOT/'generated/bm1365';PY='/Users/vycdev/eyeloop/venv/bin/python'
if os.environ.get('BS1368_REPLAY_ROOT'):
 replay=Path(os.environ['BS1368_REPLAY_ROOT']).resolve()
 assert replay.is_relative_to(ROOT/'generated/bs1368/replays'),'Replay storage must be under generated/bs1368/replays.'
 R=replay/'receipts';G=replay/'bulk';R.mkdir(parents=True,exist_ok=True)
 for folder in ('inputs','outputs','tmp','cache'):(G/folder).mkdir(parents=True,exist_ok=True)
 if not (R/'START.json').exists():
  (R/'START.json').write_text(json.dumps(dict(start_utc=dt.datetime.now(dt.timezone.utc).isoformat(),start_awake=time.clock_gettime(time.CLOCK_UPTIME_RAW),cap_seconds=10800,stage0_cap_seconds=2100,one_worker=True,synthetic_only=True),indent=2)+'\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def event(name,**x):
 with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x),allow_nan=False)+'\n')
def pin(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=h.hexdigest())
def clock(stage,launch=False):
 elapsed=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free
 event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free)
 assert elapsed<10800,'THREE_HOUR_CAP'
 if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed
def timed(args,tag,cap):
 elapsed=clock('before_'+tag,True);assert elapsed+cap<10800,'CHILD_WOULD_EXCEED_HARD_CAP';beg=awake();child=None;expired=False
 with (G/'tmp'/(tag+'.log')).open('w') as fd:
  try:
   child=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT,cwd=ROOT)
   event('CHILDREN',event='launch',tag=tag,pid=child.pid,cap=cap,args=list(map(str,args)))
   while child.poll() is None:
    remaining=cap-(awake()-beg)
    if remaining<=0:expired=True;child.kill();break
    try:child.wait(timeout=min(30,remaining))
    except subprocess.TimeoutExpired:print(json.dumps(dict(progress=tag,awake_seconds=round(awake()-beg,1))),flush=True)
  finally:
   if child is not None:
    if child.poll() is None:child.kill()
    child.wait();event('CHILDREN',event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=awake()-beg,timed_out=expired)
 assert child.returncode==0,(tag,(G/'tmp'/(tag+'.log')).read_text()[-4000:])
 clock('after_'+tag);return dict(seconds=awake()-beg,returncode=child.returncode)
def checkpoint(stage,**x):write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**x))
def defs(path,names):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
def common():
 defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
 defs(ROOT/'scripts/tq1283_replay.py',{'physical'})
 defs(ROOT/'scripts/ln1350_run.py',{'prefix','decode','asout'})
 import numpy as np
 globals()['np']=np
 defs(ROOT/'scripts/pf1360_common.py',{'tables_for','assess'});globals()['_TABLES']={}
def serialize(plant,tag,cap,toy=False,limit=0):
 p=read(OLD/'inputs'/(plant+'.json'));n=p['n'];a=p['a'];states,edges,obs=prefix(p)
 k=read(OLD/'states/tiny.json')['key'] if toy else dict(q=[-1]*n,T=[[-1]*n for _ in range(a)])
 if toy:k=dict(q=[-1]*3+k['q'][3:],T=[k['T'][0],[-1]*n,[-1]*n])
 lines=[' '.join(map(str,[n,a,4,cap,limit,1350,0])),' '.join(map(str,k['q']))]
 lines+=[' '.join(map(str,row)) for row in k['T']]
 lines+=[f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,row)) for row in edges+obs]+['0',str(len(p['ciphertext']))]
 for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
 lines+=[str(G/f'lm_{p["language"]}.bin'),str(int(toy))]
 ip=G/'inputs'/(tag+'.txt');ip.write_text('\n'.join(lines)+'\n');return ip
def setup():
 clock('stage0_start');common();oldpins=read(ROOT/'results/fullblank_1367_20261117/PINS.json');pins=[]
 # The task forbids opening portfolio_1360. Inherit its recorded FREEZE hash,
 # then verify every used dependency and LM table directly against 1367 pins.
 for old in oldpins['pins']:
  p=ROOT/old['path'] if not Path(old['path']).is_absolute() else Path(old['path'])
  if str(p).startswith(str(ROOT/'scripts')) or str(p).startswith(str(OLD)) or str(p).startswith(str(ROOT/'generated/fb1367/lm_')):
   assert pin(p)['sha256']==old['sha256'];pins.append(pin(p))
 for lang in ('en','fi'):
  for ext in ('bin','npz'):shutil.copyfile(ROOT/f'generated/fb1367/lm_{lang}.{ext}',G/f'lm_{lang}.{ext}')
 for source,out in (('bs1368_refill.cpp','refill'),('bs1368_grade.cpp','grade')):
  timed(['clang++','-O3','-std=c++17','-I',ROOT/'scripts',SRC/source,'-o',G/out],'build_'+out,120)
 write(R/'PINS.json',dict(inherited_freeze_sha256='4f4cc24f9833e34b7b02fb7bf4e2b0a7630eba97527bc2c3a692922fba01da56',freeze_base_commit='a2b702ed6',threshold=-2.46,protected_freeze_not_opened=True,pins=pins,builds=[pin(G/'refill'),pin(G/'grade')]))
 for plant in ('en0','fi0','en1','fi1'):
  p=read(OLD/'inputs'/(plant+'.json'));ans=read(OLD/'answers'/(plant+'.json'));assert legal(ans['key'],29,27) and physical(ans['plaintext'],ans['key'],29)==p['ciphertext'] and decrypt(p['ciphertext'],ans['key'],29,27)==ans['plaintext']
  (G/'inputs'/(plant+'_truth.txt')).write_text(' '.join(map(str,sum(ans['plaintext'],[])))+'\n')
 p=read(OLD/'inputs/fi0.json');k=read(ROOT/'results/blankmax_1365_20261117/fi0_k27_0_WRONG_KEY.json')['key'];text=decrypt(p['ciphertext'],k,29,27);rule=assess(p,dict(key=k,plaintext=text),-2.46)
 assert rule['certified'] and rule['exact_reencrypt'] and not rule['accepted'] and abs(rule['suffix_mean']+2.730924)<.0000005
 checkpoint('SETUP',status='PASS',round_trips=4,saved_wrong_text_rule=rule)
def toy():
 common();clock('stage0_toy');p=read(OLD/'inputs/tiny.json');reference=read(ROOT/'generated/fb1367/outputs/TOY_NEW.json');original=read(ROOT/'generated/fb1367/outputs/TOY_ORIGINAL.json')
 def texts(data):return {tuple(map(tuple,t)) for flat in data['solutions'] if (t:=decrypt(p['ciphertext'],decode(flat,7,3),7,3)) is not None}
 expected=texts(reference);assert expected==texts(original) and len(expected)==1
 records=[]
 for tag,opts in [('TOY_DEFAULT',[]),('TOY_SEED1',['--seed','1']),('TOY_SEED2',['--seed','1368']),('TOY_SEED3',['--seed','4294967295']),('TOY_LM',['--order','lm'])]:
  ip=serialize('tiny',tag,120,toy=True);op=G/'outputs'/(tag+'.json');timed([G/'refill',ip,op,'keys',*opts],tag,130);d=read(op)
  assert d['status']=='ALL' and texts(d)==expected,(tag,'TOY_SET_MISMATCH')
  records.append(dict(tag=tag,status=d['status'],distinct_texts=len(texts(d)),nodes=d['nodes']))
 assert read(G/'outputs/TOY_DEFAULT.json')['solutions']==reference['solutions'],'DEFAULT_ORDER_CHANGED'
 checkpoint('TOY',status='PASS',original_prefix_keys=len(original['solutions']),physical_texts=1,all_five_sets_equal=True,default_solution_order_identical=True,rows=records)
def diagnosis():
 common();clock('stage0_diagnosis');ans=read(OLD/'answers/fi0.json');truth=sum(ans['plaintext'],[]);wrongall=set(range(1027));wrongany=set();rowsall=set(range(27));rowsany=set();namesall=set(range(29));namesany=set();count=0;first=None
 stream=ROOT/'generated/fb1367/outputs/FI0_CHECK.json.texts.jsonl'
 with stream.open() as f:
  for line in f:
   w=json.loads(line)['witness'];first=first or w;bad={i for i,(x,y) in enumerate(zip(sum(w['plaintext'],[]),truth)) if x!=y};wrongall&=bad;wrongany|=bad
   rows={x for x in range(27) if w['T'][x]!=ans['key']['T'][x]};names={r for r in range(29) if w['q'][r]!=ans['key']['q'][r]};rowsall&=rows;rowsany|=rows;namesall&=names;namesany|=names;count+=1
 assert count==24574
 ip=serialize('fi0','DIAG_FIRST',30,limit=1);op=G/'outputs/DIAG_FIRST.json';dp=G/'outputs/DIAG_FIRST.decisions.txt'
 timed([G/'refill',ip,op,'keys','--decision-log',dp],'DIAG_FIRST',40);got=read(op);assert got['certified_best']['plaintext']==first['plaintext']
 departure=None
 for line in dp.read_text().splitlines():
  depth,v,y,arm=map(int,line.split());p=v//58;r=v%29;inv=v%58>=29
  if p>27:continue
  row=ans['key']['q'] if p==27 else [(x+1)%29 for x in ans['key']['T'][p]];target=row.index(r) if inv else row[r]
  if (target==y)!=(arm==0):departure=dict(depth=depth,permutation=p,cell=r,inverse=inv,chosen_value=y,arm=arm,true_value=target);break
 assert departure
 result=dict(count=count,position_index='zero-based concatenation of nine texts',always_wrong_positions=sorted(wrongall),ever_wrong_positions=sorted(wrongany),always_wrong_rows=sorted(rowsall),ever_wrong_rows=sorted(rowsany),always_wrong_names=sorted(namesall),ever_wrong_names=sorted(namesany),first_departure=departure,parameter_use='none; open development answer diagnosis only')
 write(R/'DIAGNOSIS.json',result);checkpoint('STAGE0',status='PASS',diagnosis=result)
def grade(plant,tag,ip,files):
 report=G/'outputs'/(tag+'_GRADE.json');truth=G/'inputs'/(plant+'_truth.txt')
 timed([G/'grade',ip,truth,report,*files],tag+'_grade',600);d=read(report)
 # Cross-check the first evaluator row with the unchanged Python rule.
 p=read(OLD/'inputs'/(plant+'.json'));size=p['n']*(p['a']+1)+sum(map(len,p['ciphertext']))
 sample=None
 for f in files:
  with Path(f).open('rb') as fd:raw=fd.read(16+size*4)
  if raw:
   values=list(struct.unpack('<'+'i'*size,raw[16:]));n=p['n'];a=p['a'];key=dict(q=values[:n],T=[values[n+x*n:n+(x+1)*n] for x in range(a)]);off=n*(a+1);text=[]
   for ct in p['ciphertext']:text.append(values[off:off+len(ct)]);off+=len(ct)
   sample=assess(p,dict(key=key,plaintext=text),-2.46);break
 if sample:
  import csv
  with Path(str(report)+'.csv').open() as f:row=next(csv.DictReader(f))
  assert sample['certified'] and sample['exact_reencrypt'] and abs(sample['suffix_mean']-float(row['suffix_mean']))<1e-10 and sample['accepted']==bool(int(row['accepted']))
 event('GRADES',tag=tag,plant=plant,**d,report=pin(report),per_text=pin(str(report)+'.csv'),unchanged_assess_sample=sample);return d
def grader_check():
 common();timed(['clang++','-O3','-std=c++17','-I',ROOT/'scripts',SRC/'bs1368_grade.cpp','-o',G/'grade'],'rebuild_grade',120);checks=[]
 for plant in ('en0','fi0','en1','fi1'):
  ans=read(OLD/'answers'/(plant+'.json'));k=ans['key'];values=k['q']+sum(k['T'],[])+sum(ans['plaintext'],[]);bp=G/'outputs'/(plant+'_KNOWN.bin');bp.write_bytes(struct.pack('<dQ',0,1)+struct.pack('<'+'i'*len(values),*values));ip=serialize(plant,plant+'_KNOWN',1)
  d=grade(plant,plant+'_KNOWN',ip,[bp]);assert d['best_correct']==1027 and d['true_text_seen'] and d['distinct_texts']==1;checks.append(dict(plant=plant,**d))
 checkpoint('GRADER_CHECK',status='PASS',rows=checks)
 pins=read(R/'PINS.json');pins['builds']=[pin(G/'refill'),pin(G/'grade')];write(R/'PINS.json',pins)
def run(plant,tag,cap,opts=(),control=False):
 common();ip=serialize(plant,tag,cap);op=G/'outputs'/(tag+'.json');bp=G/'outputs'/(tag+'.witnesses.bin')
 binary=ROOT/'generated/fb1367/refill' if control else G/'refill'
 args=[binary,ip,op,'keys',*opts];args+=[] if control else ['--binary-log',bp]
 child=timed(args,tag,cap+15);data=read(op)
 if control:
  with bp.open('wb') as dst:
   stream=Path(str(op)+'.texts.jsonl')
   if stream.exists():
    with stream.open() as f:
     for line in f:
      r=json.loads(line);k=r['witness'];values=k['q']+sum(k['T'],[])+sum(k['plaintext'],[]);dst.write(struct.pack('<dQ',r['seconds'],r['key_visit'])+struct.pack('<'+'i'*len(values),*values))
 d=grade(plant,tag,ip,[bp]);assert d['distinct_texts']==data['distinct_texts'];summary={k:v for k,v in data.items() if k not in ('solutions','root_domains','best','certified_best')};summary.update(tag=tag,plant=plant,cap=cap,options=list(opts),control=control,child=child,grade=d,witnesses=pin(bp));event('CALLS',**summary)
 print(json.dumps(dict(finished=tag,**d)),flush=True);return dict(tag=tag,plant=plant,input=str(ip),binary=str(bp),grade=d)
SEEDS=[136800001,136800002,136800003,136800004,136800005,136800006,136800007,136800008]
def stage1():
 clock('stage1_start');write(R/'PILOT_FREEZE.json',dict(seeds=SEEDS,seed_cap=120,lm_cap=960,control_cap=960,threshold=-2.46,selection='one accepted distinct text per arm across all calls; >=2 abstain; zero none',binary=pin(G/'refill'),control=pin(ROOT/'generated/fb1367/refill'),grade_binary=pin(G/'grade'),finnish_control='1367 fi0 120 seconds already on record; not rerun',neighborhood='exact set of wrong positions relative to open development answer'))
 calls=[];arms={}
 # Run the requested arms with no adaptation inside an arm.
 for arm in ('seeded','lm','control'):
  arms[arm]={}
  for plant in ('en0','fi0') if arm!='control' else ('en0',):
   group=[]
   if arm=='seeded':
    for seed in SEEDS:group.append(run(plant,f'{arm}_{plant}_{seed}',120,['--seed',str(seed)]))
   else:group.append(run(plant,f'{arm}_{plant}',960,['--order','lm'] if arm=='lm' else [],control=arm=='control'))
   calls+=group;arms[arm][plant]=grade(plant,arm+'_'+plant+'_ARM',group[0]['input'],[c['binary'] for c in group]);checkpoint('PILOT_PROGRESS',arms=arms,calls=calls)
 control=arms['control']['en0']['best_correct'];winning=[]
 for arm in ('seeded','lm'):
  en=arms[arm]['en0'];fi=arms[arm]['fi0']
  if en['decoder_correct']>=1007 or (fi['decoder_correct']>=1007 and control<.96*1027):winning.append(arm)
 winner=winning[0] if winning else None
 checkpoint('STAGE1',status='GO' if winner else 'STOP',winner=winner,arms=arms,solver_call_budget_seconds=4800,calls=calls)
 return winner
def stage2():
 s=read(R/'STAGE1.json');arm=s['winner'];assert arm;clock('stage2_start');results={}
 frozen=read(R/'PILOT_FREEZE.json');assert pin(G/'refill')==frozen['binary'] and pin(G/'grade')==frozen['grade_binary'];assert SEEDS==frozen['seeds']
 assert pin(OLD/'inputs/null_en0.json')['sha256']==read(R/'NULL_PRECHECK.json')['input']['sha256']
 checkpoint('STAGE2_FREEZE',winner=arm,binary=frozen['binary'],grade_binary=frozen['grade_binary'],seeds=SEEDS if arm=='seeded' else None,caps=[120]*8 if arm=='seeded' else [960],threshold=-2.46,selection=frozen['selection'],inputs=[pin(OLD/'inputs'/(p+'.json')) for p in ('en1','fi1','null_en0')],model_settings_unchanged=True)
 # Exact 1365 shuffled-suffix null is copied, never rebuilt from a new choice.
 null=read(OLD/'inputs/null_en0.json');(G/'inputs/null_en0_truth.txt').write_text(' '.join(['-1']*sum(map(len,null['ciphertext'])))+'\n')
 for plant in ('en1','fi1','null_en0'):
  group=[]
  if arm=='seeded':
   for seed in SEEDS:group.append(run(plant,f'S2_{plant}_{seed}',120,['--seed',str(seed)]))
  else:group.append(run(plant,'S2_'+plant,960,['--order','lm']))
  results[plant]=grade(plant,'S2_'+plant+'_ARM',group[0]['input'],[c['binary'] for c in group]);checkpoint('STAGE2_PROGRESS',winner=arm,results=results)
 correct=sum(s['arms'][arm][p]['decoder_correct']>=1007 for p in ('en0','fi0'))+sum(results[p]['decoder_correct']>=1007 for p in ('en1','fi1'))
 passed=correct>=3 and results['null_en0']['accepted_texts']==0
 checkpoint('STAGE2',status='DEV_PASS' if passed else 'DEV_FAIL',winner=arm,correct_plants=correct,results=results)
 if passed:
  checkpoint('FRESH_HANDOFF',status='READY_NOT_RUN',family='L1249 p29 A27 supplied readers 7/16 449/1027 known; all row/name cells blank',arm=arm,binary=pin(G/'refill'),source=pin(SRC/'bs1368_refill.cpp'),seeds=SEEDS if arm=='seeded' else None,caps=([120]*8 if arm=='seeded' else [960]),threshold=-2.46,accept_rule='exact legal all-nine re-encryption; frozen suffix conditional 4gram mean >= -2.46; exactly one distinct accepted text across the arm',fresh_cases='2 EN + 2 FI from unused alias-checked works plus one matched shuffled-suffix null; create input-only packets and seal all answers before running; no fresh cases run here',grading='>=98% per plant plus proven legal ciphertext equivalence for every residual difference and exact all-nine re-encryption; at least 3/4; no accepted readable null',answers='sealed until all decoder outputs sealed; decoder never reads answers',command='Use serialize()/run()/grade() from this task with fresh input-only paths; grade only after all output seals. Freeze aliases, source pins, inputs, answer seals and budget before release.')
def main():
 common()
 command=sys.argv[1]
 if command=='stage0':setup();toy();diagnosis();grader_check()
 elif command=='grader_check':grader_check()
 elif command=='stage1':stage1()
 elif command=='stage2':stage2()
 elif command=='config':
  assert all((SRC/f).is_file() for f in ('bs1368_refill.cpp','bs1368_grade.cpp'))
  print(json.dumps(dict(receipts=str(R),bulk=str(G),source=str(SRC),elapsed=clock('config'),solver_launched=False)))
 else:raise ValueError(command)
if __name__=='__main__':main()
