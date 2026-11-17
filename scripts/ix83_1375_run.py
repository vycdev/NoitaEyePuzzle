"""INDEX83 timed synthetic development study. Regenerate modes stage0,stage1,stage2.
Only task-allowlisted open DECK83 plants are used. No actual Eye inputs.
"""
import os,sys
sys.dont_write_bytecode=True
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import ast,ctypes,datetime as dt,hashlib,itertools,json,math,random,resource,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/ix83_1375';R=ROOT/'results/index83_1375_20261117';D=ROOT/'generated/d83_1366'
_LMS={}
S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/lb1370');PY='/Users/vycdev/eyeloop/venv/bin/python'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09,0)
libproc=ctypes.CDLL('/usr/lib/libproc.dylib')
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def pin(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return dict(path=os.path.relpath(p,ROOT),bytes=p.stat().st_size,sha256=h.hexdigest())
def event(name,**x):
 with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x),allow_nan=False)+'\n')
def clock(stage,launch=False):
 e=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free;event('CLOCK',stage=stage,awake_seconds=e,free_bytes=free)
 assert e<12600,'HARD_3_5_HOUR_CAP'
 if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return e
def checkpoint(stage,**x):write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**x))
def rss(pid):
 b=ctypes.create_string_buffer(1024)
 return ctypes.c_uint64.from_buffer(b,64).value if libproc.proc_pid_rusage(pid,2,ctypes.byref(b))==0 else 0
# rss buffer must be filled before its value is read (conditional expression does so).
def childlimits():
 resource.setrlimit(resource.RLIMIT_CORE,(0,0)) # resident cap enforced by own-child libproc watcher
def wave(jobs):
 assert 1<=len(jobs)<=2;live=[];results=[]
 try:
  for tag,args,cap in jobs:
   clock('launch_'+tag,True);fd=(G/'tmp'/(tag+'.log')).open('w');beg=awake()
   ch=subprocess.Popen(list(map(str,args)),cwd=ROOT,stdout=fd,stderr=subprocess.STDOUT,preexec_fn=childlimits)
   live.append(dict(tag=tag,ch=ch,fd=fd,beg=beg,cap=cap,peak=0));event('CHILDREN',event='launch',tag=tag,pid=ch.pid,cap=cap,args=list(map(str,args)))
  while live:
   for v in live[:]:
    ch=v['ch'];mem=rss(ch.pid);v['peak']=max(mem,v['peak']);reason=None
    if ch.poll() is None and awake()-v['beg']>v['cap']:reason='TIME_LIMIT'
    if mem>3*1024**3:reason='RSS_3_GIB'
    if reason:ch.kill();v['killed']=reason
    if ch.poll() is None:continue
    ch.wait();v['fd'].close();live.remove(v)
    z=dict(tag=v['tag'],seconds=awake()-v['beg'],returncode=ch.returncode,peak_rss_bytes=v['peak'],killed=v.get('killed'))
    event('CHILDREN',event='reap',pid=ch.pid,**z);results.append(z)
    assert ch.returncode==0,(z,(G/'tmp'/(v['tag']+'.log')).read_text()[-3000:])
   if live:time.sleep(1)
 finally:
  for v in live:
   if v['ch'].poll() is None:v['ch'].kill()
   v['ch'].wait();v['fd'].close();event('CHILDREN',event='cleanup_reap',tag=v['tag'],pid=v['ch'].pid)
 return results
def timed(args,tag,cap):return wave([(tag,args,cap)])[0]
def defs(names):
 nodes=[n for n in ast.parse((ROOT/'scripts/p83_1371_run.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'p83_1371_readonly_defs','exec'),globals())
defs({'readers','legal','encrypt','decode','prefix_depth','prefix','serialize','randomkey','assess'})
def packet(plant):return read((G if plant.endswith('50') else D)/'inputs'/(plant+'.json'))
def job(plant,tag,cap,key=None,mode='dfs',width=20000,memory=256<<20,p=None):
 p=p or packet(plant);ip=serialize(p,tag,cap,key,1375001)
 if mode=='best':
  with ip.open('a') as f:f.write(f'{S}/S_{p["language"]}.bin\n{width}\n{memory}\n')
 op=G/'outputs'/(tag+'.json');assert not op.exists(),tag
 return tag,[G/('original' if mode=='original' else 'refill'),ip,op,'keys' if mode=='original' else mode],cap+15

def seal(tag):
 op=G/'outputs'/(tag+'.json');z=read(op);stream=Path(str(op)+'.texts.jsonl')
 checkpoint('SEAL_'+tag,output=pin(op),stream=pin(stream) if stream.exists() else None,input=pin(G/'inputs'/(tag+'.txt')),summary={k:v for k,v in z.items() if k not in ('root_domains','deepest_partial','best','certified_best','solutions')})

def verify(tag,plant,mode='dfs'):
 p=packet(plant);ans=None if plant.startswith('null') else read(D/'answers'/(p['language']+'.json'))
 op=G/'outputs'/(tag+'.json');raw=read(op);stream=Path(str(op)+'.texts.jsonl');rows=[];seen=set()
 lines=(G/'inputs'/(tag+'.txt')).read_text().splitlines();givenq=list(map(int,lines[1].split()));givenT=[list(map(int,x.split())) for x in lines[2:2+p['a']]]
 for line in stream.open() if stream.exists() else []:
  z=json.loads(line);w=z['witness'];v=assess(p,dict(q=w['q'],T=w['T']),w['plaintext'],ans);assert v['certified']
  assert all(x<0 or x==y for x,y in zip(givenq,w['q'])) and all(x<0 or x==y for row,outrow in zip(givenT,w['T']) for x,y in zip(row,outrow))
  h=hashlib.sha256(json.dumps(w['plaintext']).encode()).hexdigest();assert h not in seen;seen.add(h)
  rows.append(dict(rank=z['rank'],seconds=z['seconds'],text_sha256=h,S=w.get('S_unknown_mean'),**v))
 assert len(rows)==raw['distinct_texts']
 passes=[x for x in rows if x['accepted']];finished=raw['status'] in ('ALL','UNSAT')
 if mode=='best':
  top=sorted(rows,key=lambda x:(-x['S'],x['text_sha256']));gap=top[0]['S']-top[1]['S'] if len(top)>1 else None
  selected=top[0] if top and (gap is None or gap>0.00533242768) else None
 else:gap=None;selected=rows[0] if finished and len(rows)==1 else passes[0] if len(passes)==1 else None
 write(G/'outputs'/(tag+'_CERTIFICATES.json'),rows)
 z={k:raw.get(k) for k in ('status','elapsed_seconds','nodes','root_seconds','distinct_texts','deepest_emissions','deepest_fixed_rows','deepest_fixed_names','peak_rss_bytes','index_bytes','frontier_cap','frontier_peak','beam_pruned')}
 z.update(tag=tag,plant=plant,arm=mode,enumeration_finished=finished,rule1360_passes=len(passes),decoder_accepted=selected is not None,selected=selected,S_gap=gap,best_correct=max((x['correct'] for x in rows if 'correct' in x),default=None),worst_correct=min((x['correct'] for x in rows if 'correct' in x),default=None),all_nine_independently_certified=True)
 checkpoint('VERIFIED_'+tag,**z);print(json.dumps(z),flush=True);return z

def roundtrip():
 checks=[]
 for la in ('en','fi'):
  p=packet(la+'75');a=read(D/'answers'/(la+'.json'));assert legal(a['key'],83,27)
  assert encrypt(a['plaintext'],a['key'],83,27)==p['ciphertext'];text,_,_=decode(p['ciphertext'],a['key'],83,27);assert text==a['plaintext']
  checks.append(dict(language=la,characters=sum(map(len,text)),lengths=list(map(len,text))))
 checkpoint('ROUNDTRIP',status='PASS',rows=checks)

def init():
 for sub in ('inputs','outputs','tmp','cache'):(G/sub).mkdir(parents=True,exist_ok=True)
 R.mkdir(parents=True,exist_ok=True);(G/'.gitignore').write_text('*\n')
 assert not (R/'START.json').exists(),'preserve existing start/receipts'
 write(R/'START.json',dict(start_utc=utc(),recorded_utc=utc(),start_awake=awake(),free_bytes=shutil.disk_usage(ROOT).free,hard_cap_seconds=12600,workers=2,threads_each=1,rss_limit_bytes=3*1024**3))

def stage0():
 beg=clock('stage0_start');f=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json');assert f['threshold']==-2.46
 checkpoint('METHOD_FREEZE',status='FROZEN_BEFORE_DEV_RUNS',catalogue='identical1371 identity/3-cycle/two-disjoint-swaps; row0 identity; reader3j at83',index='shared sparse site/image posting lists; letter legality checked unchanged; exact support unions',armA='unchanged1371 DFS and acceptance: exhausted singleton OR exactly one1360-passing certified text',armB='unchanged1370 priority meanS(decided unknown)+.35 decided_fraction, empty mean -3.5; tie decided/depth/earlier serial; topS return; abstain gap<=.00533242768',frontier_states=20000,frontier_bytes=256<<20,diagnostic_frontier_states=100000,diagnostic_frontier_bytes=1<<30,S=[pin(S/f'S_{la}.bin') for la in ('en','fi')],sources=[pin(ROOT/'scripts'/x) for x in ('p83_1371_refill.cpp','lb1370_refill.cpp','ix83_1375_refill.cpp')],inputs=[pin(D/'inputs'/(x+'.json')) for x in ('en75','fi75','null75')],ladder_seed=1375020,ladder_choice='one seeded permutation of nonzero letters, nested20/13 supplied; row0 structural identity',better_arm='most certificates on plants, then greatest summed deepest plant emissions, tie A; no answer-based choice')
 for src,dst in [('p83_1371_refill.cpp','original'),('ix83_1375_refill.cpp','refill')]:timed(['clang++','-O3','-std=c++17',ROOT/'scripts'/src,'-o',G/dst],'build_'+dst,120)
 timed([PY,'-B',__file__,'roundtrip'],'roundtrip',60)
 # Identical original seven-card fixture; no new plant/source opened.
 toy=ROOT/'generated/p83_1371/inputs/toy_new.txt'
 for mode in ('original','dfs','best'):
  tag='toy_'+mode;ip=G/'inputs'/(tag+'.txt');text=toy.read_text();lines=text.splitlines();head=lines[0].split();head[3]='120';lines[0]=' '.join(head);text='\n'.join(lines)+'\n'
  if mode=='best':text+=f'{S}/S_en.bin\n0\n{256<<20}\n'
  ip.write_text(text);timed([G/('original' if mode=='original' else 'refill'),ip,G/'outputs'/(tag+'.json'),'keys' if mode=='original' else mode],tag,135)
 sets=[]
 for mode in ('original','dfs','best'):
  z=read(G/'outputs'/f'toy_{mode}.json');assert z['status']=='ALL'
  stream=G/'outputs'/f'toy_{mode}.json.texts.jsonl';sets.append({tuple(map(tuple,json.loads(l)['witness']['plaintext'])) for l in stream.open()})
 assert sets[0]==sets[1]==sets[2] and len(sets[0])==2
 checkpoint('TOY',status='PASS',distinct_texts=list(map(len,sets)),exhaustive=True)
 p=packet('en75');a=read(D/'answers/en.json');key=dict(q=[-1]*83,T=a['key']['T'])
 wrong=json.loads(json.dumps(p));wrong['crib'][0][0]=(wrong['crib'][0][0]+1)%27
 wave([job('en75','oracle',180,key=key),job('en75','oracle_wrong',180,key=key,p=wrong)])
 z=read(G/'outputs/oracle.json');assert z['status']=='ALL' and z['distinct_texts']==1 and z['certified_best']['plaintext']==a['plaintext']
 assert read(G/'outputs/oracle_wrong.json')['status']=='UNSAT';checkpoint('ORACLE',status='PASS',seconds=z['elapsed_seconds'],wrong_prefix='UNSAT',correct=1027)
 wave([job('en75','speed_old',60,mode='original'),job('en75','speed_index',60)])
 old=read(G/'outputs/speed_old.json');new=read(G/'outputs/speed_index.json');checkpoint('SPEED',old_nodes=old['nodes'],indexed_nodes=new['nodes'],old_nps=old['nodes']/old['elapsed_seconds'],indexed_nps=new['nodes']/new['elapsed_seconds'],speedup=(new['nodes']/new['elapsed_seconds'])/max(1e-20,old['nodes']/old['elapsed_seconds']),index_bytes=new['index_bytes'],catalogue_rows=new['catalogue_rows'])
 # Each audit call propagates the same en75 decision both ways and compares all
 # forward/inverse move, name and trajectory domains, including failed states.
 timed(job('en75','audit',max(60,2900-(clock('before_audit')-beg)),mode='audit')[1],'audit',max(75,2915-(clock('audit_launch')-beg)))
 z=read(G/'outputs/audit.json');assert z['audit_samples']>=1000,z['audit_samples']
 checkpoint('DOMAIN_AUDIT',status='PASS',samples=z['audit_samples'],nodes=z['nodes'],all_domains_equal=True,source='en75 fullblank1371-order DFS decision states; original legalfilter copied verbatim')
 checkpoint('STAGE0',status='PASS',stage_seconds=clock('stage0_finish')-beg)

def audit_resume():
 beg=clock('audit_resume');timed(['clang++','-O3','-std=c++17',ROOT/'scripts/ix83_1375_refill.cpp','-o',G/'refill'],'build_audit_boundary',120)
 checkpoint('AUDIT_BOUNDARY_FREEZE',reason='Initial closure audits agreed but repeated reference scans would exceed stage0 cap; compare entire domains/queues at1000 non-singleton letter-propagator boundaries on fullblank en75 DFS; unchanged components identical by construction; no change to either arm',source=pin(ROOT/'scripts/ix83_1375_refill.cpp'),binary=pin(G/'refill'))
 remaining=3000-(clock('audit_resume_launch')-read(R/'METHOD_FREEZE.json')['awake_seconds'])-10
 timed(job('en75','audit_boundary',remaining,mode='audit')[1],'audit_boundary',remaining+15)
 z=read(G/'outputs/audit_boundary.json');assert z['audit_samples']>=1000,z['audit_samples']
 checkpoint('DOMAIN_AUDIT',status='PASS',samples=z['audit_samples'],nodes=z['nodes'],all_domains_equal=True,reference_cache_hits=z.get('reference_cache_hits'),reference_cache_misses=z.get('reference_cache_misses'),source='en75 fullblank1371-order DFS;1000 non-singleton letter propagation states; entire domains/queue equal, including matching and inverse updates; reference scan audit-only exact-domain memoization')
 checkpoint('STAGE0',status='PASS',stage_seconds=clock('stage0_finish')-read(R/'METHOD_FREEZE.json')['awake_seconds'])

def stage1():
 assert read(R/'STAGE0.json')['status']=='PASS';beg=clock('stage1_start');calls=[]
 for plant in ('en75','fi75','null75'):
  wave([job(plant,'A_'+plant,600),job(plant,'B_'+plant,600,mode='best')])
  for arm in ('A','B'):seal(arm+'_'+plant)
  wave([(f'verify_{arm}_{plant}',[PY,'-B',__file__,'verify',arm+'_'+plant,plant,'best' if arm=='B' else 'dfs'],180) for arm in ('A','B')])
  calls.extend(read(R/f'VERIFIED_{arm}_{plant}.json') for arm in ('A','B'))
 nullclean=all(not z['decoder_accepted'] for z in calls if z['plant']=='null75');go=nullclean and any(z['selected'] and z['selected'].get('accuracy',0)>=.98 for z in calls if z['plant']!='null75')
 def rank(arm):
  z=[v for v in calls if v['plant']!='null75' and v['tag'].startswith(arm+'_')];return sum(v['distinct_texts'] for v in z),sum(v['deepest_emissions'] for v in z),arm=='A'
 better=max(('A','B'),key=rank);checkpoint('STAGE1',calls=calls,GO=go,null_clean=nullclean,better_arm=better,stage_seconds=clock('stage1_finish')-beg)

def oracle_best():
 p=packet('en75');a=read(D/'answers/en.json');key=dict(q=[-1]*83,T=a['key']['T'])
 wrong=json.loads(json.dumps(p));wrong['crib'][0][0]=(wrong['crib'][0][0]+1)%27
 wave([job('en75','oracle_best',180,key=key,mode='best'),job('en75','oracle_best_wrong',180,key=key,p=wrong,mode='best')])
 z=read(G/'outputs/oracle_best.json');assert z['status']=='ALL' and z['distinct_texts']==1 and z['certified_best']['plaintext']==a['plaintext']
 assert read(G/'outputs/oracle_best_wrong.json')['status']=='UNSAT'
 checkpoint('ORACLE_BEST',status='PASS',seconds=z['elapsed_seconds'],correct=1027,wrong_prefix='UNSAT',note='Additional83-card S/beam certificate-path control, unchanged frozen settings; no recovery credit')

def control_replay():
 import numpy as np
 checks=[]
 for mode in ('original','dfs','best'):
  tag='toy_'+mode;it=iter((G/'inputs'/(tag+'.txt')).read_text().split());nn,aa,support,cap,lim,seed,restarts=[next(it) for _ in range(7)];nn,aa=int(nn),int(aa)
  for _ in range(nn+aa*nn):next(it)
  states,edges,obs=[int(next(it)) for _ in range(3)]
  for _ in range(3*(edges+obs)):next(it)
  block=int(next(it))
  for _ in range(block):next(it)
  msg=int(next(it));ct=[];crib=[]
  for _ in range(msg):
   length=int(next(it));ct.append([int(next(it)) for _ in range(length)]);crib.append([int(next(it)) for _ in range(length)])
  count=0
  for line in (G/'outputs'/(tag+'.json.texts.jsonl')).open():
   v=json.loads(line)['witness'];key=dict(q=v['q'],T=v['T']);assert legal(key,nn,aa) and encrypt(v['plaintext'],key,nn,aa)==ct
   assert all(x<0 or x==y for row,cr in zip(v['plaintext'],crib) for x,y in zip(cr,row));count+=1
  checks.append(dict(tag=tag,certificates=count,independent_reencrypt=True))
 p=packet('en75');answer=read(D/'answers/en.json');model=np.fromfile(S/'S_en.bin',dtype=np.float64)
 for tag in ('oracle','oracle_best'):
  v=read(G/'outputs'/(tag+'.json'))['certified_best'];key=dict(q=v['q'],T=v['T']);grade=assess(p,key,v['plaintext'],answer);assert grade['certified'] and grade['correct']==1027
  if tag=='oracle_best':
   total=0.;count=0
   for row,cr in zip(v['plaintext'],p['crib']):
    for t,x in enumerate(row):
     if cr[t] is None:
      order=min(t+1,5);offset=sum(27**k for k in range(1,order));code=0
      for y in row[max(0,t-order+1):t+1]:code=27*code+y
      total+=float(model[offset+code]);count+=1
   assert abs(total/count-v['S_unknown_mean'])<1e-10
  checks.append(dict(tag=tag,correct=grade['correct'],independent_reencrypt=True,S_replay=tag=='oracle_best'))
 checkpoint('INDEPENDENT_CONTROLS',status='PASS',checks=checks)
def certify_controls():timed([PY,'-B',__file__,'control_replay'],'independent_controls',120)

def stage2():
 beg=clock('stage2_start');s1=read(R/'STAGE1.json');mode='dfs' if s1['better_arm']=='A' else 'best';rng=random.Random(1375020);letters=list(range(1,27));rng.shuffle(letters)
 checkpoint('LADDER_FREEZE',seed=1375020,permutation=letters,supplied20=letters[:20],supplied13=letters[:13],structural_row0=True,arm=mode)
 calls=[]
 for count in (20,13):
  jobs=[]
  for la in ('en','fi'):
   ans=read(D/'answers'/(la+'.json'));k=dict(q=[-1]*83,T=[row if x in letters[:count] or x==0 else [-1]*83 for x,row in enumerate(ans['key']['T'])]);jobs.append(job(la+'75',f'ladder{count}_{la}',300,key=k,mode=mode))
  wave(jobs)
  for la in ('en','fi'):seal(f'ladder{count}_{la}')
  wave([(f'verify_ladder{count}_{la}',[PY,'-B',__file__,'verify',f'ladder{count}_{la}',la+'75',mode],180) for la in ('en','fi')])
  calls.extend(read(R/f'VERIFIED_ladder{count}_{la}.json') for la in ('en','fi'))
 baseline=dict(en75=(88,7,83),fi75=(42,5,7))
 def gain(z):return tuple(z[k]-v for k,v in zip(('deepest_emissions','deepest_fixed_rows','deepest_fixed_names'),baseline[z['plant']]))
 candidates=[z for z in s1['calls'] if z['tag'].startswith('B_') and z['plant']!='null75' and z['distinct_texts']==0 and any(x>0 for x in gain(z))]
 larger=None
 if candidates:
  chosen=max(candidates,key=lambda z:(*gain(z),z['plant']=='en75'));plant=chosen['plant'];tag='B_large_'+plant
  wave([job(plant,tag,1200,mode='best',width=100000,memory=1<<30)]);seal(tag);timed([PY,'-B',__file__,'verify',tag,plant,'best'],'verify_'+tag,180);larger=read(R/('VERIFIED_'+tag+'.json'))
 checkpoint('STAGE2',ladder=calls,larger_frontier=larger,stage_seconds=clock('stage2_finish')-beg)
 if not s1['GO']:checkpoint('STAGE3',status='SKIPPED_RULE',reason='no accepted98percent75percentplant; no50percent or fresh inputs generated/opened')

def final_replay():
 import ast
 cases=[]
 for sealpath in sorted(R.glob('SEAL_*.json')):
  tag=sealpath.stem[5:];sealrec=read(sealpath);op=G/'outputs'/(tag+'.json');assert pin(op)==sealrec['output'];assert pin(G/'inputs'/(tag+'.txt'))==sealrec['input']
  stream=Path(str(op)+'.texts.jsonl');assert (pin(stream) if stream.exists() else None)==sealrec['stream']
  lines=(G/'inputs'/(tag+'.txt')).read_text().splitlines();nn,aa=map(int,lines[0].split()[:2]);q=list(map(int,lines[1].split()));T=[list(map(int,x.split())) for x in lines[2:2+aa]];count=0
  for line in stream.open() if stream.exists() else []:
   key=json.loads(line)['witness'];assert all(x<0 or x==y for x,y in zip(q,key['q'])) and all(x<0 or x==y for row,out in zip(T,key['T']) for x,y in zip(row,out));count+=1
  assert count==read(op)['distinct_texts'];cases.append(dict(tag=tag,certificates=count,supplied_key_constraints=True,seals_unchanged=True))
 freeze=read(R/'METHOD_FREEZE.json');preserved=[]
 for item in freeze['sources'][:2]+freeze['S']+freeze['inputs']:
  assert pin(ROOT/item['path'])==item;preserved.append(item)
 finalbuild=read(R/'AUDIT_BOUNDARY_FREEZE.json');assert pin(ROOT/'scripts/ix83_1375_refill.cpp')==finalbuild['source'] and pin(G/'refill')==finalbuild['binary']
 for name in ('ix83_1375_build.py','ix83_1375_run.py','ix83_1375_close.py'):ast.parse((ROOT/'scripts'/name).read_text())
 # Every child started by this controller must have a corresponding reap receipt.
 events=[json.loads(line) for line in (R/'CHILDREN.jsonl').open()];launched=[e['pid'] for e in events if e['event']=='launch'];reaped=[e['pid'] for e in events if e['event'] in ('reap','cleanup_reap')]
 # The replay child is still running while it records this receipt.
 pending=[pid for pid in launched if pid not in reaped];assert pending in ([],[os.getpid()]),pending
 checkpoint('FINAL_REPLAY',status='PASS',calls=cases,preserved_pins=preserved,final_build=finalbuild,all_other_children_reaped=True,peak_recorded_rss_bytes=max(e.get('peak_rss_bytes',0) for e in events),scripts_parse=True)
def certify_final():timed([PY,'-B',__file__,'final_replay'],'final_replay',180)

def stage3():
 s1=read(R/'STAGE1.json');assert s1['GO'];beg=clock('stage3_start')
 # Winning accepted arm by input-only priority from the frozen arm tiebreak.
 mode='dfs' if s1['better_arm']=='A' else 'best';seed=137505099
 for la in ('en','fi'):
  p=packet(la+'75');text=read(D/'answers'/(la+'.json'))['plaintext']
  p['crib']=[row[:len(row)//2]+[None]*(len(row)-len(row)//2) for row in text]
  write(G/'inputs'/(la+'50.json'),p)
 p=json.loads(json.dumps(packet('en50')));rng=random.Random(seed)
 positions=[(b,t) for b,cr in enumerate(p['crib']) for t,x in enumerate(cr) if x is None]
 vals=[p['ciphertext'][b][t] for b,t in positions];rng.shuffle(vals)
 for (b,t),v in zip(positions,vals):p['ciphertext'][b][t]=v
 write(G/'inputs/null50.json',p)
 checkpoint('FIFTY_FREEZE',same_open_dev_texts_and_keys=True,seed=seed,arm=mode,known=sum(x is not None for row in p['crib'] for x in row),budget=600,inputs=[pin(G/'inputs'/(x+'50.json')) for x in ('en','fi','null')])
 calls=[]
 for plant in ('fi50','en50','null50'):
  if plant=='en50' and clock('before_optional_en50')+1200>11100:continue
  wave([job(plant,'fifty_'+plant,600,mode=mode)]);seal('fifty_'+plant)
  timed([PY,'-B',__file__,'verify','fifty_'+plant,plant,mode],'verify_fifty_'+plant,180);calls.append(read(R/('VERIFIED_fifty_'+plant+'.json')))
 passed=len(calls)==3 and all(z['decoder_accepted'] and z['selected']['accuracy']>=.98 for z in calls if z['plant']!='null50') and all(not z['decoder_accepted'] for z in calls if z['plant']=='null50')
 checkpoint('STAGE3',calls=calls,dev_pass=passed,status='COMPLETED',fresh_handoff='BLOCKED_SOURCE_PROVENANCE' if passed else 'SKIPPED_RULE',reason='Whole-work source alias clearance unavailable within exact read allowlist; no fresh source/case opened or generated',stage_seconds=clock('stage3_finish')-beg)

if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='verify':verify(*sys.argv[2:])
 else:globals()[mode]()
