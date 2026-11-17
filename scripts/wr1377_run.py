"""Timed W4 exact-refill development study; synthetic practice packets only.

Regenerate: python -B scripts/wr1377_run.py init|stage0|stage1|stage2|stage3|replay
All solver and certificate checks are timed, RSS-watched, reaped children.
"""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,ctypes,datetime as dt,hashlib,itertools,json,math,random,resource,shutil,subprocess,time,unicodedata
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/wr1377';R=ROOT/'results/widerefill_1377_20261117'
D=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/hw1321');S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/lb1370')
PY='/Users/vycdev/eyeloop/venv/bin/python';ABC='abcdefghijklmnopqrstuvwxyz ';LIMIT=12600;MARGIN=.00533242768
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09,0)
libproc=ctypes.CDLL('/usr/lib/libproc.dylib')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def pin(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return dict(path=os.path.relpath(p,ROOT),bytes=p.stat().st_size,sha256=h.hexdigest())
def event(name,**x):
 with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x),allow_nan=False)+'\n')
def clock(stage,launch=False):
 e=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free
 event('CLOCK',stage=stage,awake_seconds=e,free_bytes=free);assert e<LIMIT,'HARD_3_5_HOUR_CAP'
 if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return e
def checkpoint(stage,**x):write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**x))
def rss(pid):
 b=ctypes.create_string_buffer(1024)
 return ctypes.c_uint64.from_buffer(b,64).value if libproc.proc_pid_rusage(pid,2,ctypes.byref(b))==0 else 0
def childlimits():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def wave(jobs):
 assert 1<=len(jobs)<=2;live=[]
 try:
  for tag,args,cap in jobs:
   e=clock('launch_'+tag,True);assert e+cap+120<LIMIT
   fd=(G/'tmp'/(tag+'.log')).open('w');beg=awake()
   ch=subprocess.Popen(list(map(str,args)),cwd=ROOT,stdout=fd,stderr=subprocess.STDOUT,preexec_fn=childlimits)
   live.append(dict(tag=tag,ch=ch,fd=fd,beg=beg,cap=cap,peak=0));event('CHILDREN',event='launch',tag=tag,pid=ch.pid,cap=cap,args=list(map(str,args)))
  while live:
   for v in live[:]:
    ch=v['ch'];mem=rss(ch.pid);v['peak']=max(v['peak'],mem);reason=None
    if ch.poll() is None and awake()-v['beg']>v['cap']:reason='TIME_LIMIT'
    if mem>3*1024**3:reason='RSS_3_GIB'
    if reason:ch.kill();v['killed']=reason
    if ch.poll() is None:continue
    ch.wait();v['fd'].close();live.remove(v)
    event('CHILDREN',event='reap',tag=v['tag'],pid=ch.pid,seconds=awake()-v['beg'],returncode=ch.returncode,peak_rss_bytes=v['peak'],killed=v.get('killed'))
    assert ch.returncode==0,(v['tag'],ch.returncode,(G/'tmp'/(v['tag']+'.log')).read_text()[-3000:])
   if live:time.sleep(1)
 finally:
  for v in live:
   if v['ch'].poll() is None:v['ch'].kill()
   v['ch'].wait();v['fd'].close();event('CHILDREN',event='cleanup_reap',tag=v['tag'],pid=v['ch'].pid)
def timed(args,tag,cap):wave([(tag,args,cap)])
def readers(n,a=27):return [n*x//a for x in range(a)]
def legal(key,n,a,law='W4'):
 if len(key['T'])!=a or sorted(key['q'])!=list(range(n)) or key['T'][0]!=list(range(n)):return False
 rs=readers(n,a)
 for x,row in enumerate(key['T']):
  if sorted(row)!=list(range(n)):return False
  moved=sum(r!=v for r,v in enumerate(row))
  if law=='W4' and moved>4:return False
  if law=='L1249' and (moved not in (0,3,4) or (moved==4 and any(row[row[r]]!=r for r in range(n)))):return False
  if any((row[r]+1)%n==rs[x] for r in rs):return False
 return True
def encrypt(text,key,n,a):
 out=[];rs=readers(n,a)
 for row in text:
  deck=key['q'][:];body=[]
  for x in row:
   body.append(deck[rs[x]]);deck=[deck[(y+1)%n] for y in key['T'][x]]
  out.append(body)
 return out
def decode(ct,key,n,a):
 out=[];rs=readers(n,a)
 for row in ct:
  deck=key['q'][:];body=[]
  for g in row:
   pos=deck.index(g)
   if pos not in rs:return None
   x=rs.index(pos);body.append(x);deck=[deck[(y+1)%n] for y in key['T'][x]]
  out.append(body)
 return out
def prefix(p):
 # Shared-prefix trajectory trie. State is the physical deck at that prefix.
 ids={():0};edges=[];obs=[];rs=readers(p['n'],p['a'])
 for ct,cr in zip(p['ciphertext'],p['crib']):
  pref=()
  for t,x in enumerate(cr):
   if x is None:break
   obs.append((ids[pref],rs[x],ct[t]))
   if t+1<len(cr) and cr[t+1] is not None:
    new=(*pref,x)
    if new not in ids:ids[new]=len(ids);edges.append((ids[pref],ids[new],x))
    pref=new
 return len(ids),edges,obs
def serialize(p,tag,cap,key=None,mode='best',width=20000,memory=256<<20):
 n,a=p['n'],p['a'];states,edges,obs=prefix(p);key=key or dict(q=[-1]*n,T=[[-1]*n for _ in range(a)])
 lines=[' '.join(map(str,[n,a,4,cap,0,1377001,0])),' '.join(map(str,key['q']))]+[' '.join(map(str,row)) for row in key['T']]
 lines += [f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,row)) for row in edges+obs]+['0',str(len(p['ciphertext']))]
 for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
 lines += [str(G/f'lm_{p["language"]}.bin'),'0']
 if mode=='best':lines += [str(S/f'S_{p["language"]}.bin'),str(width),str(memory)]
 ip=G/'inputs'/(tag+'.txt');ip.write_text('\n'.join(lines)+'\n');return ip
def packet(tag):return read(G/'inputs'/(tag+'.json'))
def job(plant,tag,cap,key=None,mode='best',law='W4',width=20000,memory=256<<20,p=None,original=False):
 p=p or packet(plant);ip=serialize(p,tag,cap,key,mode,width,memory);op=G/'outputs'/(tag+'.json');assert not op.exists(),tag
 args=[G/('original' if original else 'refill'),ip,op,mode]
 if not original:args.append(law)
 return tag,args,cap+15
def seal(tag):
 op=G/'outputs'/(tag+'.json');z=read(op);stream=Path(str(op)+'.texts.jsonl')
 checkpoint('SEAL_'+tag,output=pin(op),stream=pin(stream) if stream.exists() else None,input=pin(G/'inputs'/(tag+'.txt')),summary={k:v for k,v in z.items() if k not in ('root_domains','deepest_partial','best','certified_best','solutions')})
_MODELS={}
def score(text,p,order=5):
 mk=(p['language'],order)
 if mk not in _MODELS:_MODELS[mk]=np.fromfile(S/f'S_{p["language"]}.bin' if order==5 else G/f'lm_{p["language"]}.bin',np.float64)
 model=_MODELS[mk];total=0.;count=0
 for row,cr in zip(text,p['crib']):
  for t,x in enumerate(row):
   if cr[t] is None:
    k=min(t+1,order);offset=sum(27**j for j in range(1,k));code=0
    for y in row[t-k+1:t+1]:code=27*code+y
    total+=float(model[offset+code]);count+=1
 return total/max(1,count)
def verify(tag,plant):
 p=packet(plant);raw=read(G/'outputs'/(tag+'.json'));s=read(R/('SEAL_'+tag+'.json'))
 assert pin(G/'outputs'/(tag+'.json'))==s['output']
 stream=G/'outputs'/(tag+'.json.texts.jsonl');assert (pin(stream) if stream.exists() else None)==s['stream']
 ans=None if plant.startswith('null') else read(D/'answers'/(plant.split('_p')[0]+'.json'))
 rows=[];seen=set();top=[];total=sum(map(len,p['ciphertext']))
 lines=(G/'inputs'/(tag+'.txt')).read_text().splitlines();givenq=list(map(int,lines[1].split()));givenT=[list(map(int,line.split())) for line in lines[2:2+p['a']]]
 for line in stream.open() if stream.exists() else []:
  z=json.loads(line);w=z['witness'];key=dict(q=w['q'],T=w['T']);text=w['plaintext']
  assert legal(key,p['n'],p['a']) and encrypt(text,key,p['n'],p['a'])==p['ciphertext'] and decode(p['ciphertext'],key,p['n'],p['a'])==text
  assert all(c is None or c==x for cr,row in zip(p['crib'],text) for c,x in zip(cr,row))
  assert all(x<0 or x==y for x,y in zip(givenq,key['q'])) and all(x<0 or x==y for row,out in zip(givenT,key['T']) for x,y in zip(row,out))
  digest=hashlib.sha256(json.dumps(text).encode()).hexdigest();assert digest not in seen;seen.add(digest)
  # Native S is independently replayed for each complete text.
  Svalue=score(text,p);assert abs(Svalue-w['S_unknown_mean'])<1e-10
  lm=score(text,p,4);correct=sum(x==y for r,t in zip(ans['plaintext'],text) for x,y in zip(r,t)) if ans else None
  rec=dict(rank=z['rank'],text_sha256=digest,S=Svalue,lm1360=lm,rule1360_pass=lm>=-2.46,correct=correct)
  rows.append(rec);top.append((Svalue,-z['rank'],rec,text));top.sort(reverse=True,key=lambda x:x[:2]);top=top[:2]
 assert len(rows)==raw['distinct_texts']
 gap=top[0][0]-top[1][0] if len(top)>1 else None;selected=top[0] if top and (gap is None or gap>MARGIN) else None
 returned=selected[2] if selected else None
 # Full returned text stays ignored; compact receipts retain its hash and metrics.
 if selected:write(G/'outputs'/(tag+'_RETURNED.json'),dict(text=[''.join(ABC[x] for x in row) for row in selected[3]],metrics=returned))
 write(G/'outputs'/(tag+'_CERTIFICATES.json'),rows)
 result={k:raw.get(k) for k in ('status','elapsed_seconds','nodes','root_seconds','distinct_texts','deepest_emissions','deepest_fixed_rows','deepest_fixed_names','peak_rss_bytes','index_bytes','catalogue_rows','frontier_cap','frontier_peak','beam_pruned')}
 corrects=[r['correct'] for r in rows if r['correct'] is not None]
 result.update(tag=tag,plant=plant,total=total,known=sum(x is not None for cr in p['crib'] for x in cr),enumeration_finished=raw['status'] in ('ALL','UNSAT'),best_correct=max(corrects,default=None),worst_correct=min(corrects,default=None),returned=returned,abstained=selected is None,S_gap=gap,rule1360_passes=sum(r['rule1360_pass'] for r in rows),all_nine_independently_certified=True,null_clean=(selected is None) if ans is None else None,manual_read_required=bool(selected and ans is None))
 checkpoint('VERIFIED_'+tag,**result);print(json.dumps(result),flush=True)
def init():
 for sub in ('tmp','cache','inputs','outputs'):(G/sub).mkdir(parents=True,exist_ok=True)
 R.mkdir(parents=True,exist_ok=True);(G/'.gitignore').write_text('*\n');assert not (R/'START.json').exists()
 start=dt.datetime.fromisoformat('2026-11-17T15:52:35+00:00');elapsed=(dt.datetime.now(dt.timezone.utc)-start).total_seconds()
 write(R/'START.json',dict(start_utc=start.isoformat(),recorded_utc=utc(),start_awake=awake()-elapsed,free_bytes=shutil.disk_usage(ROOT).free,hard_cap_seconds=LIMIT,workers=2,threads_each=1,rss_limit_bytes=3*1024**3,synthetic_only=True))
 checkpoint('METHOD_FREEZE',status='FROZEN_BEFORE_ANY_DEV_RUN',source=pin(ROOT/'scripts/wr1377_refill.cpp'),original=pin(ROOT/'scripts/ix83_1375_refill.cpp'),builder=pin(ROOT/'scripts/wr1377_build.py'),S=[pin(S/f'S_{la}.bin') for la in ('en','fi')],catalogue='All permutations touching<=4 sites; row0 identity; reader floor(29x/27), reset each message; emit, advance, move',bestfirst='Byte-identical1375/1370 beam and ties; meanS+.35decided_fraction; empty -3.5; topS; abstain top-two gap<=.00533242768',frontier_states=20000,frontier_bytes=256<<20,larger_states=100000,larger_bytes=1<<30,ladder_seed=1377013,stage_caps=[3000,2400,4800,1800],prefix='Exact shared-prefix trie, last known emission needs no outgoing transition',rules1360=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json')['rule'],null='Existing1321 shuffled-text plaintext/key/ciphertext, supply same per-message prefix floors; no new plant',plant_seeds=dict(w4_en0=1321001,w4_en1=1321002,w4_fi0=1321101,w4_fi1=1321102,shuffle=1321501))
 for la in ('en','fi'):shutil.copyfile(D/f'lm_{la}.bin',G/f'lm_{la}.bin')
 for tag in ('w4_en0','w4_en1','w4_fi0','w4_fi1','shuffle'):
  p=read(D/'inputs'/(tag+'.json'));a=read(D/'answers'/(tag+'.json'))
  for fraction in (.75,.5):
   p['crib']=[[x if t<int(len(row)*fraction) else None for t,x in enumerate(row)] for row in a['plaintext']]
   write(G/'inputs'/((('null' if tag=='shuffle' else tag)+f'_p{int(100*fraction)}.json')),p)
 checkpoint('INPUTS',pins=[pin(p) for p in sorted((G/'inputs').glob('*.json'))],hl1334_missing=True,rebuild='Same1321 texts, keys and seeds; floors int(length*fraction), deterministic no resampling',known75=766,known50=511)
def certify_catalogue():
 paths={n:G/f'catalogue{n}.txt' for n in (7,29)}
 toy={tuple(map(int,line.split())) for line in paths[7].open()};brute={r for r in itertools.permutations(range(7)) if sum(x!=y for x,y in enumerate(r))<=4}
 assert toy==brute and len(toy)==407
 z=np.load(D/'moves.npz');expected=set()
 for sites,images in zip(z['sites'],z['images']):
  row=list(range(29))
  for x,y in zip(sites,images):
   if x!=y:row[int(x)]=int(y)
  expected.add(tuple(row))
 actual={tuple(map(int,line.split())) for line in paths[29].open()};assert actual==expected and len(actual)==221474
 checkpoint('CATALOGUE',status='PASS',toy7=407,deck29=221474,exact1321_npz_match=True,moves=pin(D/'moves.npz'))
def toy_prepare():
 n,a=7,4;allrows=[tuple(map(int,line.split())) for line in (G/'catalogue7.txt').open()];rs=readers(n,a)
 banks=[]
 for x in range(a):banks.append([r for r in allrows if all((r[s]+1)%n!=rs[x] for s in rs) and (x!=0 or r==tuple(range(n)))])
 lbanks=[[r for r in bank if sum(r[s]!=s for s in range(n)) in (0,3,4) and (sum(r[s]!=s for s in range(n))!=4 or all(r[r[s]]==s for s in range(n)))] for bank in banks]
 rng=random.Random(1377007);q=list(range(n));rng.shuffle(q);T=[list(bank[0]) for bank in lbanks];key=dict(q=q,T=T)
 text=[[0,1,2,3,1,3,2,0],[2,1,0,3,2,1,3,0]];p=dict(n=n,a=a,language='en',ciphertext=encrypt(text,key,n,a),crib=[row[:4]+[None]*4 for row in text]);write(G/'inputs/toy.json',p)
 given=dict(q=[-1]*n,T=[row if x!=1 else [-1]*n for x,row in enumerate(T)]);write(G/'toy_given.json',given)
 # Exhaustively enumerate every allowed unknown row and every initial naming.
 counts={}
 for law,bank in [('W4',banks[1]),('L1249',lbanks[1])]:
  found=set();tested=0
  for row in bank:
   k=dict(T=[r if x!=1 else list(row) for x,r in enumerate(T)])
   for q in itertools.permutations(range(n)):
    k['q']=list(q);tested+=1
    # Fast known-prefix rejection, independent of the solver's propagation.
    good=True
    for ct,cr in zip(p['ciphertext'],p['crib']):
     deck=list(q)
     for g,x in zip(ct,cr):
      if x is None:break
      if deck[rs[x]]!=g:good=False;break
      deck=[deck[(v+1)%n] for v in k['T'][x]]
     if not good:break
    if good:
     text=decode(p['ciphertext'],k,n,a)
     if text is not None:found.add(tuple(map(tuple,text)))
  write(G/('toy_brute_'+law+'.json'),[list(map(list,t)) for t in sorted(found)]);counts[law]=dict(texts=len(found),key_candidates=tested)
 checkpoint('TOY_BRUTE',status='PASS',counts=counts,seed=1377007,all_names_and_one_active_row_unknown=True)
def toy_check():
 sets={}
 for tag,law in [('toy_W4_dfs','W4'),('toy_W4_best','W4'),('toy_L1249','L1249'),('toy_original','L1249')]:
  raw=read(G/'outputs'/(tag+'.json'));assert raw['status']=='ALL',(tag,raw['status'])
  texts=set()
  for line in (G/'outputs'/(tag+'.json.texts.jsonl')).open():
   w=json.loads(line)['witness'];key=dict(q=w['q'],T=w['T']);p=packet('toy');assert legal(key,7,4,law) and encrypt(w['plaintext'],key,7,4)==p['ciphertext']
   texts.add(tuple(map(tuple,w['plaintext'])))
  assert texts=={tuple(map(tuple,t)) for t in read(G/('toy_brute_'+law+'.json'))};sets[tag]=len(texts)
 checkpoint('TOY',status='PASS',sets=sets,brute_force_equal=True,L1249_no_loss=True)
def roundtrip():
 rows=[]
 for la in ('en','fi'):
  a=read(D/'answers'/('w4_'+la+'0.json'));p=packet('w4_'+la+'0_p50');assert legal(a['key'],29,27)
  assert encrypt(a['plaintext'],a['key'],29,27)==p['ciphertext'] and decode(p['ciphertext'],a['key'],29,27)==a['plaintext']
  z=read(G/'outputs'/('knownkey_'+la+'.json'));assert z['certified_best']['plaintext']==a['plaintext'] and z['distinct_texts']==1
  rows.append(dict(language=la,characters=1027,lengths=list(map(len,a['plaintext']))))
 z=read(G/'outputs/oracle.json');a=read(D/'answers/w4_en0.json');assert z['status']=='ALL' and z['distinct_texts']==1 and z['certified_best']['plaintext']==a['plaintext']
 witness=z['certified_best'];key=dict(q=witness['q'],T=witness['T']);p=packet('w4_en0_p50')
 assert key['T']==a['key']['T'] and legal(key,29,27)
 assert encrypt(witness['plaintext'],key,29,27)==p['ciphertext'] and decode(p['ciphertext'],key,29,27)==witness['plaintext']
 assert abs(score(witness['plaintext'],p)-witness['S_unknown_mean'])<1e-10
 assert read(G/'outputs/oracle_wrong.json')['status']=='UNSAT'
 checkpoint('ROUNDTRIP_ORACLE',status='PASS',roundtrips=rows,oracle_correct=1027,oracle_names_blank=True,wrong_prefix='UNSAT')
def controls_replay():
 timed([PY,'-B',__file__,'roundtrip'],'independent_oracle_S_replay',90)
 timed([PY,'-B',__file__,'sources'],'source_exclusion_replay',60)
def sources():
 # PLANTS identifies frozen packets; answers carry source IDs. Never open fresh rows.
 registry=read(ROOT/'results/heavymove_1321_20261111/PLANTS.json');audit=read(D/'source_audit.json');rows=[]
 training={'en':['PG:74880','PG:74888','PG:74896'],'fi':['PG:11940','PG:36190']}
 for tag in ('w4_en0','w4_en1','w4_fi0','w4_fi1','shuffle'):
  a=read(D/'answers'/(tag+'.json'));plant=next(r for r in registry['plants'] if r['tag']==tag);assert pin(D/'answers'/(tag+'.json'))['sha256']==plant['answer']['sha256']
  assert a['book'] not in sum(training.values(),[])
  title=a['book'].split(':',2)[-1].replace('_',' ')
  if a['book'].startswith('WS:'):assert title.casefold() not in ('seitsemän veljestä','välskärin kertomuksia 1')
  rows.append(dict(tag=tag,source_id=a['book'],seed=a['seed'],title_from_id=title if a['book'].startswith('WS:') else None))
 training_ids=[74880,74888,74896,11940,36190]
 assert all(i in audit['numeric'] for i in training_ids)
 assert all(i not in audit['numeric'] for i in (74922,74926,74939))
 assert all(t in audit['titles'] for t in ('seitseman veljesta','valskarin kertomuksia 1'))
 assert all(t not in audit['titles'] for t in ('tuonelassa matkustanut','sotarukous'))
 checkpoint('SOURCE_ALIAS',status='PASS_PROVIDER_IDS_AND_FI_TITLES',plants=rows,S_training=training,source_audit=pin(D/'source_audit.json'),audit_metadata_files=len(audit['files']),overlapping_IDs=[],training_ids_all_in_preplant_exclusions=True,plant_ids_and_FI_titles_absent_from_preplant_exclusions=True,scope='Exact source IDs and Finnish whole-title aliases;1321 source reservation code rejected previously used normalized titles and numeric aliases. All five S training IDs already belong to1321 preplant exclusions. No new sources fetched; S unchanged.')
def stage0():
 beg=clock('stage0_start');timed(['clang++','-O3','-std=c++17',ROOT/'scripts/wr1377_refill.cpp','-o',G/'refill'],'build',120)
 timed(['clang++','-O3','-std=c++17',ROOT/'scripts/ix83_1375_refill.cpp','-o',G/'original'],'build_original',120)
 checkpoint('BUILD',source=pin(ROOT/'scripts/wr1377_refill.cpp'),binary=pin(G/'refill'),LM=[pin(G/f'lm_{la}.bin') for la in ('en','fi')])
 for n in (7,29):timed([G/'refill','--catalogue',n,'W4',G/f'catalogue{n}.txt'],'catalogue_'+str(n),30)
 timed([PY,'-B',__file__,'certify_catalogue'],'certify_catalogue',120)
 timed([PY,'-B',__file__,'toy_prepare'],'toy_brute',180)
 p=packet('toy');key=read(G/'toy_given.json')
 wave([job('toy','toy_W4_dfs',120,key,mode='dfs'),job('toy','toy_W4_best',120,key,width=0)])
 wave([job('toy','toy_L1249',120,key,mode='dfs',law='L1249'),job('toy','toy_original',120,key,mode='dfs',original=True)])
 timed([PY,'-B',__file__,'toy_check'],'certify_toy',60)
 p=packet('w4_en0_p50');ans=read(D/'answers/w4_en0.json');key=dict(q=[-1]*29,T=ans['key']['T']);wrong=json.loads(json.dumps(p));wrong['crib'][0][0]=(wrong['crib'][0][0]+1)%27
 wave([job('w4_en0_p50','oracle',180,key),job('w4_en0_p50','oracle_wrong',180,key,p=wrong)])
 wave([job('w4_'+la+'0_p50','knownkey_'+la,30,read(D/'answers'/('w4_'+la+'0.json'))['key']) for la in ('en','fi')])
 timed([PY,'-B',__file__,'roundtrip'],'certify_roundtrip',90);timed([PY,'-B',__file__,'sources'],'source_alias',60)
 assert clock('stage0_finish')-beg<3000;checkpoint('STAGE0',status='PASS',seconds=clock('stage0_checkpoint')-beg)
def run_calls(cases,cap,prefix_tag):
 calls=[]
 for offset in range(0,len(cases),2):
  pair=cases[offset:offset+2];wave([job(p,prefix_tag+p,cap) for p in pair])
  for p in pair:seal(prefix_tag+p)
  wave([('verify_'+prefix_tag+p,[PY,'-B',__file__,'verify',prefix_tag+p,p],180) for p in pair])
  calls.extend(read(R/('VERIFIED_'+prefix_tag+p+'.json')) for p in pair)
 return calls
def stage1():
 assert read(R/'STAGE0.json')['status']=='PASS';beg=clock('stage1_start')
 calls=run_calls(['w4_en0_p75','w4_fi0_p75','null_p75'],600,'s1_')
 go=any(z['returned'] and z['returned']['correct']>=1007 for z in calls if not z['plant'].startswith('null'))
 checkpoint('STAGE1',status='COMPLETE',calls=calls,expanded50=go,seconds=clock('stage1_finish')-beg);assert clock('stage1_cap')-beg<2400
def stage2():
 beg=clock('stage2_start');expanded=read(R/'STAGE1.json')['expanded50'];cases=['w4_en0_p50','w4_fi0_p50','null_p50']
 if expanded:cases+=['w4_fi1_p50','w4_en1_p50']
 calls=run_calls(cases,1200 if expanded else 600,'s2_')
 checkpoint('STAGE2',status='COMPLETE',calls=calls,expanded=expanded,comparison1334=dict(en=618,fi=596,certificate=False),seconds=clock('stage2_finish')-beg);assert clock('stage2_cap')-beg<4800
def stage3():
 beg=clock('stage3_start');rng=random.Random(1377013);letters=rng.sample(list(range(1,27)),13)
 checkpoint('LADDER_FREEZE',seed=1377013,supplied13=letters,structural_row0=True,all_names_blank=True)
 jobs=[]
 for la in ('en','fi'):
  ans=read(D/'answers'/('w4_'+la+'0.json'));key=dict(q=[-1]*29,T=[row if x in letters or x==0 else [-1]*29 for x,row in enumerate(ans['key']['T'])]);jobs.append(job('w4_'+la+'0_p50','ladder13_'+la,300,key))
 wave(jobs)
 for la in ('en','fi'):seal('ladder13_'+la)
 wave([('verify_ladder13_'+la,[PY,'-B',__file__,'verify','ladder13_'+la,'w4_'+la+'0_p50'],180) for la in ('en','fi')])
 calls=[read(R/('VERIFIED_ladder13_'+la+'.json')) for la in ('en','fi')]
 eligible=[z for z in read(R/'STAGE2.json')['calls'] if z['status']=='CAPPED' and z['distinct_texts']==0 and z['frontier_cap'] and z['frontier_peak']>=z['frontier_cap']]
 larger=None
 if eligible:
  tag='large_w4_en0_p50';wave([job('w4_en0_p50',tag,900,width=100000,memory=1<<30)]);seal(tag);timed([PY,'-B',__file__,'verify',tag,'w4_en0_p50'],'verify_large',180);larger=read(R/('VERIFIED_'+tag+'.json'))
 checkpoint('STAGE3',status='COMPLETE',ladder=calls,larger=larger,larger_triggered=bool(eligible),seconds=clock('stage3_finish')-beg);assert clock('stage3_cap')-beg<1800
def replay():
 cases=[]
 for f in sorted(R.glob('SEAL_*.json')):
  z=read(f);assert pin(ROOT/z['output']['path'])==z['output'];assert pin(ROOT/z['input']['path'])==z['input']
  if z['stream']:assert pin(ROOT/z['stream']['path'])==z['stream']
  cases.append(f.stem)
 frozen=read(R/'METHOD_FREEZE.json');assert pin(ROOT/'scripts/wr1377_refill.cpp')==frozen['source']
 for p in frozen['S']:assert pin(ROOT/p['path'])==p
 for p in read(R/'INPUTS.json')['pins']:assert pin(ROOT/p['path'])==p
 for p in read(R/'BUILD.json')['LM']:assert pin(ROOT/p['path'])==p
 assert pin(ROOT/'scripts/ix83_1375_refill.cpp')==frozen['original']
 assert pin(G/'refill')==read(R/'BUILD.json')['binary']
 events=[json.loads(line) for line in (R/'CHILDREN.jsonl').open()];launched=[e['pid'] for e in events if e['event']=='launch'];reaped=[e['pid'] for e in events if e['event'] in ('reap','cleanup_reap')];assert [p for p in launched if p not in reaped] in ([],[os.getpid()])
 checkpoint('FINAL_REPLAY',status='PASS',sealed_cases=cases,source_binary_S_unchanged=True,other_children_reaped=True,peak_rss_bytes=max(e.get('peak_rss_bytes',0) for e in events),all_checks_synthetic=True)
def certify_final():timed([PY,'-B',__file__,'replay'],'final_replay',120)
if __name__=='__main__':
 if sys.argv[1]=='verify':verify(*sys.argv[2:])
 else:globals()[sys.argv[1]]()
