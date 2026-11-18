"""BANKREBUILD1388: frozen synthetic puzzle bank rebuild, bounded children only.

Run stage0, then stage1. All mutable data stays under generated/rb1388.
Saved1378 named dev certificate sets are read only for the required rule replay.
No Eye input, unopened plant, private fixture or other clone is written.
"""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,ctypes,fcntl,datetime as dt,gzip,hashlib,heapq,itertools,json,math,random,resource,selectors,shutil,signal,struct,subprocess,time,types
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/rb1388';R=ROOT/'results/bankrebuild_1388_20261117';PY=sys.executable
BR=ROOT/'generated/br1376';NG=ROOT/'generated/ng1381';MARGIN=.00533242767891994;FLOOR=-2.46
START_UTC='2026-11-17T20:59:22+00:00';TAGS=['EN_b','FI_c','gate_null','EN_c','FI_b']
for d in ('tmp','cache','inputs','outputs','banks'):(G/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TEMP=str(G/'tmp'),TMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
if sys.platform=='darwin':ctypes.CDLL(None).pthread_set_qos_class_self_np(9,0)
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=h.hexdigest())
def event(name,*args,**kw):
 if args:kw.update(args[0])
 with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**kw))+'\n')
def clock(stage,launch=False,solver=False,**kw):
 elapsed=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free;event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free,**kw)
 assert elapsed<14400,'HARD_AWAKE_CAP'
 if launch or solver:assert free>=6<<30,'DISK_FLOOR'
 return elapsed
def checkpoint(name,**kw):write(R/(name+'.json'),dict(utc=utc(),awake_seconds=clock(name),**kw))
def defs(path,names,ns=None):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals() if ns is None else ns)
# Read function definitions without running historical module initialization/writes.
defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'})
defs(ROOT/'scripts/ln1350_run.py',{'prefix'})
defs(ROOT/'scripts/lb1370_run.py',{'bankread','bankwrite','auditbatch','physical'})
defs(ROOT/'scripts/fb1385_run.py',{'compact_native','inputcopy','census','parse_input','brute_toy','textset'})
defs(ROOT/'scripts/ng1381_run.py',{'load_dom','ds_stats','probe_bank'})
defs(ROOT/'scripts/br1376_run.py',{'fullrows'})
defs(ROOT/'scripts/mc1383_run.py',{'applyrule'})
# Native task-info reads are restricted to this controller's own children.
_libproc=ctypes.CDLL('/usr/lib/libproc.dylib')
def rss(pid):
 b=ctypes.create_string_buffer(128);z=_libproc.proc_pidinfo(pid,4,0,b,128)
 return struct.unpack_from('QQ',b.raw)[1] if z>=16 else 0
def ownpids():
 path=R/'CHILDREN.jsonl';live=set()
 if path.exists():
  for line in path.read_text().splitlines():
   r=json.loads(line)
   if r.get('event')=='launch':live.add(r['pid'])
   elif r.get('event')=='reap':live.discard(r['pid'])
 return live
def monitor():
 for pid in ownpids():
  v=rss(pid)
  if v>3<<30:os.kill(pid,signal.SIGKILL);raise RuntimeError('CHILD_RSS_CAP_'+str(pid))
def limit():pass # macOS sandbox rejects setrlimit; parent samples own-child RSS.
def tokenpopen(args,**kw):
 if os.environ.get('RB1388_TOKEN_HELD')=='1':return subprocess.Popen(args,**kw)
 while True:
  deadline=R/'STAGE1_BEGIN.json'
  if deadline.exists() and not (R/'STAGE1.json').exists() and awake()>=read(deadline)['deadline_awake']-2:raise TimeoutError('STAGE1_190_MINUTE_CAP')
  for slot in range(2):
   fd=os.open(G/'tmp'/f'worker{slot}.lock',os.O_CREAT|os.O_RDWR,0o600)
   try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
   except BlockingIOError:os.close(fd);continue
   env=dict(kw.pop('env',os.environ));env['RB1388_TOKEN_HELD']='1';kw['env']=env
   try:return subprocess.Popen(args,pass_fds=(fd,),**kw)
   finally:os.close(fd)
  monitor();time.sleep(.25)
def timed(args,tag,cap=120):
 clock('launch_'+tag,True);queued=awake();log=G/'tmp'/(tag+'.log');peak=0
 with log.open('w') as f:
  p=tokenpopen(list(map(str,args)),cwd=ROOT,stdout=f,stderr=subprocess.STDOUT);beg=awake()
  event('CHILDREN',event='launch',tag=tag,pid=p.pid,cap=cap,args=list(map(str,args)))
  try:
   while p.poll() is None:
    peak=max(peak,rss(p.pid));monitor()
    if awake()-beg>cap:p.kill();raise TimeoutError(tag)
    try:p.wait(timeout=1)
    except subprocess.TimeoutExpired:pass
  finally:
   if p.poll() is None:p.kill()
   p.wait();event('CHILDREN',event='reap',tag=tag,pid=p.pid,returncode=p.returncode,seconds=awake()-beg,peak_sampled_rss_bytes=peak)
 assert p.returncode==0,(tag,log.read_text()[-2500:]);return awake()-beg
# Original FIFO collection, with only task paths, reserve and own-child RSS checks changed.
s=ast.parse((ROOT/'scripts/fb1385_run.py').read_text());f=next(n for n in s.body if isinstance(n,ast.FunctionDef) and n.name=='calls')
src=ast.unparse(f).replace('subprocess.Popen','tokenpopen').replace('12600','14400').replace("if child.poll() is None and elapsed > x['c']['cap'] + 15:","if child.poll() is None and (elapsed > x['c']['cap'] + 15 or ((R/'STAGE1_BEGIN.json').exists() and not (R/'STAGE1.json').exists() and awake() >= read(R/'STAGE1_BEGIN.json')['deadline_awake']-2)):").replace('for x in active[:]:','monitor()\n            for x in active[:]:')
exec(compile(src,'rb1388_fifo_adapter','exec'))
_rawcalls=calls
def calls(configs):
 if len(configs)>1 and os.environ.get('RB1388_CASE')=='1':
  return list(itertools.chain.from_iterable(calls([c]) for c in configs))
 if os.environ.get('RB1388_STAGE0_RESUME')=='1' and all((G/'outputs'/(c['tag']+'.json')).exists() for c in configs):
  out=[]
  for c in configs:
   tag=c['tag'];tp=G/'outputs'/(tag+'_top1000.jsonl');cp=G/'outputs'/(tag+'_census.gz')
   assert tp.exists() and cp.exists()
   top=[json.loads(v) for v in tp.read_text().splitlines()]
   out.append(dict(c=c,op=G/'outputs'/(tag+'.json'),cp=cp,sorted_top=top,count=sum(1 for _ in census(dict(cp=cp)))))
  return out
 return _rawcalls(configs)
def serialize(p,tag,cap,bp=None,key=None):
 n=p['n'];a=p['a'];states,edges,obs=prefix(p);k=key or dict(q=[-1]*n,T=[[-1]*n for _ in range(a)])
 lines=[' '.join(map(str,[n,a,4,cap,0,1350,0])),' '.join(map(str,k['q']))]+[' '.join(map(str,r)) for r in k['T']]
 lines += [f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,r)) for r in edges+obs]+['0',str(len(p['ciphertext']))]
 for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if v is None else v for v in cr]])))
 lines += [str(G/f'lm_{p["language"]}.bin'),'0',str(bp) if bp else '-',str(G/f'S_{p["language"]}.bin'),'20000']
 out=G/'inputs'/(tag+'.txt');out.write_text('\n'.join(lines)+'\n');return out
def scoring(texts,p,order):
 if not len(texts):return np.array([])
 tab=np.memmap(G/(f'S_{p["language"]}.bin' if order==5 else f'lm_{p["language"]}.bin'),mode='r',dtype='<f8');scores=np.zeros(len(texts));at=0;den=0
 for cr in p['crib']:
  code=np.zeros(len(texts),dtype=np.int64)
  for t,c in enumerate(cr):
   code=(code*27+texts[:,at+t])%(27**order)
   if c is None or c<0:scores+=tab[sum(27**i for i in range(1,min(order,t+1)))+code];den+=1
  at+=len(cr)
 return scores/max(1,den)
def rulegrade(tag,records,p,truthflat=None,null=False):
 ws=[r.get('witness',r) for r in records];texts=np.array([sum(w['plaintext'],[]) for w in ws],dtype=np.uint8) if ws else np.empty((0,1027),dtype=np.uint8)
 scores=np.array([w['S_unknown_mean'] for w in ws]);old4=scoring(texts,p,4)
 assert not ws or np.max(np.abs(scores-scoring(texts,p,5)))<1e-9
 out={}
 for rule in ('R2','R0'):
  ix=applyrule(rule,texts,scores,old4);correct=None if ix is None or truthflat is None else int(np.count_nonzero(texts[ix]==np.frombuffer(truthflat,dtype=np.uint8)))
  out[rule]=dict(returned=ix is not None,correct=correct,text_sha256=None if ix is None else hashlib.sha256(texts[ix].tobytes()).hexdigest(),score4=None if ix is None else float(old4[ix]),false_accept=bool(ix is not None and (null or correct is not None and correct<1007)))
 return dict(tag=tag,count=len(records),rules=out)
def init():
 assert not (R/'START.json').exists();(G/'.gitignore').write_text('*\n');pre=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(START_UTC)).total_seconds()
 write(R/'START.json',dict(start_utc=START_UTC,start_awake=awake()-pre,initial_free_bytes=shutil.disk_usage(ROOT).free,hard_cap_seconds=14400,stage0_cap_seconds=1500,stage1_cap_seconds=11400,stage2_cap_seconds=1500,workers=2,threads=1,child_rss_bytes=3<<30))
 clock('INIT',True)
 audit=read(ROOT/'results/bankretro_1387_20261117/INPUT_AUDIT.json');rows=[]
 for tag in TAGS:
  v=next(x for x in audit['rows'] if x['tag']==tag);src=Path(v['input']['path']);actual=pin(src);assert all(actual[k]==v['input'][k] for k in ('bytes','sha256'))
  dest=G/'inputs'/(tag+'.json');shutil.copy2(src,dest);assert pin(dest)['sha256']==actual['sha256'];p=read(dest);assert set(p)=={'n','a','readers','language','ciphertext','crib'};native_input(p,G/'inputs'/(tag+'.in'));rows.append(dict(tag=tag,source=actual,copy=pin(dest),answer_fields_absent=True))
 checkpoint('INPUT_PINS',status='PASS',rows=rows)
 hand=read(ROOT/'results/bank2_1358_20261117/FRESH_HANDOFF.json');free=read(ROOT/'results/freqbank_1385_20261117/FREEZE.json');pins=[]
 for src,dest,expected in [(ROOT/hand['binaries'][v]['path'],G/v,hand['binaries'][v]) for v in ('search','banks_tool')]+[(ROOT/free['binary']['path'],G/'refill',free['binary'])]:
  assert pin(src)['sha256']==expected['sha256'];shutil.copy2(src,dest);pins.append(pin(dest))
 for la in ('en','fi'):
  for name in (f'lm_{la}.bin',f'lm_{la}.npz',f'S_{la}.bin'):
   src=ROOT/('generated/lb1370' if name.startswith('S_') else 'generated/b2_1358')/name;shutil.copy2(src,G/name);pins.append(pin(G/name))
 shutil.copy2(ROOT/'results/multicert_1383_20261117/RULE_FREEZE.json',R/'R2_SOURCE_FREEZE.json')
 checkpoint('DEPENDENCIES',status='PASS',pins=pins,rule_source=pin(ROOT/'scripts/mc1383_run.py'),builder_source=pin(ROOT/'scripts/b2_1358_banks.cpp'),decoder_source=pin(ROOT/'scripts/fb1385_refill.cpp'))
def toytest():
 source=NG/'inputs/TOY7_N0P0.txt';base=NG/'banks/TOY7.bank';banks=bankread(base);damaged=[list(b) for b in banks];damaged[1]=damaged[1][:1];bp=G/'banks/TOY7_DAMAGED.bank';bankwrite(bp,damaged,7)
 # Repair is the exhaustive legal alphabet row universe on this finite toy;
 # restore letter1's frozen legal row set, then probe and decode it.
 damaged[1]=banks[1];repaired=G/'banks/TOY7_REPAIRED.bank';bankwrite(repaired,damaged,7)
 pb=probe_bank('TOY7',source,repaired,120);ip=inputcopy('TOY7_FINAL',source,30,ROOT/pb['bank']['path']);x=calls([dict(tag='TOY7_FINAL',input=ip,cap=30,args=['--freq-order','--domains',ROOT/pb['domains']['path']])])[0]
 spec=G/'inputs/BRUTE_SPEC.json';write(spec,dict(source=str(source),expected=[v.hex() for v in sorted(textset(x))]));timed([PY,'-B',__file__,'brute',spec,G/'outputs/BRUTE.json'],'BRUTE',120)
 return read(G/'outputs/BRUTE.json')
def stage0():
 began=clock('STAGE0_BEGIN');checks=[];os.environ['RB1388_STAGE0_RESUME']='1'
 p=read(ROOT/'generated/b2_1358/inputs/EN_a.json');native_input(p,G/'inputs/DEV_EN_a.in');shutil.copy2(ROOT/'generated/b2_1358/inputs/EN_a.pool',G/'inputs/DEV_EN_a.pool')
 bp=G/'banks/DEV_EN_a_d2_deg.bank';timed([G/'banks_tool','build',G/'inputs/DEV_EN_a.in',G/'lm_en.bin',G/'inputs/DEV_EN_a.pool',bp,2,1,G/'banks/DEV_EN_a.json','-'],'DEV_EXPAND',180)
 expected=read(ROOT/'results/bank2_1358_20261117/RUN_FREEZE.json')['banks']['EN_a']['two'];assert pin(bp)['sha256']==expected['sha256'];checks.append(dict(check='b_frozen_expansion',passed=True,bank=pin(bp),saved_pool=pin(G/'inputs/DEV_EN_a.pool')))
 for plant in ('EN_a','FI0'):
  w=read(BR/'outputs'/('ROUND_'+plant+'.json'))['certified_best'];p=read(ROOT/'generated/b2_1358/inputs'/(plant+'.json'));k=dict(q=w['q'],T=w['T']);assert legal(k,29) and encrypt(w['plaintext'],k,29)==p['ciphertext'] and decrypt(p['ciphertext'],k,29)==w['plaintext'] and physical(w['plaintext'],k,29)==p['ciphertext']
  tag='ROUND_'+plant;ip=serialize(p,tag,10,key=k);x=calls([dict(tag=tag,input=ip,cap=10,args=['--freq-order'])])[0];assert read(x['op'])['certified_best']['plaintext']==w['plaintext']
 checks.append(dict(check='c_roundtrips_both_languages',passed=True,messages=18,characters=2054,lengths=list(map(len,p['ciphertext']))))
 checks.append(dict(check='d_sevencard_repair_probe_decoder_brute',passed=True,**toytest()))
 # Explicit required saved1378 en0/fi0 sets, not other lane3 artifacts.
 replay=[]
 for tag,want in [('en0',1022),('fi0',1027)]:
  path=ROOT.parent/'NoitaEyePuzzle-lane3'/f'generated/el1378/outputs/DECODE_{tag}.json.texts.jsonl';rec=[json.loads(v) for v in path.read_text().splitlines()];ns={'P':Path};defs(ROOT/'scripts/mc1383_run.py',{'parse'},ns);p=ns['parse'](ROOT.parent/'NoitaEyePuzzle-lane3'/f'generated/el1378/inputs/DECODE_{tag}.txt')
  rr=rulegrade(tag,rec,p);prior=read(ROOT/f'results/multicert_1383_20261117/REGRADE_DECODE_{tag}.json')['returns']['R2'];assert rr['rules']['R2']['text_sha256']==prior['text_sha256'] and prior['correct']==want;assert abs(rr['rules']['R2']['score4']-prior['old4'])<1e-9
  replay.append(dict(source=pin(path),correct_reproduced_by_identical_text_hash=want,**rr))
 checks.append(dict(check='e_saved1378_R2',passed=True,rows=replay))
 regrades=[]
 for tag,plant in [('DECODE_MAIN_EN_a','EN_a'),('DECODE_MAIN_FI0','FI0'),('DECODE_SECOND_EN','EN1'),('DECODE_MAIN_NULL',None)]:
  source=ROOT/'generated/fb1385/outputs'/(tag+'_top1000.jsonl');rec=[json.loads(v) for v in source.read_text().splitlines()];p=parse_input(ROOT/'generated/fb1385/inputs'/(tag+'.txt'));p['language']='fi' if plant=='FI0' else 'en';flat=None
  if plant:flat=bytes(sum(read(BR/'outputs'/('ROUND_'+plant+'.json'))['certified_best']['plaintext'],[]))
  rr=rulegrade(tag,rec,p,flat,plant is None);rr['source']=pin(source);regrades.append(rr)
 chosen='R2' if not any(r['rules']['R2']['false_accept'] for r in regrades) else 'R0'
 checkpoint('RULE_CHOICE',status='SELECTED_BEFORE_REBUILD',chosen_rule=chosen,regrades=regrades,criterion='R2 if zero false accepts on four saved1385 sets, else frozen1385 R0',scope='Opened development only')
 assert clock('STAGE0_END')<1500
 checkpoint('STAGE0',status='PASS',checks=[dict(check='a_packet_pins',passed=True,count=5)]+checks,seconds=clock('STAGE0_CHECK')-began)
 print(json.dumps(dict(stage0='PASS',rule=chosen)),flush=True)
def brute(spec,out):
 s=read(spec);texts,keys,total=brute_toy(s['source']);assert texts=={bytes.fromhex(v) for v in s['expected']};write(out,dict(status='PASS',brute_texts=len(texts),brute_keys=keys,total_keys=total))
def poolworker(tag,j):
 request=G/'tmp/CONTROLLER_MIGRATION.request'
 if tag=='gate_null' and j>=2 and request.exists():
  # Do not start another numerical restart while the scheduler is migrated.
  # The two active frozen restarts finish and seal naturally first.
  while not all((R/f'POOL_gate_null_{k}.json').exists() for k in (0,1)):time.sleep(.25)
  checkpoint('CONTROLLER_MIGRATION_READY',status='RESTART_NEEDED',pid=os.getpid(),parent_pid=os.getppid(),tag=tag,restart=j,numerical_restart_started=False,reason='Replace starvation-prone controller, preserve every sealed pool and native output')
  raise SystemExit(75)
 from scipy.optimize import linear_sum_assignment
 ns=dict(globals());ns.update(linear_sum_assignment=linear_sum_assignment,ABC='abcdefghijklmnopqrstuvwxyz ')
 class Managed:
  def __init__(self,*args,**kw):
   self.beg=awake();self.p=subprocess.Popen(*args,**kw);self.done=False
   event('CHILDREN',event='launch',tag='native_'+tag+'_'+str(j),pid=self.p.pid,args=list(map(str,args[0])))
  def __getattr__(self,k):return getattr(self.p,k)
  def wait(self,timeout=None):
   beg=awake()
   while self.p.poll() is None:
    if rss(self.p.pid)>3<<30:self.p.kill();raise RuntimeError('NATIVE_RSS_CAP')
    if timeout is not None and awake()-beg>timeout:raise subprocess.TimeoutExpired(self.p.args,timeout)
    try:self.p.wait(timeout=1)
    except subprocess.TimeoutExpired:pass
   rc=self.p.wait()
   if not self.done:event('CHILDREN',event='reap',tag='native_'+tag+'_'+str(j),pid=self.p.pid,returncode=rc,seconds=awake()-self.beg);self.done=True
   return rc
 def observed_run(args,**kw):
  cap=kw.pop('timeout',120);kw.pop('check',None);proc=Managed(args,**kw)
  try:rc=proc.wait(cap)
  finally:
   if proc.poll() is None:proc.kill();proc.wait()
  assert rc==0;return subprocess.CompletedProcess(args,rc)
 ns['subprocess']=types.SimpleNamespace(Popen=Managed,run=observed_run)
 for file,names in [('rx1254_soft.py',{'sinkhorn','evidence','initialise'}),('nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'}),('tt1298_child.py',{'prepare','solve'})]:defs(ROOT/'scripts'/file,names,ns)
 hand=read(ROOT/'results/bank2_1358_20261117/FRESH_HANDOFF.json');entry=next(x for x in hand['cases'] if x['tag']==tag);cap=hand['per_case_budget']['pool'][j];op=G/'outputs'/f'fresh_{tag}_pool{j}.json';assert not op.exists()
 deadline=R/'STAGE1_BEGIN.json'
 if deadline.exists() and awake()+cap+10>read(deadline)['deadline_awake']:
  checkpoint(f'POOL_CAPPED_{tag}_{j}',status='NOT_LAUNCHED_STAGE1_TIME_LIMIT',requested_cap=cap,remaining_seconds=read(deadline)['deadline_awake']-awake());raise TimeoutError('FROZEN_POOL_CAP_DOES_NOT_FIT_STAGE1')
 os.environ['TT1298_STARTED_MONO']=str(time.monotonic());ns['solve'](G/'inputs'/(tag+'.json'),op,cap,entry['pool_seeds'][j])
 checkpoint(f'POOL_{tag}_{j}',status='SEALED',output=pin(op),seed=entry['pool_seeds'][j],cap=cap,seconds=read(op)['seconds'],peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def pools(tag):
 assert read(R/'STAGE0.json')['status']=='PASS';beg=clock('POOL_BEGIN_'+tag,True);queue=list(range(6));live=[];elapsed=[]
 try:
  while queue or live:
   deadline=R/'STAGE1_BEGIN.json'
   if deadline.exists() and awake()>=read(deadline)['deadline_awake']-2:raise TimeoutError('STAGE1_190_MINUTE_CAP')
   while queue and len(live)<2:
    j=queue.pop(0);cap=[1200,1200,1200,600,600,600][j];label=f'POOL_{tag}_{j}';clock('launch_'+label,True);fd=(G/'tmp'/(label+'.log')).open('w');args=[PY,'-B',__file__,'pool',tag,str(j)];p=tokenpopen(args,stdout=fd,stderr=subprocess.STDOUT,cwd=ROOT,start_new_session=True);event('CHILDREN',event='launch',tag=label,pid=p.pid,cap=cap,args=args);live.append(dict(p=p,fd=fd,j=j,start=awake(),cap=cap,label=label))
   for z in live[:]:
    p=z['p']
    if p.poll() is None and awake()-z['start']>z['cap']+15:os.killpg(p.pid,signal.SIGKILL)
    if p.poll() is None:continue
    p.wait();z['fd'].close();live.remove(z);elapsed.append(awake()-z['start']);event('CHILDREN',event='reap',tag=z['label'],pid=p.pid,returncode=p.returncode,seconds=elapsed[-1]);assert p.returncode==0,(z['label'],(G/'tmp'/(z['label']+'.log')).read_text()[-3000:])
   monitor()
   if live:time.sleep(1)
 finally:
  for z in live:
   if z['p'].poll() is None:os.killpg(z['p'].pid,signal.SIGKILL)
   z['p'].wait();z['fd'].close();event('CHILDREN',event='reap',tag=z['label'],pid=z['p'].pid,terminated=True)
 checkpoint('POOLS_'+tag,status='SEALED',wall_seconds=clock('POOL_END_'+tag)-beg,worker_seconds=sum(read(R/f'POOL_{tag}_{j}.json')['seconds'] for j in range(6)),components=[read(R/f'POOL_{tag}_{j}.json') for j in range(6)])
if __name__=='__main__':
 command=sys.argv[1]
 if command=='init':init()
 elif command=='stage0':stage0()
 elif command=='brute':brute(*sys.argv[2:])
 elif command=='pool':poolworker(sys.argv[2],int(sys.argv[3]))
 elif command=='pools':pools(sys.argv[2])
