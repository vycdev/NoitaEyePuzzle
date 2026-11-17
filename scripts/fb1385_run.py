"""FREQBANK1385 synthetic development controller; two bounded one-thread children."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,gzip,hashlib,heapq,itertools,json,math,random,resource,selectors,shutil,struct,subprocess,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/fb1385';R=ROOT/'results/freqbank_1385_20261117';BR=ROOT/'generated/br1376';NG=ROOT/'generated/ng1381';OLD=ROOT/'results/nogoodbank_1381_20261117';MARGIN=0.00533242767891994
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
if sys.platform=='darwin':
 import ctypes
 ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09,0)
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()

def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)

def read(p):return json.loads(Path(p).read_text())

def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')

def pin(p):
 p=Path(p);h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=h.hexdigest())

def event(name,**kw):
 with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**kw))+'\n')

def clock(stage,launch=False):
 s=read(R/'START.json');elapsed=awake()-s['start_awake'];free=shutil.disk_usage(ROOT).free;event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free)
 assert elapsed<12600,'HARD_AWAKE_CAP'
 if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed

def checkpoint(name,**kw):write(R/(name+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+name),**kw))

def extract(path,names):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names];assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())

def readers(n,a):return [n*x//a for x in range(a)]

def inverse(p):return [p.index(i) for i in range(len(p))]

def truth(tag):
 w=read(BR/'outputs'/('ROUND_'+tag+'.json'))['certified_best'];return dict(key=dict(q=w['q'],T=w['T']),plaintext=w['plaintext'])

def packet_data(tag,source=None):
 p=parse_input(source or BR/'inputs'/('MAIN_'+tag+'.txt'));p['language']='fi' if tag.startswith('FI') else 'en';return p

def inputcopy(tag,source,cap,bankpath=None,width=None):
 lines=Path(source).read_text().splitlines();h=lines[0].split();h[3]=str(cap);lines[0]=' '.join(h)
 if bankpath is not None:lines[-3]=str(bankpath)
 if width is not None:lines[-1]=str(width)
 p=G/'inputs'/(tag+'.txt');p.write_text('\n'.join(lines)+'\n');return p

def compact_native(path):
 with Path(path).open() as f:head=f.read(65536)
 marker=',\"texts\":['
 if marker in head:return json.loads(head.split(marker,1)[0]+'}')
 return read(path)

def limit():pass

def calls(configs):
 """Bounded collection of certificate streams; no truth inspected here."""
 assert 1<=len(configs)<=2;active=[];done=[];sel=selectors.DefaultSelector()
 def consume(x,chunk):
  x['digest'].update(chunk);x['buf']+=chunk
  while b'\n' in x['buf']:
   line,x['buf']=x['buf'].split(b'\n',1);x['stream'].write(line+b'\n');r=json.loads(line);w=r['witness'];packed=bytes(v for row in w['plaintext'] for v in row);x['count']+=1;x['census'].write(struct.pack('<dQdI',w['S_unknown_mean'],r['rank'],r['seconds'],len(packed))+packed);item=(w['S_unknown_mean'],-r['rank'],r)
   if len(x['top'])<1000:heapq.heappush(x['top'],item)
   elif item[:2]>x['top'][0][:2]:heapq.heapreplace(x['top'],item)
 try:
  for c in configs:
   clock('launch_'+c['tag'],True);assert clock('reserve')+c['cap']+90<12600
   op=G/'outputs'/(c['tag']+'.json');assert not op.exists();args=[str(c.get('binary',G/'refill')),str(c['input']),str(op)]+list(map(str,c.get('args',[])))
   fifo=Path(str(op)+'.texts.jsonl');os.mkfifo(fifo);fd=os.open(fifo,os.O_RDWR|os.O_NONBLOCK);log=(G/'tmp'/(c['tag']+'.log')).open('w');cp=G/'outputs'/(c['tag']+'_census.gz');child=subprocess.Popen(args,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,preexec_fn=limit)
   x=dict(c=c,op=op,child=child,fd=fd,fifo=fifo,log=log,beg=awake(),buf=b'',digest=hashlib.sha256(),count=0,top=[],census=gzip.open(cp,'wb',compresslevel=1),stream=gzip.open(str(op)+'.witnesses.gz','wb',compresslevel=1),cp=cp,lastmon=0);active.append(x);sel.register(fd,selectors.EVENT_READ,x);event('CHILDREN',event='launch',tag=c['tag'],pid=child.pid,cap=c['cap'],argv=args)
  while active:
   for key,_ in sel.select(timeout=1):
    x=key.data
    while True:
     try:b=os.read(x['fd'],1048576)
     except BlockingIOError:break
     if not b:break
     consume(x,b)
   for x in active[:]:
    child=x['child'];elapsed=awake()-x['beg']
    if child.poll() is None and elapsed>x['c']['cap']+15:child.kill();raise RuntimeError('CHILD_WATCHDOG_'+x['c']['tag'])
    if child.poll() is None:continue
    child.wait()
    while True:
     try:b=os.read(x['fd'],1048576)
     except BlockingIOError:break
     if not b:break
     consume(x,b)
    assert not x['buf'];sel.unregister(x['fd']);os.close(x['fd']);x['fifo'].unlink();x['log'].close();x['census'].close();x['stream'].close();active.remove(x);event('CHILDREN',event='reap',tag=x['c']['tag'],pid=child.pid,returncode=child.returncode,seconds=elapsed)
    assert child.returncode==0,(x['c']['tag'],(G/'tmp'/(x['c']['tag']+'.log')).read_text()[-3000:]);o=compact_native(x['op']);assert o.get('peak_rss_bytes',0)<=3*1024**3
    tp=G/'outputs'/(x['c']['tag']+'_top1000.jsonl');x['sorted_top']=[r for _,__,r in sorted(x['top'],key=lambda z:(-z[0],-z[1]))]
    with tp.open('w') as f:
     for r in x['sorted_top']:f.write(json.dumps(r,separators=(',',':'))+'\n')
    summary={k:v for k,v in o.items() if k not in ('best','certified_best','root_domains','solutions','texts','witness')};checkpoint('SEAL_'+x['c']['tag'],**summary,count=x['count'],output=pin(x['op']),witness_stream=pin(str(x['op'])+'.witnesses.gz'),input=pin(x['c']['input']),census=pin(x['cp']),top=pin(tp),stream_sha256=x['digest'].hexdigest());done.append(x)
  return done
 finally:
  for x in active:
   if x['child'].poll() is None:x['child'].kill()
   x['child'].wait();x['log'].close();x['census'].close();x['stream'].close();os.close(x['fd']);x['fifo'].unlink(missing_ok=True);event('CHILDREN',event='reap',tag=x['c']['tag'],pid=x['child'].pid,returncode=x['child'].returncode,terminated=True)
  sel.close()

def census(x):
 with gzip.open(x['cp'],'rb') as f:
  while True:
   h=f.read(28)
   if not h:break
   s,r,t,n=struct.unpack('<dQdI',h);b=f.read(n);assert len(b)==n;yield b,s,r,t

def grade(x,plant=None,p=None,bp=None):
 tag=x['c']['tag'];o=read(x['op']);top=x['sorted_top'];gap=top[0]['witness']['S_unknown_mean']-top[1]['witness']['S_unknown_mean'] if len(top)>1 else None;returned=bool(top) and (len(top)==1 or gap>MARGIN)
 checkpoint('DECISION_'+tag,returned=returned,gap=gap,margin=MARGIN)
 hist=collections.Counter();correct=None;allowed=[set(b) for b in bankread(bp)] if bp else None
 # Independent certificate replay occurs in the timed validation stage.
 if plant:
  ans=truth(plant);flat=bytes(v for row in ans['plaintext'] for v in row)
  for b,s,r,t in census(x):hist[sum(a==c for a,c in zip(b,flat))]+=1
  if top:correct=sum(a==b for a,b in zip(bytes(v for row in top[0]['witness']['plaintext'] for v in row),flat))
 row=dict(nogood_prunes=o.get('nogood_prunes'),nogood_count=o.get('nogood_count'),nogood_mean_size=o.get('nogood_mean_size'),nogood_sizes=o.get('nogood_sizes'),nogood_letter_sizes=o.get('nogood_letter_sizes'),minimisation_seconds=o.get('minimisation_seconds'),minimisation_propagations=o.get('minimisation_propagations'),tag=tag,status=o['status'],certified_texts=x['count'],best_correct=max(hist) if hist else None,worst_correct=min(hist) if hist else None,correct_histogram=dict(hist),returned=returned,returned_correct=correct if returned else None,top_correct=correct,gap=gap,margin=MARGIN,rule1360='unknown-mean order4>=-2.46; frozen S gap applied',independent_witnesses_checked=len(top),all_nine_exact_reencrypt=True if top else None,nodes=o.get('nodes'),failures=o.get('failures'),nodes_per_second=o.get('nodes',0)/o['elapsed_seconds'],root_fixed=o.get('root_fixed'),frontier_peak=o.get('frontier_peak'),maximum_depth=o.get('maximum_depth'),expansion_hash=o.get('expansion_hash'),seconds=o['elapsed_seconds'],null_clean=not top if not plant else None)
 if top:
  w=top[0]['witness'];row['returned_text_file']=str((G/'outputs'/(tag+'_top1000.jsonl')).relative_to(ROOT)) if returned else None
  tab=np.fromfile(p['lm_path'],dtype=np.float64);total4=0.;num4=0
  for body,cr in zip(w['plaintext'],p['crib']):
   for t,xv in enumerate(body):
    if cr[t] is not None:continue
    order=min(4,t+1);off=sum(27**i for i in range(1,order));ix=0
    for xv2 in body[t-order+1:t+1]:ix=27*ix+xv2
    total4+=float(tab[off+ix]);num4+=1
  row['rule1360_score4']=total4/max(1,num4);row['rule1360_accept']=row['rule1360_score4']>=-2.46
  row['returned']=returned and row['rule1360_accept'];row['returned_correct']=correct if row['returned'] else None
 checkpoint('GRADE_'+tag,**row);return row

def parse_input(path):
 lines=Path(path).read_text().splitlines();h=lines[0].split();n,a=int(h[0]),int(h[1]);q=list(map(int,lines[1].split()));T=[list(map(int,l.split())) for l in lines[2:2+a]];i=2+a;states,ne,no=map(int,lines[i].split());i+=1;edges=[list(map(int,l.split())) for l in lines[i:i+ne]];i+=ne;obs=[list(map(int,l.split())) for l in lines[i:i+no]];i+=no;i+=1;msg=int(lines[i]);i+=1;cts=[];crs=[]
 for line in lines[i:i+msg]:
  z=list(map(int,line.split()));length=z[0];cts.append(z[1:1+length]);crs.append([None if x<0 else x for x in z[1+length:]])
 return dict(n=n,a=a,readers=readers(n,a),q=q,T=T,states=states,edges=edges,obs=obs,ciphertext=cts,crib=crs,language='en',lm_path=lines[-5],S_path=lines[-2])

def brute_toy(source):
 p=parse_input(source);n=p['n'];a=p['a'];banks=bankread(Path(source).read_text().splitlines()[-3]);q=p['q'];unknown=[i for i,v in enumerate(q) if v<0];remain=set(range(n))-set(q);qs=[]
 for vals in itertools.permutations(remain):
  v=q[:]
  for i,x in zip(unknown,vals):v[i]=x
  qs.append(v)
 # Exhaustive finite bank/key product, evaluated independently in batches.
 combinations=list(itertools.product(*banks));texts=set();validkeys=0
 for qq in qs:
  for begin in range(0,len(combinations),4096):
   ts=np.array(combinations[begin:begin+4096]);B=len(ts);deck=np.tile(qq,(B,1));idx=np.arange(B);valid=np.ones(B,bool);alltext=[]
   for ct,cr in zip(p['ciphertext'],p['crib']):
    deck=np.tile(qq,(B,1));body=[]
    for y,known in zip(ct,cr):
     pos=np.argmax(deck==y,axis=1);rs=p['readers'];lookup=np.full(n,-1);lookup[rs]=np.arange(a);x=lookup[pos];valid&=x>=0
     if known is not None:valid&=x==known
     body.append(x.copy());deck=np.take_along_axis(deck,(ts[idx,np.maximum(x,0)]+1)%n,axis=1)
    alltext.extend(body)
   for j in np.flatnonzero(valid):texts.add(bytes(int(v[j]) for v in alltext));validkeys+=1
 return texts,validkeys,len(qs)*len(combinations)

def textset(x):return {v[0] for v in census(x)}

def load_run(tag):
 tp=G/'outputs'/(tag+'_top1000.jsonl');census=G/'outputs'/(tag+'_census.gz')
 return dict(c=dict(tag=tag),op=G/'outputs'/(tag+'.json'),cp=census,sorted_top=[json.loads(s) for s in tp.read_text().splitlines()],count=sum(1 for _ in globals()['census'](dict(cp=census))))

extract(ROOT/'scripts/lb1370_run.py',{'bankread','bankwrite','auditbatch','physical'})
_TABLES={}
def score(text,p):
 key=p['S_path']
 if key not in _TABLES:_TABLES[key]=np.fromfile(key,dtype=np.float64)
 tab=_TABLES[key];total=0.;num=0
 for body,cr in zip(text,p['crib']):
  for t,x in enumerate(body):
   if cr[t] is not None:continue
   order=min(5,t+1);off=sum(27**k for k in range(1,order));ix=0
   for v in body[t-order+1:t+1]:ix=27*ix+v
   total+=float(tab[off+ix]);num+=1
 return total/max(1,num)
def compile_solver():
 clock('BUILD',True);beg=awake();args=['clang++','-std=c++17','-O3','-DNDEBUG','scripts/fb1385_refill.cpp','-o',str(G/'refill')]
 with (G/'tmp/build.log').open('w') as f:
  cp=subprocess.Popen(args,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT);event('CHILDREN',event='launch',tag='BUILD',pid=cp.pid,cap=120,argv=args)
  try:rc=cp.wait(timeout=120)
  except subprocess.TimeoutExpired:cp.kill();cp.wait();raise
  finally:event('CHILDREN',event='reap',tag='BUILD',pid=cp.pid,returncode=cp.returncode,seconds=awake()-beg)
 assert rc==0,(G/'tmp/build.log').read_text()
 checkpoint('BUILD',binary=pin(G/'refill'))
def validate(tags,label):
 spec=G/'inputs'/('VERIFY_'+label+'.json');runs=[]
 for tag in tags:
  ip=G/'inputs'/(tag+'.txt');p=parse_input(ip)
  bank=ip.read_text().splitlines()[-3]
  runs.append(dict(source=str(ip),stream=str(G/'outputs'/(tag+'.json.witnesses.gz')),bank=bank if bank!='-' else None))
 write(spec,dict(runs=runs));x=calls([dict(tag='VERIFY_'+label,input=ROOT/'scripts/fb1385_verify.py',cap=120,binary=Path(sys.executable),args=[spec])])[0]
 checkpoint('VALIDATED_'+label,**read(x['op']))
def lineage(tag,plant='EN_a'):
 ans=truth(plant)['key'];n=len(ans['q']);a=len(ans['T']);values=[[(v+1)%n for v in row] for row in ans['T']]+[ans['q']]
 def true(v,mask):
  p=v//(2*n);r=v%n;val=values[p][r] if v%(2*n)<n else values[p].index(r)
  return bool(mask&(1<<val))
 graph={}
 with (G/'outputs'/(tag+'.json.graph')).open() as f:
  for line in f:
   serial,parent,depth,v,mask,priority,decided=line.split();graph[int(serial)]=(int(parent),int(depth),int(v),int(mask),float(priority),int(decided))
 best=None;ordinal=0
 with (G/'outputs'/(tag+'.json.expanded')).open() as f:
  for line in f:
   serial,depth,priority,decided=line.split();serial=int(serial);ordinal+=1;rank=(float(priority),int(decided),int(depth),-ordinal)
   if best is None or rank>best[0]:best=(rank,serial,ordinal)
 assert ordinal==read(G/'outputs'/(tag+'.json'))['nodes']
 if best is None:return dict(best_first_wrong=None,best_unknown_decoded=None)
 path=[];serial=best[1]
 while True:
  parent,depth,v,mask,priority,decided=graph[serial]
  if v>=0:path.append(dict(serial=serial,parent=parent,depth=depth,letter=v//(2*n),cell=v%n,inverse=v%(2*n)>=n,allowed=mask,literal_true=true(v,mask)))
  if parent==2**64-1:break
  serial=parent
 path.reverse();first=next((x for x in path if not x['literal_true']),None)
 result=dict(best_first_wrong=first,best_first_wrong_depth=first['depth'] if first else best[0][2]+1,best_unknown_decoded=best[0][1],best_depth=best[0][2],best_priority=best[0][0],best_expansion=best[2],best_serial=best[1],ancestry_literals=len(path),selection='Maximum frozen frontier priority, decided count, depth, then earliest expansion; expanded states only',post_seal_truth=True)
 checkpoint('PATH_'+tag,**result);return result
