"""MULTICERT1383: timed, repository-local synthetic puzzle checks and decodes."""
import os,sys
sys.dont_write_bytecode=True
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import pathlib,json,time,datetime as dt,hashlib,shutil,subprocess,struct,itertools,collections,gzip,resource
P=pathlib.Path
ROOT=P(__file__).resolve().parents[1];G=ROOT/'generated/fg1386';R=ROOT/'results/fairgate_1386_20261117'
EL=P('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/el1378');BF=EL.parent/'bfb1374';SROOT=P('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/lb1370');EM=ROOT/'generated/em1379'
REPLAY=os.environ.get('FG1386_REPLAY_ROOT')
if REPLAY:
 replay=P(REPLAY).resolve();assert replay.is_relative_to(ROOT/'generated/fg1386/replays')
 G=replay/'bulk';R=replay/'receipts'
PY='/Users/vycdev/eyeloop/venv/bin/python'
os.environ.update(TMPDIR=str(G/'tmp'),TEMP=str(G/'tmp'),TMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
if sys.platform=='darwin':
 import ctypes
 ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09,0)
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p):return json.loads(P(p).read_text())
def write(p,x):P(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def pin(p):
 p=P(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=h.hexdigest())
def event(name,**x):
 with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,launch=False):
 elapsed=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free
 event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free)
 assert elapsed<12600,'AWAKE_LIMIT'
 if launch:assert free>=6*1024**3,'DISK_FLOOR'
 return elapsed
def check(stage,**x):write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock(stage),**x))
def timed(args,tag,cap):
 assert clock('before_'+tag,True)+cap<12540
 start=awake();expired=False;peak=0;reason=None
 with (G/'tmp'/(tag+'.log')).open('w') as log:
  child=subprocess.Popen(list(map(str,args)),cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
  event('CHILDREN',event='launch',tag=tag,pid=child.pid,args=list(map(str,args)),cap=cap)
  try:
   while child.poll() is None:
    try:child.wait(timeout=min(5,max(.01,cap-(awake()-start))))
    except subprocess.TimeoutExpired:pass
    if child.poll() is None:
     info=ctypes.create_string_buffer(96)
     libproc=ctypes.CDLL('/usr/lib/libproc.dylib')
     count=libproc.proc_pidinfo(child.pid,4,0,info,96)
     if count==96:peak=max(peak,struct.unpack_from('Q',info.raw,8)[0])
     if peak>3*1024**3:reason='RSS_3_GIB';child.kill();break
     if awake()-start>=cap:expired=True;reason='TIMEOUT';child.kill();break
  finally:
   if child.poll() is None:child.kill()
   child.wait()
  info=dict(tag=tag,pid=child.pid,returncode=child.returncode,seconds=awake()-start,watchdog_timeout=expired,stop_reason=reason,peak_sampled_rss_bytes=peak)
  event('CHILDREN',event='reap',**info)
 if child.returncode and not expired:raise RuntimeError((info,(G/'tmp'/(tag+'.log')).read_text()[-3000:]))
 clock('after_'+tag);return info
def parse(path):
 toks=P(path).read_text().split();it=iter(toks)
 def ints(k):return [int(next(it)) for _ in range(k)]
 n,a,support=int(next(it)),int(next(it)),int(next(it));cap=float(next(it));limit,seed,restarts=ints(3)
 q=ints(n);T=[ints(n) for _ in range(a)];states,edges,obs=ints(3);links=[ints(3) for _ in range(edges)];observes=[ints(3) for _ in range(obs)]
 blocked=ints(int(next(it)));ct=[];cr=[]
 for b in range(int(next(it))):z=int(next(it));ct.append(ints(z));cr.append(ints(z))
 return dict(n=n,a=a,support=support,q=q,T=T,states=states,links=links,observes=observes,blocked=blocked,ciphertext=ct,crib=cr,seed=seed,language='fi' if 'fi' in P(path).stem.lower() else 'en')
def packet(plant):return parse((BF if plant=='fi1' else EL)/'inputs'/('PILOT_fi1.txt' if plant=='fi1' else 'TOY.txt' if plant=='toy' else 'DECODE_'+plant+'.txt'))
def records(path):
 p=P(path);return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
def truth(plant):
 src=EL/'outputs'/('ROUND_'+plant+'.json.texts.jsonl')
 if plant=='toy':src=EL/'outputs/TOY_PLANTED_ROWS.json.texts.jsonl'
 return records(src)[0]['witness']
def invert(row):return [row.index(r) for r in range(len(row))]
def legal(w,p,law='L1249'):
 n,a=p['n'],p['a'];rs=[n*x//a for x in range(a)]
 if sorted(w['q'])!=list(range(n)) or w['T'][0]!=list(range(n)):return False
 for x,row in enumerate(w['T']):
  if sorted(row)!=list(range(n)):return False
  if law=='L1249':
   seen=set();cycles=0
   for r in range(n):
    if r not in seen:
     cycles+=1;j=r
     while j not in seen:seen.add(j);j=row[j]
   if n-cycles not in (0,2):return False
  elif sum(r!=v for r,v in enumerate(row))>4:return False
  if any((row[r]+1)%n==rs[x] for r in rs):return False
 return True
def encrypt(text,w,p):
 n=p['n'];rs=[n*x//p['a'] for x in range(p['a'])];out=[]
 for body in text:
  deck=w['q'][:];row=[]
  for x in body:row.append(deck[rs[x]]);deck=[deck[(v+1)%n] for v in w['T'][x]]
  out.append(row)
 return out
def physical(text,w,p):
 n=p['n'];rs=[n*x//p['a'] for x in range(p['a'])];push=[invert([(v+1)%n for v in row]) for row in w['T']];out=[]
 for body in text:
  loc=invert(w['q']);row=[]
  for x in body:row.append(loc.index(rs[x]));loc=[push[x][v] for v in loc]
  out.append(row)
 return out
def verify(w,p,law='L1249'):
 assert legal(w,p,law)
 assert encrypt(w['plaintext'],w,p)==p['ciphertext'] and physical(w['plaintext'],w,p)==p['ciphertext']
 assert all(c<0 or c==x for row,cr in zip(w['plaintext'],p['crib']) for x,c in zip(row,cr))
 return True
def serialize(p,tag,cap=900,width=20000,key=None,limit=0,tracker=False,experiment='frequent',enumlim=0):
 n,a=p['n'],p['a'];k=key or p
 lines=[' '.join(map(str,[n,a,p['support'],cap,enumlim,p['seed'],0])),' '.join(map(str,k['q']))]
 lines+=[' '.join(map(str,row)) for row in k['T']]
 lines+=[f"{p['states']} {len(p['links'])} {len(p['observes'])}"]
 lines+=[' '.join(map(str,row)) for row in p['links']+p['observes']]
 lines+=[str(len(p['blocked'])),' '.join(map(str,p['blocked'])),str(len(p['ciphertext']))]
 for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*cr])))
 lines+=[str(EM/f"lm_{p['language']}.bin"),'0','-',str(SROOT/f"S_{p['language']}.bin"),str(width)]
 track='-'
 if tracker:
  track=G/'inputs'/(tag+'_logtruth.txt');track.write_text(' '.join(map(str,tracker['q']+sum(tracker['T'],[]))))
 lines+=[f'{track} {limit} {experiment}'];path=G/'inputs'/(tag+'.txt');path.write_text('\n'.join(lines)+'\n');return path

def run(p,tag,cap=900,complete=False,dfs=False,retain=False,exe=None,fair=False,**kw):
 out=G/'outputs'/(tag+'.json')
 if out.exists():
  seal=read(R/('SEAL_'+tag+'.json'))
  for f in seal['files']:assert pin(ROOT/f['path'])==f
  return seal
 path=serialize(p,tag,cap=cap,**kw)
 args=[exe or G/'refill',path,out]
 if complete:args+=['--rowbranch','complete']
 if fair:args+=['--fair']
 if dfs:args+=['--dfs']
 if retain:args+=['--retain-all']
 child=timed(args,tag,cap+5);d=read(out)
 if child['watchdog_timeout']:d['status']='CAPPED'
 check('SEAL_'+tag,tag=tag,child=child,files=[pin(path)]+[pin(q) for q in sorted((G/'outputs').glob(tag+'.json*'))],**{k:v for k,v in d.items() if k!='solutions'})
 print(json.dumps(dict(tag=tag,status=d['status'],certificates=d['distinct_texts'],expanded=d['expanded'],depth=d['maximum_depth'],seconds=d['elapsed_seconds'])),flush=True)
 return d


MARGIN=0.00533242767891994;FLOOR=-2.46
_table_cache={}
def table(lang,order):
 import numpy as np
 key=lang,order
 if key not in _table_cache:_table_cache[key]=np.memmap(SROOT/f'S_{lang}.bin' if order==5 else EM/f'lm_{lang}.bin',mode='r',dtype='<f8')
 return _table_cache[key]
def flat(text):return bytes(sum(text,[]))
def batchscore(texts,p,order):
 import numpy as np
 arr=np.asarray(texts,dtype=np.uint8);scores=np.zeros(len(arr));den=0;tab=table(p['language'],order);start=0
 for cr in p['crib']:
  code=np.zeros(len(arr),dtype=np.int64)
  for t,c in enumerate(cr):
   code=(code*27+arr[:,start+t])%(27**order)
   if c is None or c<0:
    k=min(order,t+1);off=sum(27**j for j in range(1,k));scores+=tab[off+code];den+=1
  start+=len(cr)
 return scores/max(1,den)
def applyrule(name,texts,scores,old4):
 import numpy as np
 if not len(scores):return None
 order=np.argsort(-np.asarray(scores),kind='stable');top=int(order[0]);chosen=top;k=order[:20];N=texts.shape[1]
 if name=='R0':ok=len(order)==1 or scores[top]-scores[order[1]]>MARGIN
 elif name=='R1':ok=bool(np.all(np.count_nonzero(texts[k]!=texts[top],axis=1)<=N*.01))
 elif name=='R2':
  sub=texts[k];consensus=np.empty(N,dtype=np.uint8)
  for j in range(N):
   counts=np.bincount(sub[:,j],minlength=27);m=counts.max();consensus[j]=next(x for x in sub[:,j] if counts[x]==m)
  dist=np.count_nonzero(sub!=consensus,axis=1);chosen=int(k[int(np.argmin(dist))]);ok=bool(np.all(np.count_nonzero(sub!=texts[chosen],axis=1)<=N*.02))
 elif name=='R3':
  win=order[np.asarray(scores)[order]>=scores[top]-.05];ok=True
  for begin in range(0,len(win),512):
   if np.any(np.count_nonzero(texts[win[begin:begin+512]]!=texts[top],axis=1)>N*.01):ok=False;break
 else:raise ValueError(name)
 return chosen if ok and old4[chosen]>=FLOOR else None


H=ROOT/'results/multicert_1383_20261117'
def init():
 for folder in ('tmp','cache','inputs','outputs','answers','books'):(G/folder).mkdir(parents=True,exist_ok=True)
 R.mkdir(parents=True,exist_ok=True);assert not (R/'START.json').exists(),'DO_NOT_RESET_CLOCK'
 write(R/'START.json',dict(start_utc=utc(),start_awake=awake(),cap_seconds=12600,free_bytes=shutil.disk_usage(ROOT).free,workers=2,threads=1))
 (G/'.gitignore').write_text('*\n');protocol();source_scope()
def build():
 assert not (R/'BUILD.json').exists(),'DO_NOT_OVERWRITE_FROZEN_BUILD'
 clock('stage0_before',True)
 timed(['clang++','-O3','-std=c++17','-Wno-deprecated-declarations',ROOT/'scripts/fg1386_refill.cpp','-o',G/'refill'],'build',120)
 freeze=read(H/'RULE_FREEZE.json');assert freeze['chosen_rule']=='R2' and freeze['k']==20 and freeze['readability_floor']==FLOOR and freeze['R2_agreement']==.98
 for item in freeze['solver']['tables']:
  path=P(item['path']);path=path if path.is_absolute() else ROOT/path
  assert pin(path)==item
 check('BUILD',source=pin(ROOT/'scripts/fg1386_refill.cpp'),adapter=pin(ROOT/'scripts/mc1383_eval.h'),binary=pin(G/'refill'),rule=pin(H/'RULE_FREEZE.json'),tables=freeze['solver']['tables'],source_base=pin(ROOT/'scripts/mc1383_refill.cpp'))

def replay():
 old=read(H/'STAGE0.json');d=run(packet('en0'),'OFF_REPLAY_en0',cap=1200,limit=old['binary_fixed_node_replay']['expanded'])
 obs=read(G/'outputs/OFF_REPLAY_en0.json.observation.json');meta=records(G/'outputs/OFF_REPLAY_en0.json.certificates.jsonl')
 assert d['status']=='NODE_LIMIT' and obs==old['binary_fixed_node_replay'],(d['status'],obs,old)
 assert meta[0]['text_sha256']==old['first_certificate_sha256']
 check('OFF_REPLAY',status='PASS',observation=obs,first_certificate_sha256=meta[0]['text_sha256'])

def basic():
 start=clock('basic_before');checks=[]
 for plant in ('en0','en1','fi0','fi1'):
  p=packet(plant);w=truth(plant);verify(w,p);d=run(p,'ROUND_'+plant,cap=15,key=w,width=0)
  got=records(G/'outputs'/('ROUND_'+plant+'.json.texts.jsonl'));assert d['distinct_texts']==1 and got[0]['witness']['plaintext']==w['plaintext'];verify(got[0]['witness'],p)
  checks.append(dict(plant=plant,lengths=list(map(len,w['plaintext'])),characters=sum(map(len,w['plaintext']))))
 toy=packet('toy');n,a=toy['n'],toy['a'];rs=[n*x//a for x in range(a)];cats=[]
 for x in range(a):
  rows=[]
  for perm in itertools.permutations(range(n)):
   seen=set();cycles=0
   for v in range(n):
    if v not in seen:
     cycles+=1;j=v
     while j not in seen:seen.add(j);j=perm[j]
   if n-cycles in (0,2) and (x!=0 or list(perm)==list(range(n))) and all((perm[r]+1)%n!=rs[x] for r in rs):rows.append(list(perm))
  cats.append(rows)
 texts=set();keys=0
 for q in itertools.permutations(range(n)):
  if any(v>=0 and v!=z for v,z in zip(toy['q'],q)):continue
  for rows in itertools.product(*cats):
   if any(v>=0 and v!=z for row,prow in zip(rows,toy['T']) for v,z in zip(prow,row)):continue
   keys+=1;out=[];ok=True
   for ct,cr in zip(toy['ciphertext'],toy['crib']):
    deck=list(q);body=[]
    for g,c in zip(ct,cr):
     pos=deck.index(g)
     if pos not in rs:ok=False;break
     x=rs.index(pos)
     if c>=0 and c!=x:ok=False;break
     body.append(x);deck=[deck[(v+1)%n] for v in rows[x]]
    if not ok:break
    out+=body
   if ok:texts.add(bytes(out))
 for complete in (False,True):
  tag='TOY_COMPLETE' if complete else 'TOY_BINARY';d=run(toy,tag,cap=90,width=0,fair=True,complete=complete)
  got={flat(r['witness']['plaintext']) for r in records(G/'outputs'/(tag+'.json.texts.jsonl'))}
  assert d['status']=='ALL' and got==texts,(tag,len(got),len(texts))
  for r in records(G/'outputs'/(tag+'.json.texts.jsonl')):verify(r['witness'],toy)
 check('BASIC',status='PASS',roundtrips=checks,toy_keys=keys,toy_texts=len(texts),fair_binary_complete_brute_equal=True,stage_seconds=clock('basic_after')-start)

def grade(plant,tag,base=None,saved=False):
 import numpy as np
 base=P(base) if base else G;p=packet(plant);null=plant.startswith('null');path=base/'outputs'/(tag+'.json.texts.jsonl')
 if not saved:
  seal=read(R/('SEAL_'+tag+'.json'))
  for item in seal['files']:
   q=P(item['path']);q=q if q.is_absolute() else ROOT/q;assert pin(q)==item
 ws=[r['witness'] for r in records(path)]
 for w in ws:verify(w,p)
 texts=np.array([list(flat(w['plaintext'])) for w in ws],dtype=np.uint8) if ws else np.empty((0,1027),dtype=np.uint8)
 scores=np.array([w['S_unknown_mean'] for w in ws]);old=batchscore(texts,p,4) if ws else np.array([])
 assert not ws or np.max(np.abs(scores-batchscore(texts,p,5)))<1e-10
 meta=records(base/'outputs'/(tag+'.json.certificates.jsonl'));d=read(base/'outputs'/(tag+'.json'))
 ix=applyrule('R2',texts,scores,old)
 selected_files=[]
 if ix is not None:
  jp=G/'outputs'/(tag+'_R2_RETURNED.json');tp=G/'outputs'/(tag+'_R2_RETURNED.txt')
  write(jp,ws[ix]);tp.write_text('\n'.join(''.join('abcdefghijklmnopqrstuvwxyz '[x] for x in row) for row in ws[ix]['plaintext'])+'\n');selected_files=[pin(jp),pin(tp)]
 check('R2_SELECTION_'+tag,returned=ix is not None,files=selected_files,rule=pin(H/'RULE_FREEZE.json'),no_planted_answer_loaded_by_this_call=True,saved_exposed_development=saved)
 wtrue=None if null else truth(plant)
 if wtrue:verify(wtrue,p)
 tr=None if null else np.frombuffer(flat(wtrue['plaintext']),dtype=np.uint8);counts=None if null else np.count_nonzero(texts==tr,axis=1)
 correct=None if ix is None or null else int(counts[ix]);truthhash=None if null else hashlib.sha256(tr.tobytes()).hexdigest();tm=next((r for r in meta if r['text_sha256']==truthhash),None)
 result=dict(plant=plant,tag=tag,certificates=len(meta),texts_saved=len(ws),best_correct=None if not ws or null else int(counts.max()),worst_correct=None if not ws or null else int(counts.min()),truth_S_rank=None if tm is None else 1+sum(r['S']>tm['S']+1e-10 for r in meta),returned=ix is not None,returned_correct=correct,returned_accuracy=None if correct is None else correct/1027,pass98=bool(ix is not None and not null and correct>=1007),S=None if ix is None else float(scores[ix]),old4=None if ix is None else float(old[ix]),null_clean=bool(ix is None or old[ix]<FLOOR) if null else None,status=d['status'],expanded=d['expanded'],depth=d['maximum_depth'],seconds=d['elapsed_seconds'],all_witnesses_legal_independent_pull_push_replay=True,residuals_equivalent=bool(ix is not None and not null),sealed_before_grading=not saved)
 allpath=base/'outputs'/(tag+'.json.alltexts.jsonl')
 if allpath.exists() and not null:
  best,worst,number=0,1027,0
  with allpath.open() as f:
   for line in f:
    t=flat(json.loads(line)['witness']['plaintext']);count=sum(x==y for x,y in zip(t,tr));best=max(best,count);worst=min(worst,count);number+=1
  result.update(best_correct=best if number else None,worst_correct=worst if number else None,accuracy_texts_counted=number)
 else:result['accuracy_texts_counted']=len(ws)
 if ix is not None:
  result['returned_text_sha256']=hashlib.sha256(texts[ix].tobytes()).hexdigest()
 check('GRADE_'+tag,**result);print(json.dumps(result),flush=True)
 return result

def gradeworker():
 grade(sys.argv[2],sys.argv[3],sys.argv[4] if len(sys.argv)>4 else None,len(sys.argv)>4)
def do_grade(plant,tag,base=None):
 args=[PY,ROOT/'scripts/fg1386_run.py','gradeworker',plant,tag]
 if base:args.append(base)
 timed(args,'GRADE_'+tag,120)
 return read(R/('GRADE_'+tag+'.json'))
def rulecheck():
 rows=[]
 for plant,expected in (('en0',1022),('fi0',1027)):
  row=do_grade(plant,'DECODE_'+plant,EL);assert row['returned_correct']==expected
  rows.append(row)
 check('RULE_CHECK',status='PASS',rows=rows,rule=pin(H/'RULE_FREEZE.json'))
def stage0check():
 clock('stage0_after');rows=[read(R/(tag+'.json')) for tag in ('OFF_REPLAY','BASIC','RULE_CHECK')];assert all(x['status']=='PASS' for x in rows)
 elapsed=clock('stage0_final');assert elapsed<=1800
 check('STAGE0',status='PASS',checks=[pin(R/(tag+'.json')) for tag in ('OFF_REPLAY','BASIC','RULE_CHECK')],stage_seconds=elapsed)

def arm():
 name=sys.argv[2];plant='fi1' if name=='C' else 'en1';run(packet(plant),'ARM_'+name,cap=900,fair=name!='C',complete=name=='B')
def diagnostic(plant,tag,complete,fair):
 # This post-seal replay sees the development truth solely for annotation.
 orig=G/'outputs'/(tag+'.json.expansions.jsonl')
 with orig.open() as f:logs=[json.loads(x) for x in itertools.islice(f,128)]
 limit=len(logs)
 dtag='DIAG_'+tag;run(packet(plant),dtag,cap=60,fair=fair,complete=complete,limit=limit,tracker=truth(plant))
 dl=records(G/'outputs'/(dtag+'.json.expansions.jsonl'));keys=['node','depth','letter','cell','inverse','children','frontier','priority','decided','subtree']
 count=min(len(dl),len(logs));assert all(all(a[k]==b[k] for k in keys) for a,b in zip(logs[:count],dl[:count]))
 first=next((r for r in dl if r['truth_rank']>20),None)
 out=dict(truth_first_exit_top20_depth=None if first is None else first['truth_depth'],first_exit=first,compared_prefix=count,diagnostic_limit=limit,rank_definition='historical S/decided/depth priority rank; fair pop additionally balances first-decision expansion counts',censored_no_exit=first is None)
 check('DIAGNOSTIC_'+tag,**out);return out

def stage1finish():
 start=read(R/'STAGE1_START.json')['awake_seconds'];clock('stage1_before_grade');rows=[]
 # Every official arm is already sealed before any accuracy grading.
 check('STAGE1_SEALED',seals=[pin(R/('SEAL_ARM_'+x+'.json')) for x in 'ABC'])
 for arm,plant in (('A','en1'),('B','en1'),('C','fi1')):
  row=do_grade(plant,'ARM_'+arm);row.update(diagnostic(plant,'ARM_'+arm,arm=='B',arm!='C'));rows.append(row)
 assert clock('stage1_after')-start<=2100
 check('STAGE1',status='COMPLETE',rows=rows,stage_seconds=clock('stage1_done')-start)

def stage1start():check('STAGE1_START',arms=dict(A='en1 binary --fair',B='en1 complete --fair',C='fi1 binary unchanged'),caps=900,truth_input=False,all_outputs_sealed_before_grading=True)




def stage2start():
 rows=read(R/'STAGE1.json')['rows'];candidates=[x['tag'][-1] for x in rows[:2] if x['pass98']]
 remaining=12600-clock('stage2_choice_before')
 if not candidates:
  check('STAGE2',status='SKIPPED',reason='Neither fair arm returned en1 at98% under frozen R2',rows=[]);return
 # A is the predeclared tie preference if both fair arms qualify.
 arm=candidates[0]
 if remaining<2100+5400+300:
  check('STAGE2',status='SKIPPED',reason='Full fair validation plus fresh gate and closeout would not fit',rows=[]);return
 check('STAGE2_START',arm=arm,cases=['en0','fi0','fi1','null_en0'],cap=900)
def devcase():
 arm=sys.argv[2];plant=sys.argv[3];assert read(R/'STAGE2_START.json')['arm']==arm
 run(packet(plant),'DEV_'+arm+'_'+plant,cap=900,fair=True,complete=arm=='B')
def stage2finish():
 start=read(R/'STAGE2_START.json');arm=start['arm'];tags=['DEV_'+arm+'_'+p for p in ('en0','fi0','fi1','null_en0')]
 check('STAGE2_SEALED',seals=[pin(R/('SEAL_'+t+'.json')) for t in tags])
 rows=[do_grade(p,t) for p,t in zip(('en0','fi0','fi1','null_en0'),tags)]
 assert clock('stage2_after')-start['awake_seconds']<=2100
 good=all(x['pass98'] for x in rows[:3]) and rows[-1]['null_clean']
 check('STAGE2',status='PASS' if good else 'FAIL',arm=arm,rows=rows,stage_seconds=clock('stage2_done')-start['awake_seconds'])
def choose():
 clock('decoder_choice_before');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');arm=s2.get('arm') if s2['status']=='PASS' else None
 if arm:
  en1=next(x for x in s1['rows'] if x['tag']=='ARM_'+arm);rows=[en1]+s2['rows'];mode='fair_'+arm
 else:
  rows=[read(R/'GRADE_DECODE_en0.json'),read(R/'GRADE_DECODE_fi0.json'),next(x for x in s1['rows'] if x['tag']=='ARM_C')]
  for plant in ('en1','null_en0'):rows.append(do_grade(plant,'DECODE_'+plant,EL))
  mode='unchanged1378_binary'
 plants=[x for x in rows if not x['plant'].startswith('null')];null=next(x for x in rows if x['plant'].startswith('null'));passed=sum(x['pass98'] for x in plants)
 check('DECODER_CHOICE',chosen=mode,fair=bool(arm),complete=arm=='B',binary=pin(G/'refill'),source=pin(ROOT/'scripts/fg1386_refill.cpp'),dev_passed=passed,dev_total=4,null_clean=null['null_clean'],eligible=passed>=3 and null['null_clean'],rows=rows,fresh_case_budget=1200,choice_rule=read(R/'PROTOCOL.json')['choice'])



def protocol():
 check('PROTOCOL',**{'budget': {'free_floor': 6442450944, 'rss_per_child': 3221225472, 'stage0': 1800, 'stage1': 2100, 'stage2': 2100, 'stage3': 5400, 'total_awake': 12600, 'worker_max': 2}, 'choice': 'First A or B returning en1>=98% and passing all four Stage2 checks; otherwise unchanged binary1378', 'eligibility': '3/4 dev at>=1007/1027 under unchanged frozen R2, with matched null clean', 'fairness': 'Among states within 1e-12 of highest S priority, least-expanded first-decision subtree, then unchanged historical ordering;pruning and priority unchanged', 'fresh': 'Only if eligible: freeze before new plants;4 new works alias-checked against every used work;2EN2FI+matched null;1200s/case;all outputs sealed before reveal;>=3/4 legal equivalent >=98%', 'input_scope': 'Named el1378/bfb1374 synthetic packets and mc1383 scripts/receipts; frozen table paths transitively pinned by RULE_FREEZE; household ledger/map tools', 'known_fraction': '7/16 nominal;449/1027 actual', 'model': 'L1249 identity/3-cycle/two disjoint swaps;29 cards;27 letter names;supplied readers;blank names;reset per message;emit then pull(T+1)', 'task': '1386 lane1;synthetic only;no Eye access'})
def source_scope():
 check('SOURCE_SCOPE_CHECK',evidence=[pin(ROOT/'scripts/cs1356_fresh.py'),pin(ROOT/'scripts/b2_1358_fresh.py')],**{'content_of_listed_paths_opened': False, 'decision': 'Complete permitted Stage0/Stage1 and decoder eligibility; if eligible, block new plants rather than assert an unverified unused-work audit.', 'first_required_outside_scope': ['results/lnsrepair_1350_20261117/SOURCE_AUDIT.json', 'results/lnsrepair_1350_20261117/FRESH_SOURCES.json', 'results/rowgate_1351_20261117/SOURCES.json'], 'not_an_implementation_blocker': True, 'prohibited_fresh_plants_opened': False, 'reason': 'cs1356 source_audit and b2_1358 prepare require these historical public-work metadata inventories. Task read paths permit mc1383 results and named scripts plus el1378/bfb1374 generated development data, not these inventories; no complete later-used-work inventory exists in the permitted records.', 'required_for': 'Stage3 unused-work alias check against every work used before', 'status': 'UNAVAILABLE_WITHIN_EXPLICIT_READ_SCOPE'})

if __name__=='__main__':globals()[sys.argv[1]]()
