"""PROBEBANK1380: synthetic dev-only exact singleton row/name probing.
All solver calls are timed reaped children; only two one-thread workers.
"""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,gzip,hashlib,heapq,itertools,json,math,random,resource,selectors,shutil,struct,subprocess,time
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/pr1380';R=ROOT/'results/probebank_1380_20261117';LB=ROOT/'generated/lb1370';BR=ROOT/'generated/br1376';ABC='abcdefghijklmnopqrstuvwxyz '
START='2026-11-17T17:03:03+00:00';MARGIN=0.0053324276789199401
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
extract(ROOT/'scripts/lb1370_run.py',{'bankread','bankwrite','auditbatch','physical'})
def readers(n,a):return [n*x//a for x in range(a)]
def inverse(p):return [p.index(i) for i in range(len(p))]
def truth(tag):
 w=read(BR/'outputs'/('ROUND_'+tag+'.json'))['certified_best'];return dict(key=dict(q=w['q'],T=w['T']),plaintext=w['plaintext'])
def packet(tag,quarter=False):return ROOT/f'generated/{"b25_1363" if quarter else "b2_1358"}/inputs/{tag}.json'
def bank(tag,quarter=False):return ROOT/f'generated/{"b25_1363" if quarter else "b2_1358"}/banks/{tag}_d2_deg.bank'
def init():
 assert not (R/'START.json').exists();now=dt.datetime.now(dt.timezone.utc);write(R/'START.json',dict(start_utc=START,recorded_utc=utc(),start_awake=awake()-(now-dt.datetime.fromisoformat(START)).total_seconds(),hard_cap_seconds=12600,workers=2,threads_per_worker=1,free_bytes=shutil.disk_usage(ROOT).free));(G/'.gitignore').write_text('*\n')
 paths=[ROOT/'scripts/lb1370_refill.cpp',LB/'refill',ROOT/'scripts/br1376_run.py',ROOT/'scripts/lb1370_run.py']+[LB/f'S_{la}.bin' for la in ('en','fi')]
 checkpoint('PINS',files=[pin(p) for p in paths])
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
def limit():pass # macOS sandbox rejects setrlimit; native self-RSS guard enforces3GiB
def calls(configs):
 """Bounded collection of certificate streams; no truth inspected here."""
 assert 1<=len(configs)<=2;active=[];done=[];sel=selectors.DefaultSelector()
 def consume(x,chunk):
  x['digest'].update(chunk);x['buf']+=chunk
  while b'\n' in x['buf']:
   line,x['buf']=x['buf'].split(b'\n',1);r=json.loads(line);w=r['witness'];packed=bytes(v for row in w['plaintext'] for v in row);x['count']+=1;x['census'].write(struct.pack('<dQdI',w['S_unknown_mean'],r['rank'],r['seconds'],len(packed))+packed);item=(w['S_unknown_mean'],-r['rank'],r)
   if len(x['top'])<1000:heapq.heappush(x['top'],item)
   elif item[:2]>x['top'][0][:2]:heapq.heapreplace(x['top'],item)
 try:
  for c in configs:
   clock('launch_'+c['tag'],True);assert clock('reserve')+c['cap']+90<12600
   op=G/'outputs'/(c['tag']+'.json');assert not op.exists();args=[str(c.get('binary',G/'refill')),str(c['input']),str(op)]+list(map(str,c.get('args',[])))
   fifo=Path(str(op)+'.texts.jsonl');os.mkfifo(fifo);fd=os.open(fifo,os.O_RDWR|os.O_NONBLOCK);log=(G/'tmp'/(c['tag']+'.log')).open('w');cp=G/'outputs'/(c['tag']+'_census.gz');child=subprocess.Popen(args,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,preexec_fn=limit)
   x=dict(c=c,op=op,child=child,fd=fd,fifo=fifo,log=log,beg=awake(),buf=b'',digest=hashlib.sha256(),count=0,top=[],census=gzip.open(cp,'wb',compresslevel=1),cp=cp,lastmon=0);active.append(x);sel.register(fd,selectors.EVENT_READ,x);event('CHILDREN',event='launch',tag=c['tag'],pid=child.pid,cap=c['cap'],argv=args)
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
    assert not x['buf'];sel.unregister(x['fd']);os.close(x['fd']);x['fifo'].unlink();x['log'].close();x['census'].close();active.remove(x);event('CHILDREN',event='reap',tag=x['c']['tag'],pid=child.pid,returncode=child.returncode,seconds=elapsed)
    assert child.returncode==0,(x['c']['tag'],(G/'tmp'/(x['c']['tag']+'.log')).read_text()[-3000:]);o=compact_native(x['op']);assert o.get('peak_rss_bytes',0)<=3*1024**3
    tp=G/'outputs'/(x['c']['tag']+'_top1000.jsonl');x['sorted_top']=[r for _,__,r in sorted(x['top'],key=lambda z:(-z[0],-z[1]))]
    with tp.open('w') as f:
     for r in x['sorted_top']:f.write(json.dumps(r,separators=(',',':'))+'\n')
    summary={k:v for k,v in o.items() if k not in ('best','certified_best','root_domains','solutions','texts','witness')};checkpoint('SEAL_'+x['c']['tag'],**summary,count=x['count'],output=pin(x['op']),input=pin(x['c']['input']),census=pin(x['cp']),top=pin(tp),stream_sha256=x['digest'].hexdigest());done.append(x)
  return done
 finally:
  for x in active:
   if x['child'].poll() is None:x['child'].kill()
   x['child'].wait();x['log'].close();x['census'].close();os.close(x['fd']);x['fifo'].unlink(missing_ok=True);event('CHILDREN',event='reap',tag=x['c']['tag'],pid=x['child'].pid,returncode=x['child'].returncode,terminated=True)
  sel.close()
def census(x):
 with gzip.open(x['cp'],'rb') as f:
  while True:
   h=f.read(28)
   if not h:break
   s,r,t,n=struct.unpack('<dQdI',h);b=f.read(n);assert len(b)==n;yield b,s,r,t
_TABLES={}
extract(ROOT/'scripts/br1376_run.py',{'score'})
def grade(x,plant=None,p=None,bp=None):
 tag=x['c']['tag'];o=read(x['op']);top=x['sorted_top'];gap=top[0]['witness']['S_unknown_mean']-top[1]['witness']['S_unknown_mean'] if len(top)>1 else None;returned=bool(top) and (len(top)==1 or gap>MARGIN)
 checkpoint('DECISION_'+tag,returned=returned,gap=gap,margin=MARGIN)
 hist=collections.Counter();correct=None;allowed=[set(b) for b in bankread(bp)] if bp else None
 for i in range(0,len(top),128):auditbatch([r['witness'] for r in top[i:i+128]],p,allowed)
 for r in top:
  if len(r['witness']['plaintext'])==9:assert abs(score(r['witness']['plaintext'],p)-r['witness']['S_unknown_mean'])<1e-9
 if plant:
  ans=truth(plant);flat=bytes(v for row in ans['plaintext'] for v in row)
  for b,s,r,t in census(x):hist[sum(a==c for a,c in zip(b,flat))]+=1
  if top:correct=sum(a==b for a,b in zip(bytes(v for row in top[0]['witness']['plaintext'] for v in row),flat))
 row=dict(tag=tag,status=o['status'],certified_texts=x['count'],best_correct=max(hist) if hist else None,worst_correct=min(hist) if hist else None,correct_histogram=dict(hist),returned=returned,returned_correct=correct if returned else None,top_correct=correct,gap=gap,margin=MARGIN,rule1360='unknown-mean order4>=-2.46; frozen S gap applied',independent_witnesses_checked=len(top),all_nine_exact_reencrypt=True if top else None,nodes=o.get('nodes'),failures=o.get('failures'),nodes_per_second=o.get('nodes',0)/o['elapsed_seconds'],root_fixed=o.get('root_fixed'),frontier_peak=o.get('frontier_peak'),maximum_depth=o.get('maximum_depth'),expansion_hash=o.get('expansion_hash'),seconds=o['elapsed_seconds'],null_clean=not top if not plant else None)
 if top:
  w=top[0]['witness'];row['returned_text_file']=str((G/'outputs'/(tag+'_top1000.jsonl')).relative_to(ROOT)) if returned else None
  tab=np.fromfile(ROOT/f'generated/b2_1358/lm_{p["language"]}.bin',dtype=np.float64);total4=0.;num4=0
  for body,cr in zip(w['plaintext'],p['crib']):
   for t,xv in enumerate(body):
    if cr[t] is not None:continue
    order=min(4,t+1);off=sum(27**i for i in range(1,order));ix=0
    for xv2 in body[t-order+1:t+1]:ix=27*ix+xv2
    total4+=float(tab[off+ix]);num4+=1
  row['rule1360_score4']=total4/max(1,num4);row['rule1360_accept']=row['rule1360_score4']>=-2.46
 checkpoint('GRADE_'+tag,**row);return row

def load_dom(path):return np.fromfile(path,dtype=np.uint32)
def ds_stats(d,n=29,a=27):
 d=d.reshape((-1,2,n));q=d[a,0];return dict(key_cell_values=sum(int(x).bit_count() for x in d[:a+1,0].flat),name_cell_values=sum(int(x).bit_count() for x in q),name_fixed=sum(int(x).bit_count()==1 for x in q),all_forward_values=sum(int(x).bit_count() for x in d[:,0].flat))
def probe_bank(tag,source,bp,budget=1500):
 clock('probe_'+tag);beg=awake();used=0.;curbank=bp;curdom=None;rounds=[];initial=None;initialstats=None;last=None;finalstatus='CAPPED'
 # A normalization child records the original root, without making assumptions.
 ip=inputcopy(tag+'_ROOT',source,10,bp);x=calls([dict(tag=tag+'_ROOT',input=ip,cap=10,args=['--probe','-1','-'])])[0];used+=read(x['op'])['elapsed_seconds'];curbank=Path(str(x['op'])+'.bank');curdom=Path(str(x['op'])+'.domains');initial=bankread(bp);initialstats=ds_stats(load_dom(curdom),int(Path(bp).read_text().split()[0]),len(initial));initialfixed=read(x['op'])['root_fixed'];root_row_count=sum(map(len,bankread(curbank)));last=x
 if read(x['op'])['status']=='UNSAT':finalstatus='UNSAT'
 else:
  for rnd in range(100):
   if used>=budget-4:break
   cap=max(.1,(budget-used-3)/2);beforebank=bankread(curbank);before=load_dom(curdom);cc=[]
   for parity in (0,1):
    t=f'{tag}_R{rnd:02}_{parity}';ip=inputcopy(t,source,cap,curbank);cc.append(dict(tag=t,input=ip,cap=cap,args=['--probe',str(parity),str(curdom)]))
   xx=calls(cc);used+=sum(read(y['op'])['elapsed_seconds'] for y in xx)
   merged=before.copy();bb=[set(z) for z in beforebank];statuses=[]
   for y in xx:
    statuses.append(read(y['op'])['status']);merged&=load_dom(str(y['op'])+'.domains')
    for k,z in enumerate(bankread(str(y['op'])+'.bank')):bb[k].intersection_update(z)
   md=G/'outputs'/f'{tag}_R{rnd:02}_merged.domains';merged.tofile(md);mb=G/'banks'/f'{tag}_R{rnd:02}_merged.bank';bankwrite(mb,[sorted(z) for z in bb],len(beforebank[0][0]) if beforebank[0] else 29)
   # Merge intersections, then rerun unchanged propagation to closure. This is
   # counted in the same worker-second allowance; 3 seconds were reserved.
   t=f'{tag}_R{rnd:02}_MERGE';cap=max(.05,budget-used);ip=inputcopy(t,source,cap,mb);last=calls([dict(tag=t,input=ip,cap=cap,args=['--probe','-1',str(md)])])[0];o=read(last['op']);used+=o['elapsed_seconds'];curbank=Path(str(last['op'])+'.bank');curdom=Path(str(last['op'])+'.domains');after=load_dom(curdom);afterbank=bankread(curbank);changed=beforebank!=afterbank or not np.array_equal(before,after)
   rounds.append(dict(round=rnd+1,worker_statuses=statuses,merge_status=o['status'],rows_before=sum(map(len,beforebank)),rows_after=sum(map(len,afterbank)),domain_values_before=sum(int(v).bit_count() for v in before),domain_values_after=sum(int(v).bit_count() for v in after),worker_seconds=used))
   checkpoint('PROGRESS_'+tag,rounds=rounds,worker_seconds=used)
   if o['status']=='UNSAT' or 'UNSAT' in statuses:finalstatus='UNSAT';break
   if 'CAPPED' in statuses or o['status']=='CAPPED':break
   if not changed:finalstatus='FIXPOINT';break
 finalbank=G/'banks'/(tag+'.bank');finaldom=G/'outputs'/(tag+'.domains');shutil.copyfile(curbank,finalbank);shutil.copyfile(curdom,finaldom);afterbank=bankread(finalbank);n=int(Path(bp).read_text().split()[0]);stats=ds_stats(load_dom(finaldom),n,len(initial));summary=dict(tag=tag,status=finalstatus,rounds=rounds,round_count=len(rounds),worker_seconds=used,wall_seconds=awake()-beg,rows_before=sum(map(len,initial)),rows_after=sum(map(len,afterbank)),rows_deleted=sum(map(len,initial))-sum(map(len,afterbank)),rows_after_ordinary_root=root_row_count,rows_deleted_by_probing=root_row_count-sum(map(len,afterbank)),row_counts_before=list(map(len,initial)),row_counts_after=list(map(len,afterbank)),cells_before=initialstats,cells_after=stats,root_fixed_before=initialfixed,root_fixed_after=read(last['op'])['root_fixed'],bank=pin(finalbank),domains=pin(finaldom),empty_letter=read(last['op'])['empty_letter'])
 checkpoint('PROBE_SEAL_'+tag,**summary);return summary

def truth_survived(tag,plant):
 s=read(R/('PROBE_SEAL_'+tag+'.json'));ans=truth(plant);bp=ROOT/s['bank']['path'];dom=load_dom(ROOT/s['domains']['path']).reshape((-1,2,29));k=ans['key'];banks=bankread(bp);rows=[tuple(row) in banks[x] for x,row in enumerate(k['T'])];cells=[bool(dom[x,0,r]&(1<<((row[r]+1)%29))) for x,row in enumerate(k['T']) for r in range(29)]+[bool(dom[27,0,r]&(1<<v)) for r,v in enumerate(k['q'])]
 # Verify every prefix trajectory cell, using physical deck updates.
 inp=parse_input(G/'inputs'/(tag+'_ROOT.txt'));decks={0:k['q']};pending=inp['edges'][:]
 while pending:
  next_pending=[];progress=False
  for b,c,x in pending:
   if b not in decks:next_pending.append((b,c,x));continue
   val=[decks[b][(v+1)%29] for v in k['T'][x]]
   if c in decks:assert decks[c]==val
   decks[c]=val;progress=True
  assert progress or not next_pending;pending=next_pending
 trajectory_cells=[bool(dom[27+state,0,r]&(1<<v)) for state,deck in decks.items() if state!=0 for r,v in enumerate(deck)];cells+=trajectory_cells
 checkpoint('PROBE_GRADE_'+tag,true_rows_survived=all(rows),true_key_cells_survived=all(cells),rows=rows,cell_count=len(cells),sealed_before_grade=True);assert all(rows) and all(cells),'LOST_TRUTH_CODE_BUG'

def freeze():
 checkpoint('FREEZE',status='FROZEN_BEFORE_DEV',binary=pin(G/'refill'),baseline=pin(G/'baseline'),sources=[pin(ROOT/'scripts'/s) for s in ('pr1380_refill.cpp','pr1380_baseline.cpp','pr1380_support.h','pr1380_build.py')],driver=pin(Path(__file__)),probe='root propagation; synchronous two-worker rounds partition rows by letter parity and Q forward name cells by position parity; assign, existing propagation, delete only on completed contradiction; intersect snapshots and propagate; repeat to fixpoint/1500 worker-s including root/merge',probe_cap_worker_seconds=1500,decoder='same1370 MRV/activity/needed-cell choice, S5 priority, 20000/256MiB frontier; gap 0.0053324276789199401',decode_cap=1200,synthetic_only=True,hidden_name_cells='29 Q forward cells, card labels0..28; inverse assignment is equivalent and handled by reduce',certificate_adapter='Self-contained support header to avoid opening non-allowlisted frozen1298 source; off mode checked against frozen native executable and instrumented frozen-source baseline',replay='two native60s runs per input and frozen-source observational baseline; common expansion-count replay required because time caps admit different node counts',stage_caps=[2400,3600,5100,1500])


def parse_input(path):
 lines=Path(path).read_text().splitlines();h=lines[0].split();n,a=int(h[0]),int(h[1]);q=list(map(int,lines[1].split()));T=[list(map(int,l.split())) for l in lines[2:2+a]];i=2+a;states,ne,no=map(int,lines[i].split());i+=1;edges=[list(map(int,l.split())) for l in lines[i:i+ne]];i+=ne;obs=[list(map(int,l.split())) for l in lines[i:i+no]];i+=no;i+=1;msg=int(lines[i]);i+=1;cts=[];crs=[]
 for line in lines[i:i+msg]:
  z=list(map(int,line.split()));length=z[0];cts.append(z[1:1+length]);crs.append([None if x<0 else x for x in z[1+length:]])
 return dict(n=n,a=a,readers=readers(n,a),q=q,T=T,states=states,edges=edges,obs=obs,ciphertext=cts,crib=crs,language='en')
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
def comparable(o):
 return {k:v for k,v in o.items() if k not in ('elapsed_seconds','root_seconds','first_certificate_seconds','peak_rss_bytes','peak_trail_entries')}
def stage0():
 began=clock('STAGE0_BEGIN');checks=[]
 # Reconstruct the original oracle set using only allowlisted saved data.
 oracle=bankread(BR/'banks/toy_deleted.bank');tr=truth('EN1')['key'];assert tuple(tr['T'][23]) not in oracle[23];oracle[23].append(tuple(tr['T'][23]));oracle=[sorted(b) for b in oracle];ob=G/'banks/EN1_oracle.bank';bankwrite(ob,oracle,29)
 checkpoint('ORACLE_RECONSTRUCTION',source=pin(BR/'banks/toy_deleted.bank'),restored_letter=23,bank=pin(ob),construction='Restore saved known-key true row23 to1376 deletion toy; set matches the1376 original oracle')
 source=LB/'inputs/TOY_MULTI_BEAM.txt';brute,keys,total=brute_toy(source)
 toyprobe=probe_bank('TOY7',source,LB/'banks/toy.bank',60);xx=calls([dict(tag='TOY7_OFF',input=inputcopy('TOY7_OFF',source,20),cap=20),dict(tag='TOY7_ON',input=inputcopy('TOY7_ON',source,20,ROOT/toyprobe['bank']['path']),cap=20,args=['--domains',str(ROOT/toyprobe['domains']['path'])])]);assert all(textset(x)==brute for x in xx);assert all(read(x['op'])['status']=='ALL' for x in xx)
 checks.append(dict(check='7card_exhaustive',pass_check=True,distinct_texts=len(brute),legal_keys=keys,total_key_combinations=total,off_nodes=read(xx[0]['op'])['nodes'],on_nodes=read(xx[1]['op'])['nodes']))
 # Known-key controls on all nine lengths for every previously opened dev plant.
 configs=[]
 for tag in ('EN1','EN_a','FI0','FI_a'):
  ans=truth(tag);p=read(packet(tag));assert physical(ans['plaintext'],ans['key'],29)==p['ciphertext'];w=dict(**ans['key'],plaintext=ans['plaintext']);auditbatch([w],p)
  configs.append(dict(tag='ROUND_'+tag,input=inputcopy('ROUND_'+tag,BR/'inputs'/('ROUND_'+tag+'.txt'),10),cap=10))
 for i in range(0,4,2):
  for x in calls(configs[i:i+2]):assert read(x['op'])['certified_best']['plaintext']==truth(x['c']['tag'][6:])['plaintext']
 checks.append(dict(check='known_key_roundtrips',pass_check=True,cases=4,messages=36,characters=4108,lengths=list(map(len,read(packet('EN1'))['ciphertext']))))
 # Two 60-second operational replays, plus a frozen-source observational hash.
 replays=[]
 for label,src,bp in [('ORACLE',BR/'inputs/ORACLE_REPLAY.txt',ob),('MAIN',BR/'inputs/MAIN_EN_a.txt',bank('EN_a'))]:
  off=calls([dict(tag=label+'_FROZEN60',binary=LB/'refill',input=inputcopy(label+'_FROZEN60',src,60,bp),cap=60,args=['keys']),dict(tag=label+'_OFF60',input=inputcopy(label+'_OFF60',src,60,bp),cap=60)])[0:]
  by={x['c']['tag']:x for x in off};fr=by[label+'_FROZEN60'];new=by[label+'_OFF60'];oldbest=read(fr['op'])['certified_best'];newbest=read(new['op'])['certified_best'];assert oldbest==newbest,(oldbest,newbest)
  assert textset(fr)==textset(new)
  bb=calls([dict(tag=label+'_BASE60',binary=G/'baseline',input=inputcopy(label+'_BASE60',src,60,bp),cap=60)])[0]
  nn=max(2,int(.7*min(read(bb['op'])['nodes'],read(new['op'])['nodes'])))
  yy=calls([dict(tag=label+'_BASE_SLICE',binary=G/'baseline',input=inputcopy(label+'_BASE_SLICE',src,60,bp),cap=60,args=['--nodes',nn]),dict(tag=label+'_OFF_SLICE',input=inputcopy(label+'_OFF_SLICE',src,60,bp),cap=60,args=['--nodes',nn])]);assert comparable(read(yy[0]['op']))==comparable(read(yy[1]['op']));assert textset(yy[0])==textset(yy[1]);replays.append(dict(input=label,native60_certificates_equal=True,native60_certified_best_exact=True,common_expansions=nn,expansion_hash=read(yy[0]['op'])['expansion_hash'],frozen_source_and_probe_off_equal=True,frozen_native_nodes=read(fr['op'])['nodes'],off_nodes=read(new['op'])['nodes']))
 # Full exact probing checks, with one common1500worker-s allowance per bank.
 good=probe_bank('ORACLE_NOLOSS',BR/'inputs/ORACLE_REPLAY.txt',ob);truth_survived('ORACLE_NOLOSS','EN1')
 deleted=probe_bank('DELETED_ORACLE',BR/'inputs/TOY_DELETED.txt',BR/'banks/toy_deleted.bank');proof=deleted['status']=='UNSAT'
 if not proof:
  x=calls([dict(tag='DELETED_DECODE',input=inputcopy('DELETED_DECODE',BR/'inputs/TOY_DELETED.txt',60,ROOT/deleted['bank']['path']),cap=60,args=['--domains',str(ROOT/deleted['domains']['path'])])])[0];proof=read(x['op'])['status']=='UNSAT';assert x['count']==0
 if not proof:
  exact=exact_toys();proof=exact['deleted_status']=='UNSAT' and exact['positive_status']=='ALL' and exact['positive_texts']>0
 assert proof,'DELETION_TOY_NOT_PROVEN_UNSAT'
 checks.extend([dict(check='oracle_true_rows_and_cells',pass_check=True),dict(check='deleted_true_row23',pass_check=proof,status=deleted['status'],empty_letter=deleted['empty_letter'])])
 checkpoint('STAGE0',status='PASS',checks=checks,replays=replays,seconds=clock('STAGE0_END')-began,source_scope='Only allowlisted source and binary read; self-contained evaluator validated against frozen native outputs exactly')
def stage1():
 assert read(R/'STAGE0.json')['status']=='PASS','STAGE0_STOP_RULE'
 began=clock('STAGE1_BEGIN');summaries=[]
 for tag,src,bp in [('MAIN_EN_a',BR/'inputs/MAIN_EN_a.txt',bank('EN_a')),('MAIN_FI0',BR/'inputs/MAIN_FI0.txt',bank('FI0')),('Q25_EN_a',BR/'inputs/Q25_EN_a.txt',bank('EN_a',True)),('MAIN_NULL',BR/'inputs/MAIN_NULL.txt',bank('EN_a')),('FI_a38_REPAIRED',BR/'inputs/FI_a38_REPAIRED.txt',BR/'banks/FI_a38_REPAIRED.bank')]:
  assert clock('stage1_cap')-began<3600
  summaries.append(probe_bank(tag,src,bp,min(1500,max(10,2*(3560-(awake()-read(R/'START.json')['start_awake']-began))))))
 checkpoint('STAGE1_SEALED',banks=summaries)
 for tag,plant in [('MAIN_EN_a','EN_a'),('MAIN_FI0','FI0'),('Q25_EN_a','EN_a'),('FI_a38_REPAIRED','FI_a')]:truth_survived(tag,plant)
 checkpoint('STAGE1',status='COMPLETE',seconds=clock('STAGE1_END')-began,banks=[dict(tag=s['tag'],status=s['status'],rows_deleted=s['rows_deleted'],cells_deleted=s['cells_before']['name_cell_values']-s['cells_after']['name_cell_values']) for s in summaries])


def stage2():
 assert read(R/'STAGE0.json')['status']=='PASS','STAGE0_STOP_RULE'
 began=clock('STAGE2_BEGIN');configs=[]
 for tag,src,plant,quarter in [('MAIN_EN_a','MAIN_EN_a','EN_a',False),('MAIN_FI0','MAIN_FI0','FI0',False),('MAIN_NULL','MAIN_NULL',None,False),('Q25_EN_a','Q25_EN_a','EN_a',True),('FI_a38_REPAIRED','FI_a38_REPAIRED','FI_a',False)]:
  s=read(R/('PROBE_SEAL_'+tag+'.json'));bp=ROOT/s['bank']['path'];dom=ROOT/s['domains']['path'];cap=1200
  ip=inputcopy('DECODE_'+tag,BR/'inputs'/(src+'.txt'),cap,bp);args=['--domains',str(dom)]
  if tag=='MAIN_EN_a':args+=['--logpath']
  pp=BR/'inputs/MAIN_NULL.json' if plant is None else packet(plant,quarter)
  configs.append(dict(tag='DECODE_'+tag,input=ip,cap=cap,args=args,plant=plant,packet=pp,bank=bp,source_tag=tag))
 xs=[]
 for i in range(0,4,2):xs+=calls(configs[i:i+2])
 remaining=min(5100-(clock('stage2_control')-began),12400-clock('control_reserve'))
 if remaining<1210:
  configs[4]['cap']=min(300,max(1,int(remaining-10)));configs[4]['input']=inputcopy(configs[4]['tag'],BR/'inputs/FI_a38_REPAIRED.txt',configs[4]['cap'],configs[4]['bank'])
 xs+=calls([configs[4]])
 checkpoint('STAGE2_SEALED',runs=[dict(tag=x['c']['tag'],seal=pin(R/('SEAL_'+x['c']['tag']+'.json'))) for x in xs])
 rows=[]
 for x in xs:
  c=x['c'];row=grade(x,c['plant'],read(c['packet']),c['bank']);old=read(BR/'outputs'/(c['source_tag']+'.json'));row['baseline1376']={k:old.get(k) for k in ('status','nodes','failures','elapsed_seconds','root_fixed','frontier_peak','maximum_depth','distinct_texts')};row['baseline1376']['nodes_per_second']=old['nodes']/old['elapsed_seconds'];checkpoint('COMPARE_'+c['source_tag'],**row);rows.append(row)
 # The no-loss control remains a required outcome, not a reason to alter search.
 control=next(r for r in rows if r['tag']=='DECODE_FI_a38_REPAIRED')
 checkpoint('STAGE2',status='COMPLETE',seconds=clock('STAGE2_END')-began,rows=rows,control_kept=control['returned_correct']==1027)

def diagnose_path():
 p=G/'outputs/DECODE_MAIN_EN_a.json.path.bin';ans=truth('EN_a')['key'];tv=[(v+1)%29 for row in ans['T'] for v in row]+ans['q'] if 'T' in ans else [(v+1)%29 for row in ans['key']['T'] for v in row]+ans['key']['q'];want=np.array([1<<v for v in tv],dtype=np.uint32);record=4+4*len(tv);bydepth={};firstwrong=None;firstwrongcells=None;ordinal=0;hh=hashlib.sha256()
 with p.open('rb') as f:
  while True:
   b=f.read(record)
   if not b:break
   assert len(b)==record;hh.update(b);depth=struct.unpack('<I',b[:4])[0];dom=np.frombuffer(b[4:],dtype='<u4');wrong=np.flatnonzero((dom&want)==0);ok=len(wrong)==0;ordinal+=1
   row=bydepth.setdefault(depth,dict(depth=depth,expanded=0,truth_compatible=0,first_best_truth_compatible=bool(ok),first_best_ordinal=ordinal));row['expanded']+=1;row['truth_compatible']+=int(ok)
   if not ok and firstwrong is None:
    firstwrong=dict(expansion=ordinal,depth=depth);firstwrongcells=[dict(letter=int(v)//29 if int(v)<27*29 else 'Q',position=int(v)%29,truth_value=tv[int(v)],mask=int(dom[int(v)])) for v in wrong[:20]]
 assert ordinal==read(G/'outputs/DECODE_MAIN_EN_a.json')['nodes']
 checkpoint('TRUE_PATH',log=pin(p),expansions=ordinal,expansion_hash=read(G/'outputs/DECODE_MAIN_EN_a.json')['expansion_hash'],first_wrong_commitment=firstwrong,first_wrong_cells=firstwrongcells,depths=list(bydepth.values()),truth_used_only_after_stage2_seal=True,logging='Every expanded current-best state records forward key domains; guesses are key cells, so removal of a planted value identifies the first wrong commitment. Logging does not alter search variables or hash.')
 # A short equal-node replay proves path logging has no effect on expansion order.
 s=read(R/'PROBE_SEAL_MAIN_EN_a.json');nodes=min(1000,ordinal);src=BR/'inputs/MAIN_EN_a.txt';bp=ROOT/s['bank']['path'];dom=ROOT/s['domains']['path'];xx=calls([dict(tag='LOG_AUDIT_OFF',input=inputcopy('LOG_AUDIT_OFF',src,90,bp),cap=90,args=['--domains',str(dom),'--nodes',nodes]),dict(tag='LOG_AUDIT_ON',input=inputcopy('LOG_AUDIT_ON',src,90,bp),cap=90,args=['--domains',str(dom),'--nodes',nodes,'--logpath'])]);assert comparable(read(xx[0]['op']))==comparable(read(xx[1]['op']));checkpoint('LOG_HASH_AUDIT',status='PASS',nodes=nodes,expansion_hash=read(xx[0]['op'])['expansion_hash'])
def stage3():
 began=clock('STAGE3_BEGIN');diagnose_path();stage=read(R/'STAGE2.json');certs=sum(r['certified_texts'] for r in stage['rows']);missing=None
 if certs:
  missing=probe_bank('EN1_MISSING23',BR/'inputs/EN138_ROOT.txt',bank('EN1'),min(1500,max(1,2*(1400-(clock('stage3_probe')-began)))))
 checkpoint('STAGE3',status='COMPLETE',seconds=clock('STAGE3_END')-began,missing23_probe=missing,certified_any=bool(certs))
 rows={r['tag']:r for r in stage['rows']};go=all(rows['DECODE_'+t]['returned_correct'] is not None and rows['DECODE_'+t]['returned_correct']>=1007 for t in ('MAIN_EN_a','MAIN_FI0')) and stage['control_kept'] and rows['DECODE_MAIN_NULL']['null_clean']
 if go:
  checkpoint('FRESH_HANDOFF',status='FROZEN_LANE3_LATER',run_fresh_here=False,cases='2EN+2FI new unused3/8 plants plus matched null',bank_generator='frozen1358',probing=read(R/'FREEZE.json'),repair='After probing only root UNSAT: frozen1376 single-letter60s sweep and repair selection; probe/decode under frozen settings',decoder_binary=pin(G/'refill'),S=[pin(LB/f'S_{la}.bin') for la in ('en','fi')],decode_cap=1200,probe_worker_cap=1500,gate='at least3/4>=1007/1027 plus every residual certified ciphertext-equivalent by legal key and exact all-nine replay; null clean; all outputs sealed before grading')
 checkpoint('HANDOFF_DECISION',written=go,reason='Both main3/8 plants, no-loss control and null pass' if go else 'Required main3/8 returns/control/null do not all pass',fresh_runs=0)

def exact_toys():
 clock('exact_toys_before');configs=[]
 for name,tag in [('DELETED_EXACT','DELETED_ORACLE'),('ORACLE_EXACT','ORACLE_NOLOSS')]:
  s=read(R/('PROBE_SEAL_'+tag+'.json'));d=load_dom(ROOT/s['domains']['path']).reshape((-1,2,29));q=[]
  for mask in d[27,0]:assert int(mask).bit_count()==1;q.append(int(mask).bit_length()-1)
  banks=bankread(ROOT/s['bank']['path']);p=read(packet('EN1'));lines=['29 27 600',' '.join(map(str,q))]
  for rows in banks:lines.append(str(len(rows)));lines.extend(' '.join(map(str,row)) for row in rows)
  lines.append(str(len(p['ciphertext'])))
  for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
  ip=G/'inputs'/(name+'.txt')
  if not ip.exists():ip.write_text('\n'.join(lines)+'\n')
  configs.append(dict(tag=name,binary=G/'toycheck',input=ip,cap=600))
 checkpoint('EXACT_TOY_PROTOCOL',binary=pin(G/'toycheck'),source=pin(ROOT/'scripts/pr1380_toycheck.cpp'),cap=600,algorithm='Exhaustive chronological whole-row assignment on first emitted use; rows never used have no effect and are completed canonically; all root Q cells singleton; exact full ciphertext reader/prefix constraints; no truth passed to helper',frozen_probe_unchanged=True)
 pending=[c for c in configs if not (G/'outputs'/(c['tag']+'.json')).exists()]
 if pending:calls(pending)
 neg=compact_native(G/'outputs/DELETED_EXACT.json');pos=compact_native(G/'outputs/ORACLE_EXACT.json');
 if neg['status']=='ALL' and neg['distinct_texts']:
  checkpoint('STAGE0',status='FAIL_REQUIRED_UNSAT_PREMISE',stop_required=True,deleted_status=neg['status'],deleted_distinct_texts=neg['distinct_texts'],blocker='Deleted-row toy is SAT; mandatory Stage0 stop. Run control_finish for an independently replayed witness.')
  raise SystemExit('STAGE0_STOP: deleted-row oracle is satisfiable')
 flat=truth('EN1')['plaintext'];old=[json.loads(l)['witness']['plaintext'] for l in (G/'outputs/ORACLE_OFF60_top1000.jsonl').read_text().splitlines()];out=dict(deleted_status=neg['status'],deleted_texts=neg['distinct_texts'],positive_status=pos['status'],positive_texts=pos['distinct_texts'],negative={k:v for k,v in neg.items() if k!='texts'},positive={k:v for k,v in pos.items() if k!='texts'})
 checkpoint('EXACT_TOYS',**out);return out

if __name__=='__main__':globals()[sys.argv[1]]()
