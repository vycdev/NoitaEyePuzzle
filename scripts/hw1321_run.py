"""HEAVYMOVE: synthetic card-puzzle law widening; owned files only.

Run: python -B scripts/hw1321_run.py stage0 | stage1 | pilot | known75 | controls | stage3 | audit
No Eye ciphertext or private fixture is accessed. Solver processes read input packets only.
"""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast, collections, ctypes, datetime as dt, hashlib, html, itertools, json, math, random, re, shutil, signal, subprocess, time, unicodedata
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
ROOT=Path(__file__).resolve().parents[1]; G=ROOT/'generated/hw1321'; R=ROOT/'results/heavymove_1321_20261111'
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle/generated/tc1309')
START=dt.datetime.fromisoformat('2026-11-11T14:19:21+00:00'); LIMIT=12600; CAP=1200
PY='/Users/vycdev/eyeloop/venv/bin/python';ABC='abcdefghijklmnopqrstuvwxyz '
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
  if law=='W4' and support(t)>4:return False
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

def solve(ip,op,law):
 priority();beg=time.monotonic();p=read(ip);stem=Path(op).with_suffix('');nativein=str(stem)+'.in';nativeout=str(stem)+'.native';warm=str(stem)+'.warm'
 native_input(p,nativein);setup_soft();has_known=any(x is not None for row in p['crib']for x in row)
 soft=prepare(p,stem,120)if has_known else None
 # prepare writes the same prefix smoother's T/Q, unchanged for either law.
 if has_known:
  if law=='L1249':child([G/'narrow','--round',soft,warm],stem.name+'_round',30)
  else:round_w4(str(stem)+'.soft.npz',warm)
 init=str(stem)+'.initial';exe=G/('narrow'if law=='L1249'else'wide')
 child([exe,nativein,G/f'lm_{p["language"]}.bin',init,0,1283,warm],stem.name+'_initial',15)
 remaining=CAP-(time.monotonic()-beg)-3;assert remaining>1
 child([exe,nativein,G/f'lm_{p["language"]}.bin',nativeout,remaining,1283,warm],stem.name+'_anneal',remaining+2)
 out=parse(nativeout);out.update(law=law,seconds=time.monotonic()-beg,certificate=certificate(p,out['key'],out['plaintext'],law),warm=parse(init))
 assert out['seconds']<=CAP and legal(out['key'],29,law=law)
 write(op,out)

def make(tag,book,seed,law,fraction=.75,shuffled=False):
 pt,draws=source((ROOT/book['body']['path']).read_text(),seed,shuffled)
 key,tries=wkey(seed+10**13)if law=='W4'else keygen(seed+10**13,29)
 ct=encrypt(pt,key,29);p=dict(n=29,a=27,readers=readers(29),ciphertext=ct,crib=[[x if t<int(len(row)*fraction)else None for t,x in enumerate(row)]for row in pt],language=book['language'])
 assert decrypt(ct,key,29)==pt and all(x!=y for row in ct for x,y in zip(row,row[1:]))and certificate(p,key,pt,law)
 a=dict(key=key,plaintext=pt,seed=seed,law=law,book=book['id'],draw_offsets=draws,rejection_attempts=tries,outside_L1249=sum(defect(t)%2==1 for t in key['T']))
 write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),a)
 return dict(tag=tag,language=book['language'],law=law,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),outside_L1249=a['outside_L1249'],draws=sum(tries),rejections=sum(tries)-27)

def build():
 text=(ROOT/'scripts/tq1283_search.cpp').read_text();start=text.index('vector<int> randomrow(int j){');end=text.index('\nKey randomkey()',start)
 replacement='''vector<int> randomrow(int j){
#ifndef HEAVYMOVE_W4
'''+text[start:end].split('{',1)[1].rsplit('}',1)[0]+'''
#else
 vector<int> p(n),s(n); int total=1+n*(n-1)/2+n*(n-1)*(n-2)/3+9*n*(n-1)*(n-2)*(n-3)/24;
 do{ iota(p.begin(),p.end(),0); if(j){
  int x=ri(total),k=0;if(x>=1&&x<1+n*(n-1)/2)k=2;else if(x>=1+n*(n-1)/2&&x<1+n*(n-1)/2+n*(n-1)*(n-2)/3)k=3;else if(x)k=4;
  iota(s.begin(),s.end(),0);for(int u=0;u<k;++u)swap(s[u],s[u+ri(n-u)]);sort(s.begin(),s.begin()+k);
  if(k==2)swap(p[s[0]],p[s[1]]);
  if(k==3){int d=1+ri(2);for(int u=0;u<3;++u)p[s[u]]=s[(u+d)%3];}
  if(k==4){array<int,4>v={0,1,2,3};int choice=ri(9);do{bool der=true;for(int u=0;u<4;++u)der&=v[u]!=u;if(der&&choice--==0){for(int u=0;u<4;++u)p[s[u]]=s[v[u]];break;}}while(next_permutation(v.begin(),v.end()));}
 }}while(!rowlegal(p,j));return p;
#endif
}'''
 text=text[:start]+replacement+text[end:];(ROOT/'scripts/hw1321_search.cpp').write_text(text)
 for mode,flags in [('narrow',[]),('wide',['-DHEAVYMOVE_W4'])]:child(['clang++','-O3','-std=c++17',*flags,ROOT/'scripts/hw1321_search.cpp','-o',G/mode],'compile_'+mode,120)
 dump('BUILD',dict(base=pin(ROOT/'scripts/tq1283_search.cpp'),derived=pin(ROOT/'scripts/hw1321_search.cpp'),binaries=[pin(G/n)for n in ('narrow','wide')],changes='Only random-row generation widened; existing conjugation proposals preserve W4. Wide rounding is exact NumPy exhaustive enumeration. Evaluator/LM/names/proposal rates/temperature unchanged.'))

def stage0():
 priority();clock('stage0_before',launch=True)
 dump('START',dict(start_utc=START.isoformat(),hard_awake_seconds=LIMIT,free_bytes=shutil.disk_usage(ROOT).free,workers=2,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),synthetic_only=True,owned=['scripts/hw1321*','generated/hw1321','results/heavymove_1321_20261111','notes/HEAVYMOVE_20261111.md','notes/pending/step1321_IDEAS_ROWS.md'],allowlist='1283/1309/1316 solver code and exact synthetic positive controls; reserved-source metadata; public1279 S3 geometry; no Eye ciphertext, private fixture, or foreign job writes.'))
 build()
 for lang in ('en','fi'):
  for ext in ('bin','npz'):shutil.copyfile(OLD/f'lm_{lang}.{ext}',G/f'lm_{lang}.{ext}')
 toyS,toyV,toyT=move_enum(7);toy={tuple(fullrow(s,v,7))for s,v in zip(toyS,toyV)}
 brute={p for p in itertools.permutations(range(7))if support(p)<=4};assert toy==brute and len(toy)==407
 counts=collections.Counter(map(int,toyT));assert counts=={0:1,2:21,3:70,4:210,22:105}
 S,V,T=move_enum(29);assert len(S)==221474 and collections.Counter(map(int,T))=={0:1,2:406,3:7308,4:142506,22:71253}
 np.savez(G/'moves.npz',sites=S,images=V,types=T)
 rows=[]
 for lang in ('en','fi'):
  p=read(OLD/f'inputs/p29_{lang}.json');a=read(OLD/f'answers/p29_{lang}.json');p['crib']=a['plaintext'];wp=G/'tmp'/('true_'+lang+'.warm');keyfile(wp,a['key']);native_input(p,G/'tmp'/('known_'+lang+'.in'))
  child([G/'narrow',G/'tmp'/('known_'+lang+'.in'),G/f'lm_{lang}.bin',G/'tmp'/('known_'+lang+'.out'),0,1283,wp],'roundtrip_'+lang,15)
  o=parse(G/'tmp'/('known_'+lang+'.out'));assert o['key']==a['key']and o['plaintext']==a['plaintext']and certificate(p,o['key'],o['plaintext'])
  rows.append(dict(language=lang,characters=1027,known_key_roundtrip=True))
 # Explicitly authorized saved synthetic practice pass; no historical puzzle answer.
 p=read(OLD/'inputs/positive1.json');o=parse(OLD/'outputs/positive1.native');a=read(OLD/'answers/p29_en.json');assert certificate(p,o['key'],o['plaintext'])and o['plaintext']==a['plaintext']
 # Same exact legal rounding as1316: verify saved table gives identical key, then known key native replay.
 child([G/'narrow','--round',OLD/'outputs/positive1.prefix.soft.txt',G/'tmp/replay_round.warm'],'replay_round',30)
 assert loadkey(G/'tmp/replay_round.warm')==loadkey(OLD/'outputs/positive1.prefix.warm')
 dump('STAGE0',dict(status='PASS',roundtrips=rows,saved_75_pass_replay=True,saved_75_correct=1027,rounding_bitwise_key_equal=True,toy_counts=dict(counts),toy_all_permutations=5040,toy_accepted=len(toy),W4_counts=dict(collections.Counter(map(int,T))),W4_total=len(S),L1249_total=78562))
 clock('stage0_checkpoint')

def grade(tag,p,op):
 a=read(G/'answers'/(p.get('answer_tag',tag)+'.json'));o=read(op);true=a['key'];cor=sum(x==y for rr,tt in zip(a['plaintext'],o['plaintext'])for x,y in zip(rr,tt));warm=o['warm'];wc=sum(x==y for rr,tt in zip(a['plaintext'],warm['plaintext'])for x,y in zip(rr,tt))
 cert=certificate(p,o['key'],o['plaintext'],o['law']);assert cert==o['certificate']
 result=dict(tag=tag,language=p['language'],law=o['law'],known=sum(x is not None for row in p['crib']for x in row),correct=cor,names=sum(x==y for x,y in zip(true['q'],o['key']['q'])),exact_move_rows=sum(x==y for x,y in zip(true['T'],o['key']['T'])),certificate=cert,pass_rule=cert and cor>=1007,reader_hits=o['reader_hits'],crib_hits=o['crib_hits'],objective=o['objective'],lm=o['lm'],seconds=o['seconds'],proposals=o['proposals'],warm_correct=wc,warm_names=sum(x==y for x,y in zip(true['q'],warm['key']['q'])),warm_exact_moves=sum(x==y for x,y in zip(true['T'],warm['key']['T'])),residuals_equivalent=cert,residual_differences=1027-cor if cert else None)
 if o['law']=='W4'and Path(str(Path(op).with_suffix(''))+'.soft.npz').exists():result['true_move_ranks']=rank_moves(str(Path(op).with_suffix(''))+'.soft.npz',true)
 return result

def batch(stage,jobs):
 clock(stage+'_before');rows=[]
 for offset in range(0,len(jobs),2):
  pair=jobs[offset:offset+2];active=[]
  if LIMIT-clock(stage+'_pair_budget')<CAP+160:
   dump(stage,dict(status='TIME_LIMIT',rows=rows,unrun=[j['tag']for j in jobs[offset:]],reason='Cannot reserve1200s inclusive pair plus160s closeout before12600s hard limit.'));return rows
  try:
   for job in pair:
    tag=job['tag'];p=read(G/'inputs'/(job['plant']+'.json'));a=read(G/'answers'/(job['plant']+'.json'))
    # Only the authorized prefix enters the packet; answers remain outside solver call.
    p.update(crib=[[x if t<int(len(row)*job['fraction'])else None for t,x in enumerate(row)]for row in a['plaintext']],answer_tag=job['plant'])
    ip=G/'inputs'/(tag+'.json');write(ip,p);op=G/'outputs'/(tag+'.json');clock('launch_worker_'+tag,launch=True)
    fd=(G/'tmp'/(tag+'_worker.log')).open('w');beg=time.monotonic();c=subprocess.Popen([PY,'-B',str(Path(__file__)), 'solve',str(ip),str(op),job['law']],stdout=fd,stderr=subprocess.STDOUT,start_new_session=True)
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
  clock(stage+'_pair_checkpoint',offset=offset);print(json.dumps([dict((k,v)for k,v in r.items()if k!='true_move_ranks')for r in rows]),flush=True)
 return rows

def job(tag,plant,law='W4',fraction=.75):return dict(tag=tag,plant=plant,law=law,fraction=fraction)
def runstage(mode):
 if mode=='stage1':batch('STAGE1',[job('s1_'+p,p,'L1249')for p in ('w4_en0','w4_fi0','l_en','l_fi')])
 if mode=='pilot':batch('PILOT',[job('whole_'+p,p,fraction=1)for p in ('w4_en0','w4_en1','w4_fi0','w4_fi1')])
 if mode=='known75':
  s=read(R/'PILOT.json');assert s['status']=='COMPLETE'and s['passes']>=2,'PILOT_BELOW_2_OF_4_STOP'
  batch('KNOWN75',[job('p75_'+p,p)for p in ('w4_en0','w4_en1','w4_fi0','w4_fi1')])
 if mode=='controls':
  assert read(R/'PILOT.json')['passes']>=2
  batch('CONTROLS',[job('wide_'+p,p,fraction=0 if p=='shuffle'else .75)for p in ('l_en','l_fi','shuffle')])
 if mode=='stage3':
  assert read(R/'KNOWN75.json')['passes']>=3,'STAGE3_REQUIRES_75_PASS'
  batch('STAGE3',[job('p50_'+p,p,fraction=.5)for p in ('w4_en0','w4_en1','w4_fi0','w4_fi1')]+[job('fresh_'+p,p)for p in ('fresh_en','fresh_fi')])

if __name__=='__main__':
 priority();mode=sys.argv[1]
 if mode=='stage0':stage0()
 elif mode=='solve':solve(*sys.argv[2:])
 elif mode in ('stage1','pilot','known75','controls','stage3'):runstage(mode)
