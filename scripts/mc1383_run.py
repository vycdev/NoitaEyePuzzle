"""MULTICERT1383: timed, repository-local synthetic puzzle checks and decodes."""
import os,sys
sys.dont_write_bytecode=True
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import pathlib,json,time,datetime as dt,hashlib,shutil,subprocess,struct,itertools,collections,gzip
P=pathlib.Path
ROOT=P(__file__).resolve().parents[1];G=ROOT/'generated/mc1383';R=ROOT/'results/multicert_1383_20261117'
EL=P('/Users/vycdev/code/NoitaEyePuzzle-lane3/generated/el1378');BF=EL.parent/'bfb1374';PR=P('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/pr1380');SROOT=PR.parent/'lb1370';EM=ROOT/'generated/em1379'
REPLAY=os.environ.get('MC1383_REPLAY_ROOT')
if REPLAY:
 replay=P(REPLAY).resolve();assert replay.is_relative_to(ROOT/'generated/mc1383/replays')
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

def run(p,tag,cap=900,complete=True,dfs=False,retain=False,exe=None,**kw):
 out=G/'outputs'/(tag+'.json')
 if out.exists():
  seal=read(R/('SEAL_'+tag+'.json'))
  for f in seal['files']:assert pin(ROOT/f['path'])==f
  return seal
 path=serialize(p,tag,cap=cap,**kw)
 args=[exe or G/'refill',path,out]
 if complete:args+=['--rowbranch','complete']
 if dfs:args+=['--dfs']
 if retain:args+=['--retain-all']
 child=timed(args,tag,cap+15);d=read(out)
 if child['watchdog_timeout']:d['status']='CAPPED'
 check('SEAL_'+tag,tag=tag,child=child,files=[pin(path)]+[pin(q) for q in sorted((G/'outputs').glob(tag+'.json*'))],**d)
 print(json.dumps(dict(tag=tag,status=d['status'],certificates=d['distinct_texts'],expanded=d['expanded'],depth=d['maximum_depth'],seconds=d['elapsed_seconds'])),flush=True)
 return d

def init():
 for folder in ('tmp','cache','inputs','outputs'):(G/folder).mkdir(parents=True,exist_ok=True)
 R.mkdir(parents=True,exist_ok=True);(G/'.gitignore').write_text('*\n')
 if not (R/'START.json').exists():write(R/'START.json',dict(start_utc=utc(),start_awake=awake(),cap_seconds=12600,free_bytes=shutil.disk_usage(ROOT).free,workers=2,threads=1,replay=bool(REPLAY)))
 assert not (R/'BUILD.json').exists(),'DO_NOT_OVERWRITE_FROZEN_BUILD'
 clock('stage0_before',True)
 timed(['clang++','-O3','-std=c++17','-Wno-deprecated-declarations',ROOT/'scripts/mc1383_refill.cpp','-o',G/'refill'],'build',120)
 check('BUILD',source=pin(ROOT/'scripts/mc1383_refill.cpp'),adapter=pin(ROOT/'scripts/mc1383_eval.h'),binary=pin(G/'refill'),tables=[pin(EM/f'lm_{l}.bin') for l in ('en','fi')]+[pin(SROOT/f'S_{l}.bin') for l in ('en','fi')])

def stage0():
 clock('stage0_checks')
 checks=[]
 for plant in ('en0','en1','fi0','fi1'):
  p=packet(plant);w=truth(plant);verify(w,p);d=run(p,'ROUND_'+plant,cap=15,key=w,width=0)
  got=records(G/'outputs'/('ROUND_'+plant+'.json.texts.jsonl'))
  assert d['distinct_texts']==1 and got[0]['witness']['plaintext']==w['plaintext'];verify(got[0]['witness'],p);checks.append(dict(plant=plant,messages=len(w['plaintext']),characters=sum(map(len,w['plaintext']))))
 p=packet('en1');w=truth('en1');k=dict(q=[-1]*p['n'],T=w['T']);d=run(p,'TRUE_ROWS_en1',cap=60,key=k,width=0);assert d['distinct_texts'] and records(G/'outputs/TRUE_ROWS_en1.json.texts.jsonl')[0]['witness']['plaintext']==w['plaintext']
 # Identity is a legal but wrong row for the most frequent nonidentity letter.
 order=collections.Counter(x for row in p['crib'] for x in row if x>=0)
 x=next(x for x,c in order.most_common() if x and w['T'][x]!=list(range(p['n'])))
 k=dict(q=[-1]*p['n'],T=[r[:] for r in w['T']])
 for sites in itertools.combinations(range(p['n']),3):
  row=list(range(p['n']));u,v,z=sites;row[u]=v;row[v]=z;row[z]=u
  candidate=dict(q=w['q'],T=[r[:] for r in w['T']]);candidate['T'][x]=row
  if row!=w['T'][x] and legal(candidate,p):k['T'][x]=row;break
 assert k['T'][x]!=w['T'][x] and legal(dict(q=w['q'],T=k['T']),p)
 d=run(p,'WRONG_ROW_en1',cap=60,key=k,width=0);assert d['status']=='UNSAT'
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
   ww=dict(q=list(q),T=rows);keys+=1;out=[];ok=True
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
 for dfs in (False,True):
  tag='TOY_DFS' if dfs else 'TOY_BEST';d=run(toy,tag,cap=90,width=0,dfs=dfs)
  got={bytes(sum(r['witness']['plaintext'],[])) for r in records(G/'outputs'/(tag+'.json.texts.jsonl'))}
  assert d['status']=='ALL' and got==texts,(tag,len(got),len(texts))
  for r in records(G/'outputs'/(tag+'.json.texts.jsonl')):verify(r['witness'],toy)
 check('STAGE0_BASIC',status='PASS',roundtrips=checks,true_rows_blank_names_en1=True,wrong_legal_row_letter=x,wrong_row_unsat=True,toy_keys=keys,toy_texts=len(texts),dfs_best_brute_equal=True)
 # Reproduce all 284812 historical scored expansions at a fixed node budget.
 p=packet('en0');old=read(EL/'outputs/DECODE_en0.json.observation.json');d=run(p,'BINARY_REPLAY_en0',cap=1200,complete=False,limit=old['expanded'])
 obs=read(G/'outputs/BINARY_REPLAY_en0.json.observation.json');meta=records(G/'outputs/BINARY_REPLAY_en0.json.certificates.jsonl');prev=records(EL/'outputs/DECODE_en0.json.certificates.jsonl')
 assert d['status']=='NODE_LIMIT' and obs['expanded']==old['expanded'] and obs['sequence_sha256']==old['sequence_sha256'],('BINARY_SEQUENCE_MISMATCH',obs,old)
 assert meta[0]['text_sha256']==prev[0]['text_sha256']
 check('STAGE0',status='PASS',basic=read(R/'STAGE0_BASIC.json'),binary_fixed_node_replay=obs,first_certificate_sha256=meta[0]['text_sha256'],historical_first_certificate_sha256=prev[0]['text_sha256'])


# Rule calibration sees only certified texts and frozen scores. Truth is for grading.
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

def calibration_set(tag,p,textpath,meta=None,truthtext=None,null=False,law='L1249'):
 import numpy as np
 rec=records(textpath);witnesses=[r.get('witness',r) for r in rec];texts=np.array([list(flat(w['plaintext'])) for w in witnesses],dtype=np.uint8)
 if not len(texts):texts=np.empty((0,1027),dtype=np.uint8)
 scores=np.array([w['S_unknown_mean'] for w in witnesses]);old4=batchscore(texts,p,4) if len(texts) else np.array([])
 if meta:
  allmeta=read(meta) if P(meta).suffix=='.json' else records(meta)
  if allmeta:
   top=max(x['S'] for x in allmeta);required={x['text_sha256'] for x in allmeta if x['S']>=top-.05}
   available={hashlib.sha256(json.dumps(w['plaintext']).encode()).hexdigest() for w in witnesses} if law=='W4' else {hashlib.sha256(t.tobytes()).hexdigest() for t in texts}
   assert required<=available,('S_WINDOW_TEXTS_MISSING',tag,len(required-available))
   # A retained top1000 set contains every candidate any of these rules may return.
 else:allmeta=[]
 if len(texts):
  assert np.max(np.abs(scores-batchscore(texts,p,5)))<1e-10
 result=dict(tag=tag,law=law,certificates=len(allmeta) or len(rec),texts_saved=len(texts),null=null,rules={},files=[pin(textpath)]+([pin(meta)] if meta else []))
 for rule in ('R0','R1','R2','R3'):
  ix=applyrule(rule,texts,scores,old4);correct=None if ix is None or truthtext is None else int(np.count_nonzero(texts[ix]==np.frombuffer(flat(truthtext),dtype=np.uint8)))
  result['rules'][rule]=dict(returned=ix is not None,correct=correct,false_accept=bool(ix is not None and (null or correct<1007)),pass98=bool(ix is not None and not null and correct>=1007),abstain=ix is None,S=None if ix is None else float(scores[ix]),old4=None if ix is None else float(old4[ix]),text_sha256=None if ix is None else hashlib.sha256(texts[ix].tobytes()).hexdigest())
 return result

def stream_texts(path):
 # The exact 1380 census stores a JSON array of full texts; bounded incremental parse.
 decoder=json.JSONDecoder()
 with P(path).open() as f:
  buf=f.read(16384);at=buf.index('"texts":[')+len('"texts":[');buf=buf[at:]
  while True:
   buf=buf.lstrip(' \r\n,')
   if buf.startswith(']'):return
   try:obj,end=decoder.raw_decode(buf)
   except json.JSONDecodeError:
    more=f.read(1<<18)
    if not more:raise
    buf+=more;continue
   yield obj;buf=buf[end:]

def large_calibration():
 import numpy as np,re
 path=PR/'outputs/ORACLE_EXACT.json'
 # ORACLE_EXACT.txt is the specialized exact-enumerator format, not a decoder packet.
 p=parse(PR/'inputs/ORACLE_OFF60.txt');assert sum(map(len,p['ciphertext']))==1027
 assert sum(x<0 for row in p['crib'] for x in row)==642
 with path.open() as f:head=f.read(500)
 count=int(re.search(r'"distinct_texts":(\d+)',head)[1])
 arraypath=G/'oracle1380_texts.npy'
 if arraypath.exists():
  arr=np.load(arraypath,mmap_mode='r');assert arr.shape==(count,1027)
 else:
  arr=np.lib.format.open_memmap(arraypath,mode='w+',dtype=np.uint8,shape=(count,1027));at=0
  for text in stream_texts(path):arr[at]=list(flat(text));at+=1
  assert at==count;arr.flush()
 score=np.zeros(count);old=np.zeros(count)
 saved=records(PR/'outputs/ORACLE_OFF60_top1000.jsonl');expected={flat(r['witness']['plaintext']):r['witness']['S_unknown_mean'] for r in saved};matched=set()
 knownmask=np.array([x>=0 for row in p['crib'] for x in row]);knownvals=np.array([x for row in p['crib'] for x in row])
 for at in range(0,count,512):
  batch=arr[at:at+512];assert np.all(batch[:,knownmask]==knownvals[knownmask])
  score[at:at+len(batch)]=batchscore(batch,p,5);old[at:at+len(batch)]=batchscore(batch,p,4)
  for j,text in enumerate(batch):
   b=text.tobytes()
   if b in expected:assert abs(score[at+j]-expected[b])<1e-10;matched.add(b)
  if at%32768==0:print(json.dumps(dict(oracle_scored=at,total=count)),flush=True);clock('oracle_scored_'+str(at))
 assert len(matched)==len(expected),('ORACLE_FROZEN_S_REPLAY',len(matched),len(expected))
 assert np.all(score<0) and np.all(old<0),'INVALID_ZERO_ORACLE_SCORES'
 np.save(G/'oracle1380_S.npy',score);np.save(G/'oracle1380_old4.npy',old)
 known=parse(PR/'inputs/ROUND_EN1.txt');assert known['ciphertext']==p['ciphertext'];w=dict(q=known['q'],T=known['T']);tr=[];rs=[known['n']*x//known['a'] for x in range(known['a'])]
 for ct in known['ciphertext']:
  deck=w['q'][:];body=[]
  for g in ct:
   x=rs.index(deck.index(g));body.append(x);deck=[deck[(v+1)%known['n']] for v in w['T'][x]]
  tr.append(body)
 w['plaintext']=tr;verify(w,known)
 result=dict(tag='pr1380_ORACLE_EXACT',law='L1249',certificates=count,texts_saved=count,null=False,rules={},files=[pin(path),pin(PR/'inputs/ORACLE_OFF60.txt')],known=385,unknown=642,frozen_saved_S_values_reproduced=len(matched))
 for rule in ('R0','R1','R2','R3'):
  ix=applyrule(rule,arr,score,old);correct=None if ix is None else int(np.count_nonzero(arr[ix]==np.frombuffer(flat(tr),dtype=np.uint8)))
  result['rules'][rule]=dict(returned=ix is not None,correct=correct,false_accept=bool(ix is not None and correct<1007),pass98=bool(ix is not None and correct>=1007),abstain=ix is None,S=None if ix is None else float(score[ix]),old4=None if ix is None else float(old[ix]),text_sha256=None if ix is None else hashlib.sha256(arr[ix].tobytes()).hexdigest())
 return result

def stage1():
 assert read(R/'STAGE0.json')['status']=='PASS';start=clock('stage1_before');rows=[]
 baseline=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json')
 for lang in ('en','fi'):
  expected=next(x['sha256'] for x in baseline['pins'] if x['path']==f'generated/pf1360/lm_{lang}.bin')
  assert pin(EM/f'lm_{lang}.bin')['sha256']==expected
 check('BASELINE_PINS',freeze=pin(ROOT/'results/portfolio_1360_20261117/FREEZE.json'),A27v3_floor=baseline['threshold'],readability_tables_match=True)
 for tag in ['DECODE_en0','DECODE_en1','DECODE_fi0','DECODE_null_en0','DIAG_en0','DIAG_fi0','LADDER_en0_names','LADDER_en0_top3','LADDER_en0_top7','LADDER_en0_top13','LADDER_en0_least7','LADDER_en1_names','LADDER_en1_top7']:
  plant='null_en0' if 'null' in tag else 'fi0' if 'fi0' in tag else 'en1' if 'en1' in tag else 'en0';meta=EL/'outputs'/(tag+'.json.certificates.jsonl')
  rows.append(calibration_set('el1378_'+tag,packet(plant),EL/'outputs'/(tag+'.json.texts.jsonl'),meta if meta.exists() else None,None if plant.startswith('null') else truth(plant)['plaintext'],plant.startswith('null')))
 for tag,plant in [('PILOT_en0','en0'),('MAIN_en1','en1'),('LARGE_en0','en0'),('LARGE_en1','en1'),('PILOT_fi1','fi1'),('REPLAY_fi0','fi0'),('MAIN_null_en0','null_en0')]:
  meta=BF/'outputs'/(tag+'.json.certificates.jsonl');rows.append(calibration_set('bfb1374_'+tag,packet(plant),BF/'outputs'/(tag+'.json.texts.jsonl'),meta if meta.exists() else None,None if plant.startswith('null') else truth(plant)['plaintext'],plant.startswith('null')))
 for tag,lang in [('ladder7_en','en'),('ladder7_fi','fi'),('ladder4_en','en'),('ladder4_fi','fi')]:
  p=read(EM/'inputs'/('w4_'+lang+'0_p50.json'));tr=records(EM/'outputs'/('knownkey_'+lang+'.json.texts.jsonl'))[0]['witness']['plaintext'];rows.append(calibration_set('em1379_'+tag,p,EM/'outputs'/(tag+'.json.texts.jsonl'),EM/'outputs'/(tag+'_CERTIFICATES.json'),tr,law='W4'))
 # Include the saved blank W4 null controls as required; no decoder calls.
 for tag,pname in [('s1_null_p75','null_p75'),('s2_null_p50','null_p50')]:
  path=EM/'outputs'/(tag+'.json.texts.jsonl')
  if not path.exists():path=G/(tag+'_empty.jsonl');path.write_text('')
  rows.append(calibration_set('em1379_'+tag,read(EM/'inputs'/(pname+'.json')),path,null=True,law='W4'))
 check('CALIBRATION_SMALL',sets=rows)
 assert clock('before_saved_1380')-start<2200
 rows.append(large_calibration())
 summary={rule:dict(sets_returned=sum(r['rules'][rule]['returned'] for r in rows),false_accepts=sum(r['rules'][rule]['false_accept'] for r in rows),sets_returning98=sum(r['rules'][rule]['pass98'] for r in rows),abstain=sum(r['rules'][rule]['abstain'] for r in rows)) for rule in ('R0','R1','R2','R3')}
 candidates=[r for r in ('R1','R2','R3') if summary[r]['false_accepts']==0]
 chosen=max(candidates,key=lambda r:(summary[r]['sets_returning98'],-('R1','R2','R3').index(r))) if candidates else 'R0'
 check('CALIBRATION',sets=rows,summary=summary,chosen=chosen,sets_count=len(rows),no_new_decode_calls=True,different_W4_law_calibration=True)
 check('RULE_FREEZE',chosen_rule=chosen,k=20,R1_agreement=.99,R2_agreement=.98,R3_window=.05,R3_agreement=.99,margin_R0=MARGIN,readability_floor=FLOOR,correct_threshold=1007,total=1027,tie='S-better text; stable encounter order for equal S',selection_order='zero false accepts including nulls; most sets returning98; R1 then R2 then R3; if none zero use R0',summary=summary,calibration=pin(R/'CALIBRATION.json'),solver=read(R/'BUILD.json'),settings=dict(rowbranch='complete',experiment='frequent',beam_width=20000,beam_bytes=256<<20,cap_per_call=900,truth_input=False),inputs=[pin(EL/'inputs'/('DECODE_'+p+'.txt')) for p in ('en1','en0','fi0','null_en0')],no_fresh=True)
 check('STAGE1',status='PASS',chosen=chosen,sets=len(rows),stage_seconds=clock('stage1_after')-start)
 print(json.dumps(dict(stage1='PASS',sets=len(rows),summary=summary,chosen=chosen)),flush=True)

def gradecase(plant,tag,base=G,oldset=False):
 import numpy as np
 p=packet(plant);null=plant.startswith('null');path=base/'outputs'/(tag+'.json.alltexts.jsonl')
 if not path.exists():path=base/'outputs'/(tag+'.json.texts.jsonl')
 rec=records(path);ws=[r.get('witness',r) for r in rec]
 for w in ws:verify(w,p)
 texts=np.array([list(flat(w['plaintext'])) for w in ws],dtype=np.uint8) if ws else np.empty((0,1027),dtype=np.uint8)
 scores=np.array([w['S_unknown_mean'] for w in ws]);old=batchscore(texts,p,4) if ws else np.array([])
 assert not ws or np.max(np.abs(scores-batchscore(texts,p,5)))<1e-10
 meta=records(base/'outputs'/(tag+'.json.certificates.jsonl'));d=read(base/'outputs'/(tag+'.json'))
 wtrue=None if null else truth(plant)
 if wtrue:verify(wtrue,p)
 tr=None if null else np.frombuffer(flat(wtrue['plaintext']),dtype=np.uint8)
 counts=None if null else np.count_nonzero(texts==tr,axis=1)
 truthhash=None if null else hashlib.sha256(tr.tobytes()).hexdigest();truemeta=next((r for r in meta if r['text_sha256']==truthhash),None)
 chosen=read(R/'RULE_FREEZE.json')['chosen_rule'];returns={}
 for rule in (chosen,'R0'):
  ix=applyrule(rule,texts,scores,old);correct=None if ix is None or null else int(counts[ix]);rh=None if ix is None else hashlib.sha256(texts[ix].tobytes()).hexdigest()
  returns[rule]=dict(returned=ix is not None,correct=correct,S=None if ix is None else float(scores[ix]),old4=None if ix is None else float(old[ix]),text_sha256=rh,residuals_equivalent=bool(ix is not None and not null),pass98=bool(ix is not None and not null and correct>=1007))
  if ix is not None and not oldset:write(G/'outputs'/(tag+'_'+rule+'_RETURNED.json'),ws[ix])
 returned=returns[chosen]
 result=dict(plant=plant,tag=tag,saved_binary_regrade=oldset,certificates=len(meta),texts_saved=len(ws),best_correct=None if not len(ws) or null else int(counts.max()),worst_correct=None if not len(ws) or null else int(counts.min()),truth_S_rank=None if truemeta is None else 1+sum(r['S']>truemeta['S']+1e-10 for r in meta),selected_rule=chosen,returns=returns,null_clean=bool(not returned['returned'] or returned['old4']<FLOOR) if null else None,status=d['status'],frontier_pruned=d['beam_pruned'],deepest_depth=d['maximum_depth'],expanded=d['expanded'],branch_nodes=d.get('branch_nodes'),mean_propagated_children=d.get('propagated_children',0)/max(1,d.get('branch_nodes',0)) if 'branch_nodes' in d else None,scored_enqueues_per_1000_nodes=1000*d.get('scored_enqueues',0)/max(1,d['expanded']) if 'scored_enqueues' in d else None,scored_characters_per_1000_nodes=1000*d.get('scored_characters',0)/max(1,d['expanded']) if 'scored_characters' in d else None,seconds=d['elapsed_seconds'],all_saved_witnesses_independently_legal_and_reencrypt=True,sealed_before_grade=not oldset)
 check(('REGRADE_' if oldset else 'GRADE_')+tag,**result);return result

def stage2():
 assert read(R/'STAGE1.json')['status']=='PASS';now=clock('stage2_before');start=read(R/'INITIAL_INVALID_STAGE2_BEFORE.json')['awake_seconds'] if (R/'INITIAL_INVALID_STAGE2_BEFORE.json').exists() else now;freeze=read(R/'RULE_FREEZE.json');assert pin(G/'refill')==freeze['solver']['binary'];tags=[]
 check('STAGE2_BEFORE',rule=pin(R/'RULE_FREEZE.json'),order=['en1','en0','fi0','null_en0'],caps=900,outputs_before_grading=True)
 for plant in ('en1','en0','fi0','null_en0'):
  assert clock('stage2_launch_'+plant)-start+915<=4200
  run(packet(plant),'FINAL_'+plant,cap=900);tags.append((plant,'FINAL_'+plant))
 # A full 900-second optional FI1 call must fit the 70-minute stage ceiling.
 if clock('stage2_optional_fi1')-start+1095<=4200:
  run(packet('fi1'),'FINAL_fi1',cap=900);tags.append(('fi1','FINAL_fi1'))
 else:check('FI1_NOT_RUN',reason='70-minute Stage2 ceiling leaves less than the full 900-second optional call')
 check('STAGE2_SEALED',tags=tags,seals=[pin(R/('SEAL_'+tag+'.json')) for _,tag in tags],rule=pin(R/'RULE_FREEZE.json'))
 grades=[gradecase(plant,tag) for plant,tag in tags]
 old=[gradecase(p,'DECODE_'+p,EL,True) for p in ('en1','en0','fi0','null_en0')]
 chosen=freeze['chosen_rule'];passed=all(row['returns'][chosen]['pass98'] for row in grades if not row['plant'].startswith('null')) and next(row for row in grades if row['plant']=='null_en0')['null_clean']
 if passed:
  check('FRESH_HANDOFF',status='FROZEN_NOT_RUN',scope='fresh sealed 2 EN +2 FI + matched null; 7/16; L1249 names unknown 29 cards',binary=pin(G/'refill'),source=pin(ROOT/'scripts/mc1383_refill.cpp'),adapter=pin(ROOT/'scripts/mc1383_eval.h'),S=[pin(SROOT/f'S_{l}.bin') for l in ('en','fi')],rule=pin(R/'RULE_FREEZE.json'),seconds_each=900,workers=1,settings=freeze['settings'],success='>=3/4 at>=1007/1027; all residuals certified equivalent by planted/recovered legal all-nine physical keys; matched null clean; all outputs sealed before reveal',later_lane3_job_only=True,no_job_requested=True,no_fresh_opened=True,no_eye_authorization=True)
 check('STAGE2',status='DEV_PASS' if passed else 'DEV_FAIL',rows=grades,old_binary_regrades=old,handoff=passed,stage_seconds=clock('stage2_after')-start)
 print(json.dumps(dict(stage2='DEV_PASS' if passed else 'DEV_FAIL',rows=grades,handoff=passed)),flush=True)

def stage3():
 start=clock('stage3_before');p=packet('en1');d=read(G/'outputs/FINAL_en1.json');w=truth('en1')
 run(p,'DIAG_FINAL_en1',cap=300,limit=min(d['expanded'],128),tracker=w)
 logs=records(G/'outputs/DIAG_FINAL_en1.json.expansions.jsonl');first=next((r for r in logs if r['truth_rank']>20),None)
 rootletters=read(G/'outputs/FINAL_en1.json.letters.json');freq=sorted(rootletters,key=lambda r:(-r['known_count'],r['letter']))[:5]
 # Tracker only annotates; compare identical-prefix domain/depth sequence using a fixed node limit.
 original=records(G/'outputs/FINAL_en1.json.expansions.jsonl')
 compared=min(len(logs),len(original));keys=['node','depth','letter','cell','inverse','children','frontier','priority','decided']
 assert all(all(a[k]==b[k] for k in keys) for a,b in zip(logs[:compared],original[:compared])), 'DIAGNOSTIC_CHANGED_ORDER'
 top=sorted(records(EL/'outputs/LADDER_en1_top7.json.texts.jsonl'),key=lambda r:-r['witness']['S_unknown_mean']);ts=next(r['S'] for r in records(EL/'outputs/LADDER_en1_top7.json.certificates.jsonl') if r['text_sha256']==hashlib.sha256(flat(w['plaintext'])).hexdigest())
 al='abcdefghijklmnopqrstuvwxyz ';changes=[]
 for rec in top:
  alt=rec['witness']
  if alt['S_unknown_mean']<=ts+1e-10:continue
  verify(alt,p);diff=[];offset=0
  for b,(truthrow,otherrow) in enumerate(zip(w['plaintext'],alt['plaintext'])):
   for j,(x,y) in enumerate(zip(truthrow,otherrow)):
    if x!=y:diff.append(dict(position0=offset+j,message0=b,within_message0=j,truth=al[x],alternative=al[y],known=p['crib'][b][j]>=0))
   offset+=len(truthrow)
  changes.append(dict(S=alt['S_unknown_mean'],correct=1027-len(diff),changes=diff,ciphertext_equivalent=True,exact_all_nine_reencryption=True,text_sha256=hashlib.sha256(flat(alt['plaintext'])).hexdigest()))
 assert len(changes)==2
 check('STAGE3',status='COMPLETE',first_truth_outside_top20=first,root_top_five_letters=freq,two_S_better_than_truth=changes,diagnostic_prefix_matches_stage2=compared,diagnostic_node_limit=min(d['expanded'],128),stage_seconds=clock('stage3_after')-start)
 print(json.dumps(dict(stage3='COMPLETE',first_truth_outside_top20=first,root_top_five=freq,better_correct=[x['correct'] for x in changes])),flush=True)

def certification_audit():
 jobs=[]
 for plant in ('en0','en1','fi0','fi1'):
  p=packet(plant);jobs.append(dict(packet=p,witness=truth(plant)))
 for tag in ('TOY_BEST','TOY_DFS'):
  for rec in records(G/'outputs'/(tag+'.json.texts.jsonl')):jobs.append(dict(packet=packet('toy'),witness=rec['witness']))
 for plant in ('en1','en0','fi0','null_en0','fi1'):
  for rec in records(G/'outputs'/('FINAL_'+plant+'.json.texts.jsonl'))[:20]:jobs.append(dict(packet=packet(plant),witness=rec['witness']))
  for path in (G/'outputs').glob('FINAL_'+plant+'_*_RETURNED.json'):jobs.append(dict(packet=packet(plant),witness=read(path)))
 for rec in sorted(records(EL/'outputs/LADDER_en1_top7.json.texts.jsonl'),key=lambda r:-r['witness']['S_unknown_mean'])[:2]:jobs.append(dict(packet=packet('en1'),witness=rec['witness']))
 inp=G/'inputs/CERTIFIER_AUDIT.json';out=G/'outputs/CERTIFIER_AUDIT.json';write(inp,jobs)
 child=timed([PY,ROOT/'scripts/mc1383_cert.py',inp,out],'CERTIFIER_AUDIT',120)
 check('CERTIFIER_AUDIT',child=child,input=pin(inp),output=pin(out),**read(out))

def scoring_audit():
 rows=[]
 for r in read(R/'STAGE2.json')['rows']:
  branch_records=scored=characters=0
  with (G/'outputs'/(r['tag']+'.json.expansions.jsonl')).open() as f:
   for line in f:
    x=json.loads(line);branch_records+=1;scored+=x['decided']>0;characters+=x['decided']
  rows.append(dict(plant=r['plant'],tag=r['tag'],expanded=r['expanded'],branch_records=branch_records,scored_branch_expansions=scored,scored_branch_expansions_per_1000_nodes=1000*scored/max(1,r['expanded']),scored_child_evaluations_per_1000_nodes=r['scored_enqueues_per_1000_nodes'],scored_child_character_occurrences_per_1000_nodes=r['scored_characters_per_1000_nodes']))
 check('SCORING_AUDIT',rows=rows,definitions=dict(nodes='popped states including leaves',scored_branch_expansions='completed logged branching parents with a positive decided-unknown-character count; leaves are not branching expansions',scored_child_evaluations='successful partial() score evaluations at enqueue, before beam pruning',propagated_children='propagation-successful arms, including those subsequently rejected by physical partial tracing; completed parent decisions only',depth='row or cell branching decisions; not number of emitted characters'))
 print(json.dumps(rows),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
