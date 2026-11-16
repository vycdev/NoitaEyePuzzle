"""ASSIGNROUND: synthetic card-puzzle assignment rounding; owned files only.

Run: python -B scripts/as1325_run.py stage0 | stage1 | pilot | known75 | controls | stage3 | audit
No Eye ciphertext or private fixture is accessed. Solver processes read input packets only.
"""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast, collections, ctypes, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, signal, subprocess, time, unicodedata
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
ROOT=Path(__file__).resolve().parents[1]; G=ROOT/'generated/as1325'; R=ROOT/'results/assignround_1325_20261116'
OLD=ROOT/'generated/hw1321'
START=dt.datetime.fromisoformat('2026-11-16T16:08:30+00:00'); LIMIT=12600; CAP=1200
PY=sys.executable;ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for d in ('tmp','cache','books','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest());tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
 with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,launch=False,**kw):
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
 event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw));assert elapsed<LIMIT,'THREE_AND_HALF_HOUR_LIMIT'
 if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
 return elapsed

def priority():
 try:os.nice(10)
 except PermissionError:pass
 qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
 if qos:qos(9,0)
def defs(path,names):
 nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'normalize','readers','inverse','defect','keygen','encrypt','decrypt'})
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'})
defs(ROOT/'scripts/tq1283_model.py',{'source','Union','lm_score'})
def support(p):return sum(i!=v for i,v in enumerate(p))
def legal(key,n,a=27,law='W4'):
 if sorted(key['q'])!=list(range(n)) or len(key['T'])!=a or key['T'][0]!=list(range(n)):return False
 rs=readers(n,a)
 for j,t in enumerate(key['T']):
  if sorted(t)!=list(range(n)):return False
  if law in ('W4','W8') and support(t)>int(law[1:]):return False
  if law=='L1249' and (defect(t)>2 or defect(t)%2):return False
  if any((t[r]+1)%n==rs[j] for r in rs):return False
 return True

def certificate(p,key,text,law='W4'):
 return (len(text)==9 and list(map(len,text))==L and legal(key,p['n'],p['a'],law)
  and decrypt(p['ciphertext'],key,p['n'])==text and encrypt(text,key,p['n'])==p['ciphertext']
  and all(x is None or x==v for rr,tt in zip(p['crib'],text)for x,v in zip(rr,tt)))
def child(args,tag,cap=120):
 clock('launch_'+tag,launch=True);beg=time.monotonic();log=G/'tmp'/(tag+'.log')
 with log.open('w')as fd:
  c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
  event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,args=list(map(str,args)),cap=cap))
  try:rc=c.wait(timeout=max(1,min(cap,LIMIT-clock('child_deadline')-100)))
  finally:
   if c.poll()is None:c.kill();c.wait()
   event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
 assert rc==0,(tag,rc,log.read_text()[-2500:]);return time.monotonic()-beg

def move_enum(n):
 sites=[];images=[];types=[]
 def emit(s,v,typ):sites.append(list(s)+[0]*(4-len(s)));images.append(list(v)+[0]*(4-len(v)));types.append(typ)
 emit((),(),0)
 for x,y in itertools.combinations(range(n),2):emit((x,y),(y,x),2)
 for x,y,z in itertools.combinations(range(n),3):emit((x,y,z),(y,z,x),3);emit((x,y,z),(z,x,y),3)
 for s in itertools.combinations(range(n),4):
  for perm in itertools.permutations(s):
   if any(x==y for x,y in zip(s,perm)):continue
   row=list(range(n))
   for x,y in zip(s,perm):row[x]=y
   emit(s,perm,4 if defect(row)==3 else 22)
 return np.asarray(sites,dtype=np.uint8),np.asarray(images,dtype=np.uint8),np.asarray(types,dtype=np.uint8)
def fullrow(s,v,n=29):
 row=list(range(n))
 for x,y in zip(s,v):
  if x!=y:row[int(x)]=int(y)
 return row

def wkey(seed):
 rng=random.Random(seed);rs=readers(29);D=np.load(G/'moves.npz');S,V=D['sites'],D['images'];T=[list(range(29))];attempts=[1]
 for j in range(1,27):
  tries=0
  while True:
   tries+=1;ix=rng.randrange(len(S));p=fullrow(S[ix],V[ix])
   if all((p[r]+1)%29!=rs[j] for r in rs):break
  T.append(p);attempts.append(tries)
 q=list(range(29));rng.shuffle(q);key=dict(q=q,T=T)
 assert legal(key,29)and sum(defect(t)%2==1 for t in T)>=8
 return key,attempts

def keyfile(path,key):Path(path).write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
def loadkey(path):
 z=list(map(int,Path(path).read_text().split()));assert len(z)==29*28
 return dict(q=z[:29],T=[z[29+j*29:29+(j+1)*29]for j in range(27)])

def round_w4(soft,out):
 z=np.load(soft);T=z['T'];Q=z['Q'];D=np.load(G/'moves.npz');S,V=D['sites'].astype(int),D['images'].astype(int)
 q=linear_sum_assignment(-np.log(np.maximum(Q.T,1e-250)))[1].tolist();rows=[];rs=readers(29);lookup=np.zeros(29,dtype=bool);lookup[rs]=True
 for j in range(27):
  if not j:rows.append(list(range(29)));continue
  W=np.log(np.maximum(T[j],1e-250));scores=(W[S,V]-W[S,S]).sum(axis=1)
  f=(rs[j]-1)%29;pre=np.full(len(S),f)
  # Padding has image0, which is harmless unless f=0. Overwrite only real support.
  for k in range(4):pre=np.where((V[:,k]==f)&(S[:,k]!=V[:,k]),S[:,k],pre)
  scores[lookup[pre]]=-np.inf;ix=int(np.argmax(scores));rows.append(fullrow(S[ix],V[ix]))
 key=dict(q=q,T=rows);assert legal(key,29);keyfile(out,key);return key

def rank_moves(soft,key):
 z=np.load(soft);D=np.load(G/'moves.npz');S,V=D['sites'].astype(int),D['images'].astype(int);rs=readers(29);rr=[]
 for j in range(27):
  W=np.log(np.maximum(z['T'][j],1e-250));base=np.diag(W).sum();scores=base+(W[S,V]-W[S,S]).sum(axis=1)
  f=(rs[j]-1)%29;pre=np.full(len(S),f)
  for k in range(4):pre=np.where((V[:,k]==f)&(S[:,k]!=V[:,k]),S[:,k],pre)
  ok=~np.isin(pre,rs);true=sum(W[r,v]for r,v in enumerate(key['T'][j]));best=float(scores[ok].max()) if j else true
  rr.append(dict(letter=j,rank=1+int(np.count_nonzero(scores[ok]>true+1e-8))if j else 1,legal_candidates=int(ok.sum())if j else 1,true_score=float(true),best_score=best,true_maximum=bool(abs(best-true)<1e-8)))
 return rr

def setup_soft():
 defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'})
 defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'})
 defs(ROOT/'scripts/tq1283_soft.py',{'prepare'})

def assign(W,bonus=0.,rs=None,j=None):
 """Exact maximum over all permutations, with optional fixed-point reward.

 The no-double rule forbids single assignment edges, hence remains exact.
 A support penalty is not an exact hard-cardinality solver.
 """
 n=len(W);A=np.asarray(W,dtype=float).copy()+bonus*np.eye(n)
 if rs is not None:A[np.asarray(rs),(rs[j]-1)%n]=-np.inf
 row=linear_sum_assignment(-A)[1]
 return row.tolist(),float(A[np.arange(n),row].sum())

def round_assignment(soft,out,law,bonus=None):
 z=np.load(soft);n=len(z['Q']);rs=readers(n)
 if bonus is None:bonus=read(R/'LAMBDA_FREEZE.json')['selected_lambda']
 q=assign(np.log(np.maximum(z['Q'].T,1e-250)))[0];rows=[];details=[]
 for j in range(27):
  if j==0:rows.append(list(range(n)));continue
  W=np.log(np.maximum(z['T'][j],1e-250));lam=bonus;trials=[]
  # A fixed, source-independent penalty path supplies a legal <=8 proposal.
  # Every point is an exact all-permutation assignment. This does not claim
  # an exact optimum over the hard support-constrained family.
  while True:
   row,value=assign(W,lam,rs,j);s=support(row)
   trials.append(dict(bonus=lam,support=s,penalised_score=value))
   if law not in ('W4','W8') or s<=int(law[1:]):break
   lam=max(.01,lam*2)
   assert lam<=1e7,'PENALTY_PATH_DID_NOT_REACH_SPARSE_ROW'
  rows.append(row);details.append(dict(letter=j,trials=trials,raw_score=float(W[np.arange(n),row].sum())))
 key=dict(q=q,T=rows);assert legal(key,n,law=law);keyfile(out,key)
 write(str(out)+'.assignment.json',dict(law=law,base_lambda=bonus,rows=details))
 return key

def broadkey(seed,law):
 rng=random.Random(seed);n=29;rs=readers(n);T=[list(range(n))];tries=[1]
 der=[1,0]
 for k in range(2,9):der.append((k-1)*(der[-1]+der[-2]))
 weights=[math.comb(n,k)*der[k]for k in range(9)]
 for j in range(1,27):
  count=0
  while True:
   count+=1;p=list(range(n))
   if law=='free':rng.shuffle(p)
   else:
    k=rng.choices(range(9),weights=weights)[0];s=rng.sample(range(n),k);v=s[:]
    while k:
     rng.shuffle(v)
     if all(x!=y for x,y in zip(s,v)):break
    for x,y in zip(s,v):p[x]=y
   if all((p[r]+1)%n!=rs[j]for r in rs):break
  T.append(p);tries.append(count)
 q=list(range(n));rng.shuffle(q);key=dict(q=q,T=T);assert legal(key,n,law=law)
 return key,tries

def build_assignment():
 for name,flags in [('w8',['-DASSIGNROUND_W8']),('free',[])]:
  child(['clang++','-O3','-std=c++17',*flags,ROOT/'scripts/as1325_search.cpp','-o',G/name],'compile_'+name,120)
 # Frozen W4 implementation is copied; foreign owned files stay untouched.
 child(['clang++','-O3','-std=c++17','-DHEAVYMOVE_W4',ROOT/'scripts/hw1321_search.cpp','-o',G/'w4'],'compile_frozen_w4',120)
 for lang in ('en','fi'):
  for ext in ('npz','bin'):shutil.copyfile(OLD/f'lm_{lang}.{ext}',G/f'lm_{lang}.{ext}')
 shutil.copyfile(OLD/'moves.npz',G/'moves.npz')
 dump('BUILD',dict(source=pin(ROOT/'scripts/as1325_search.cpp'),base=pin(ROOT/'scripts/hw1321_search.cpp'),changes='Only randomrow replaced by uniform W8/free moves, identity letter0; all other native code unchanged.',binaries=[pin(G/n)for n in ('w8','free','w4')],LM=[pin(G/f'lm_{l}.bin')for l in ('en','fi')]))

def stage0():
 priority();clock('stage0_before',launch=True)
 dump('START',dict(start_utc=START.isoformat(),hard_awake_seconds=LIMIT,free_bytes=49200000*1024,free_GiB=49200000/1024**2,workers=2,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),synthetic_only=True,owned=['scripts/as1325_*','generated/as1325/','results/assignround_1325_20261116/','notes/ASSIGNROUND_20261116.md','notes/pending/step1325_IDEAS_ROWS.md'],allowlist='Named1283/1321 code, synthetic plants/score tables and public geometry; source reservation metadata. No Eye ciphertext or private fixture.'))
 build_assignment();rng=np.random.default_rng(1325000);P=np.asarray(list(itertools.permutations(range(7))));ix=np.arange(7);tests=[]
 for k in range(200):
  W=rng.normal(size=(7,7));raw=W[ix,P].sum(axis=1);fixed=(P==ix).sum(axis=1)
  for lam in (0.,.25,1.,4.,16.):
   p,value=assign(W,lam);expected=float((raw+lam*fixed).max());assert abs(value-expected)<1e-10
   rs=[0,1,3,5];j=k%4;ok=~np.any(P[:,rs]==(rs[j]-1)%7,axis=1)
   p2,value2=assign(W,lam,rs,j);expected2=float((raw+lam*fixed)[ok].max());assert abs(value2-expected2)<1e-10
  tests.append(k)
 checks=[]
 for law in ('W8','free'):
  for lang in ('en','fi'):
   key,tries=broadkey(1325001+10*(law=='free')+(lang=='fi'),law)
   rr=random.Random(1325999);pt=[[rr.randrange(27)for _ in range(n)]for n in L];ct=encrypt(pt,key,29)
   p=dict(n=29,a=27,readers=readers(29),ciphertext=ct,crib=pt,language=lang)
   assert certificate(p,key,pt,law);tag='known_'+law+'_'+lang;ip=G/'tmp'/(tag+'.in');wp=G/'tmp'/(tag+'.warm');op=G/'tmp'/(tag+'.out')
   native_input(p,ip);keyfile(wp,key);child([G/law.lower(),ip,G/f'lm_{lang}.bin',op,0,1283,wp],tag,20)
   out=parse(op);assert out['key']==key and out['plaintext']==pt and certificate(p,key,pt,law)
   checks.append(dict(law=law,language=lang,correct=1027,roundtrip=True,supports=list(map(support,key['T']))))
 # Tune on one explicitly authorized, previously solved W4 synthetic plant.
 tag='w4_en0';soft=OLD/'outputs'/('whole_'+tag+'.soft.npz');a=read(OLD/'answers'/(tag+'.json'))
 reference=loadkey(OLD/'outputs'/('whole_'+tag+'.warm'));used=set(x for row in a['plaintext']for x in row[:-1]);eligible=[j for j in used if reference['T'][j]==a['key']['T'][j]];grid=[]
 for lam in (0.,.01,.1,.25,.5,1.,2.,4.,8.,16.,32.):
  key=round_assignment(soft,G/'tmp'/f'tune_{lam}.warm','free',lam)
  retained=[j for j in eligible if key['T'][j]==reference['T'][j]]
  grid.append(dict(bonus=lam,eligible=len(eligible),retained=len(retained),lost=sorted(set(eligible)-set(retained)),max_support=max(map(support,key['T']))))
 best=max(grid,key=lambda x:(x['retained'],-x['bonus']));bonus=best['bonus']
 dump('LAMBDA_FREEZE',dict(utc=utc(),selected_lambda=bonus,tuning_plant=tag,grid=grid,selection='Most recovered used exact true rows retained, smallest lambda tie-break; one plant only.',W8_rule='Starting at frozen lambda, double (zero becomes.01) until support<=8; exact penalised assignment at every point. No claim of exact hard-support optimum.',free_rule='One exact assignment at frozen lambda; no support restriction.'))
 no_loss=[]
 for tag in ('w4_en0','w4_en1','w4_fi0','w4_fi1'):
  a=read(OLD/'answers'/(tag+'.json'));old=loadkey(OLD/'outputs'/('whole_'+tag+'.warm'));used=set(x for row in a['plaintext']for x in row[:-1]);eligible=[j for j in used if old['T'][j]==a['key']['T'][j]]
  key=round_assignment(OLD/'outputs'/('whole_'+tag+'.soft.npz'),G/'tmp'/(tag+'.warm'),'free',bonus)
  lost=[j for j in eligible if key['T'][j]!=old['T'][j]]
  no_loss.append(dict(tag=tag,eligible_used_rows=len(eligible),retained=len(eligible)-len(lost),lost=lost,names_correct=sum(x==y for x,y in zip(key['q'],a['key']['q'])),supports=list(map(support,key['T']))))
 dump('STAGE0',dict(status='PASS',random_tables=200,permutations_per_table=5040,lambda_grid=[0,.25,1,4,16],assignment_brute_maxima=1000,masked_assignment_brute_maxima=1000,known_key_roundtrips=checks,W4_no_loss=no_loss,all_W4_used_recovered_rows_retained=all(not r['lost']for r in no_loss),lambda_frozen=bonus))
 clock('stage0_checkpoint');print('STAGE0_PASS',json.dumps(no_loss),flush=True)

def solve(ip,op,law):
 priority();beg=time.monotonic();p=read(ip);stem=Path(op).with_suffix('');nativein=str(stem)+'.in';nativeout=str(stem)+'.native';warm=str(stem)+'.warm'
 native_input(p,nativein);setup_soft();soft=prepare(p,stem,120)
 if law=='W4':round_w4(str(stem)+'.soft.npz',warm)
 else:round_assignment(str(stem)+'.soft.npz',warm,law)
 init=str(stem)+'.initial';exe=G/law.lower()
 child([exe,nativein,G/f'lm_{p["language"]}.bin',init,0,1283,warm],stem.name+'_initial',15)
 remaining=CAP-(time.monotonic()-beg)-3;assert remaining>1
 child([exe,nativein,G/f'lm_{p["language"]}.bin',nativeout,remaining,1283,warm],stem.name+'_anneal',remaining+2)
 out=parse(nativeout);out.update(law=law,seconds=time.monotonic()-beg,certificate=certificate(p,out['key'],out['plaintext'],law),warm=parse(init))
 assert out['seconds']<=CAP and legal(out['key'],29,law=law);write(op,out)

def row_diagnosis(soft,key):
 z=np.load(soft);rs=readers(29);rr=[];lam=read(R/'LAMBDA_FREEZE.json')['selected_lambda']
 for j in range(27):
  W=np.log(np.maximum(z['T'][j],1e-250));true=np.asarray(key['T'][j]);ranks=(W>W[np.arange(29),true,None]+1e-8).sum(axis=1)+1
  if j==0:best=true.tolist();score=float(W[np.arange(29),true].sum());optimal=True
  else:best,_=assign(W,lam,rs,j);A=W+lam*np.eye(29);score=float(A[np.arange(29),best].sum());optimal=bool(abs(score-float(A[np.arange(29),true].sum()))<=1e-8)
  rr.append(dict(letter=j,true_entry_ranks=ranks.tolist(),true_row_is_assignment_maximum=optimal,permutation_rank=1 if optimal else None,permutation_rank_lower_bound=1 if optimal else 2,rank_scope='Exact per-entry ranks among29 columns; exact whole-permutation rank1 when tied for maximum, otherwise at least2. Not enumeration of29! permutations.',best_penalised_score=score,true_penalised_score=float((W+lam*np.eye(29))[np.arange(29),true].sum()),assignment_correct_entries=int(sum(x==y for x,y in zip(best,true)))))
 return rr

def grade(tag,p,op):
 a=read(G/'answers'/(p['answer_tag']+'.json'));o=read(op);key=o['key'];true=a['key'];text=o['plaintext'];warm=o['warm']
 cor=sum(x==y for rr,tt in zip(a['plaintext'],text)for x,y in zip(rr,tt));cert=certificate(p,key,text,o['law']);assert cert==o['certificate']
 replay=encrypt(text,key,29);decoded=decrypt(p['ciphertext'],key,29)
 misses=[dict(message=b,position=t,expected=y,actual=x)for b,(cc,rr)in enumerate(zip(p['ciphertext'],replay))for t,(x,y)in enumerate(zip(rr,cc))if x!=y]
 return dict(tag=tag,language=p['language'],law=o['law'],known=sum(x is not None for row in p['crib']for x in row),correct=cor,certificate=cert,pass_rule=bool(cert and cor>=1007),names=sum(x==y for x,y in zip(true['q'],key['q'])),exact_move_rows=sum(x==y for x,y in zip(true['T'],key['T'])),reader_hits=o['reader_hits'],crib_hits=o['crib_hits'],lm=o['lm'],seconds=o['seconds'],proposals=o['proposals'],warm_correct=sum(x==y for rr,tt in zip(a['plaintext'],warm['plaintext'])for x,y in zip(rr,tt)),warm_reader_hits=warm['reader_hits'],warm_crib_hits=warm['crib_hits'],max_support=max(map(support,key['T'])),residuals_equivalent=cert,residual_differences=1027-cor if cert else None,certificate_failure=dict(legal=legal(key,29,law=o['law']),decoded_all=decoded is not None,decode_equals_selected=decoded==text,exact_replay=not misses,replay_mismatches=len(misses),first_replay_mismatches=misses[:5]),true_row_scores=row_diagnosis(str(Path(op).with_suffix(''))+'.soft.npz',true))

def batch(stage,jobs):
 clock(stage+'_before');rows=[]
 for offset in range(0,len(jobs),2):
  if LIMIT-clock(stage+'_pair_budget')<CAP+160:
   dump(stage,dict(status='TIME_LIMIT',rows=rows,unrun=[j['tag']for j in jobs[offset:]],reason='Hard12600s cap cannot reserve1200s pair plus160s closeout.'));return rows
  active=[]
  try:
   for job in jobs[offset:offset+2]:
    tag=job['tag'];p=read(G/'inputs'/(job['plant']+'.json'));a=read(G/'answers'/(job['plant']+'.json'))
    p.update(crib=[[x if t<int(len(row)*job['fraction'])else None for t,x in enumerate(row)]for row in a['plaintext']],answer_tag=job['plant'])
    ip=G/'inputs'/(tag+'.json');write(ip,p);op=G/'outputs'/(tag+'.json');clock('launch_worker_'+tag,launch=True)
    fd=(G/'tmp'/(tag+'_worker.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',str(Path(__file__)),'solve',str(ip),str(op),job['law']],stdout=fd,stderr=subprocess.STDOUT,start_new_session=True)
    event('WORKERS',dict(event='launch',tag=tag,pid=c.pid,cap=CAP+8));active.append(dict(c=c,fd=fd,beg=beg,job=job,p=p,op=op,reaped=False))
   for st in active:
    c=st['c'];rc=c.wait(timeout=max(1,CAP+8-(time.monotonic()-st['beg'])));st['fd'].close();st['reaped']=True
    event('WORKERS',dict(event='reap',tag=st['job']['tag'],pid=c.pid,returncode=rc,reaped=True,seconds=time.monotonic()-st['beg']));assert rc==0,(st['job'],(G/'tmp'/(st['job']['tag']+'_worker.log')).read_text()[-2500:])
  finally:
   for st in active:
    if not st['reaped']:
     if st['c'].poll()is None:os.killpg(st['c'].pid,signal.SIGTERM)
     try:st['c'].wait(timeout=5)
     except subprocess.TimeoutExpired:os.killpg(st['c'].pid,signal.SIGKILL);st['c'].wait()
     st['fd'].close();event('WORKERS',dict(event='reap',tag=st['job']['tag'],pid=st['c'].pid,returncode=st['c'].returncode,reaped=True,interrupted=True))
  dump('SEAL_'+stage+'_'+str(offset),dict(utc=utc(),outputs=[pin(st['op'])for st in active]))
  for st in active:rows.append(grade(st['job']['tag'],st['p'],st['op']))
  dump(stage,dict(status='COMPLETE'if offset+2>=len(jobs)else'CHECKPOINT',rows=rows,passes=sum(r['pass_rule']for r in rows)))
  clock(stage+'_pair_checkpoint',offset=offset);print(json.dumps([{k:v for k,v in r.items()if k!='true_row_scores'}for r in rows]),flush=True)
 return rows

def job(tag,plant,law,fraction=.75):return dict(tag=tag,plant=plant,law=law,fraction=fraction)

def runstage(mode):
 if mode=='pilot':batch('PILOT',[job('whole_'+law+'_'+lang,'pilot_'+law+'_'+lang,law,1.)for law in ('W8','free')for lang in ('en','fi')])
 elif mode=='known75':
  assert read(R/'PILOT.json')['passes']>=3,'WHOLE_TEXT_PILOT_BELOW3_OF4_STOP'
  batch('KNOWN75',[job('p75_'+law+'_'+lang+str(i),'p75_'+law+'_'+lang+str(i),law)for law in ('W8','free')for lang in ('en','fi')for i in range(2)])
 elif mode=='controls':
  assert read(R/'PILOT.json')['passes']>=3
  batch('CONTROLS',[job('null_'+law,'null_'+law,law)for law in ('W8','free')]+[job('narrow_'+lang,'narrow_'+lang,'free')for lang in ('en','fi')])
 elif mode=='stage3':
  assert read(R/'PILOT.json')['passes']>=3
  batch('STAGE3',[job('p50_'+p,p,'W4',.5)for p in ('w4_en1','w4_fi0','w4_fi1')])

if __name__=='__main__':
 priority();mode=sys.argv[1]
 if mode=='stage0':stage0()
 elif mode=='solve':solve(*sys.argv[2:])
 elif mode in ('pilot','known75','controls','stage3'):runstage(mode)
