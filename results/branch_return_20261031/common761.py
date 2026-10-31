print('SCRIPT761',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,json,hashlib,datetime,time,collections,itertools,math,statistics,random,copy,subprocess
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';LANE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
sys.path[:0]=[str(P),str(ROOT/'results/marathon31_delayed_commit_20261030'),str(ROOT/'results/marathon38_20261031')]
import common756 as V
import source756 as SOURCE
import source747 as B
import physical747 as PH
import numpy as np
from scipy.stats import beta,binom,mannwhitneyu,norm
L,OPEN,OFF,NAMES,fork=V.L,V.OPEN,V.OFF,V.NAMES,V.fork
B.G=G;B.BOOKS=V.load(LANE/'results/eye_map_source_20261030/generated/books.json')
# Reuse the authenticated existing native sampler read-only, without copying lane1 bulk.
def native():
 if B.LIB is None:
  import ctypes
  B.LIB=ctypes.CDLL(str(LANE/'results/eye_map_source_20261030/generated/gibbs747.dylib'))
  B.LIB.sample747.argtypes=[ctypes.c_int]*3+[ctypes.c_void_p]*4+[ctypes.c_int]*2+[ctypes.c_uint64,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int];B.LIB.sample747.restype=ctypes.c_int
 return B.LIB
B.native=native
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='761000000')
START=datetime.datetime.fromisoformat('2026-10-31T05:03:43+00:00');END=START.timestamp()+10800;RESEARCH_END=END-1500
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)];BLOCK=[0,0,0,1,3,2,3,3,3];ARMS=['K0','IRREG_R6_3','R_6_3','K0_LOW','K0_BRANCH'];LABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','CROSS_ABOVE_ALL','STATISTIC_WEAK','CROSS_K0','CROSS_CONTEXT','CROSS_NEITHER']
load,stream,sha,objsha=V.load,V.stream,V.sha,V.objsha
SITES=load(ROOT/'results/eye_return_ties_20261030/SITES.json')['surviving']
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=(now-START).total_seconds(),remaining_seconds=END-now.timestamp())
 with (P/'CLOCK.jsonl').open('a')as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True);assert now.timestamp()<(END if delivery else RESEARCH_END);return r
def checkpoint(stage,t,**kw):save(stage.upper()+'_CHECKPOINT.json',dict(seconds=time.monotonic()-t,**kw));clock(stage+'_checkpoint')
def cp(k,n):return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]if n else None
def rng(*t):return random.Random(int(objsha([761000000,*t]),16))
TREE=[]
for c in range(max(L)):
 gg=[tuple(i for i in g if c<L[i])for g in V.node_groups(c)];gg=[g for g in gg if g]
 for a,b in itertools.combinations(gg,2):
  i,j=a[0],b[0];f=fork(i,j);lag=c-f
  if 1<=lag<=64:
   pairs=[(min(i,j),max(i,j))for i in a for j in b];cross=all(BLOCK[i]!=BLOCK[j]for i,j in pairs);assert cross or all(BLOCK[i]==BLOCK[j]for i,j in pairs)
   TREE.append(dict(a=a,b=b,i=i,j=j,c=c,lag=lag,bin=next(k for k,(lo,hi)in enumerate(BINS)if lo<=lag<=hi),cross=cross,fork=f,aliases=pairs))
def events(seq=None,sites=None,tree=TREE):
 ss=set(map(tuple,sites))if sites is not None else None
 return [e for e in tree if (any((i,j,e['c'])in ss for i,j in e['aliases'])if ss is not None else seq[e['i']][e['c']]==seq[e['j']][e['c']])]
def slow(seq=None,sites=None):
 # Independent body-pair enumeration and prefix equivalence representatives.
 hit={};opp={};ss=set(map(tuple,sites))if sites is not None else None
 for i,j in itertools.combinations(range(9),2):
  groups=[(set(range(9)),2),({0,1,2},24),({3,4,5,6,7,8},5),({4,6,7,8},9),({6,7,8},20)];f=max(d for g,d in groups if i in g and j in g)
  for lag in range(1,65):
   c=f+lag
   if c>=min(L[i],L[j]):continue
   def rep(x):
    members={x}
    for g,d in groups:
     if c<d and x in g:members|=g
    return min(x for x in members if c<L[x])
   key=(c,*sorted((rep(i),rep(j))));k=0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4
   opp[key]=(k,BLOCK[i]!=BLOCK[j],f)
   if ((i,j,c)in ss if ss is not None else seq[i][c]==seq[j][c]):hit[key]=(k,BLOCK[i]!=BLOCK[j],f)
 return dict(bins=[sum(x[0]==k for x in hit.values())for k in range(5)],cross=[sum(x[0]==k and x[1]for x in hit.values())for k in range(5)],same=[sum(x[0]==k and not x[1]for x in hit.values())for k in range(5)],op_cross=[sum(x[0]==k and x[1]for x in opp.values())for k in range(5)],op_same=[sum(x[0]==k and not x[1]for x in opp.values())for k in range(5)])
def basic(seq=None,sites=None):
 ev=events(seq,sites);return dict(bins=[sum(e['bin']==k for e in ev)for k in range(5)],cross=[sum(e['bin']==k and e['cross']for e in ev)for k in range(5)],same=[sum(e['bin']==k and not e['cross']for e in ev)for k in range(5)],op_cross=[sum(e['bin']==k and e['cross']for e in TREE)for k in range(5)],op_same=[sum(e['bin']==k and not e['cross']for e in TREE)for k in range(5)])
def masked_collision(seq):
 # 751 b: count labels only beyond each body's last opening, remove opening aliases.
 count=collections.Counter(x for i,s in enumerate(seq)for x in s[OPEN[i]:]);n=sum(count.values());return sum(v*v for v in count.values())/n**2

def profile(seq=None,sites=None,exclude=False):
 ev=events(seq,sites);out={}
 for f in (24,20,9,5,2):
  eligible=lambda e:e['fork']==f and e['lag']<=32 and not(exclude and all(p in ((0,1),(6,8))for p in e['aliases']))
  den=sum(eligible(e)for e in TREE);n=sum(eligible(e)for e in ev);out[str(f)]=dict(events=n,positions=den,rate83=83*n/den if den else None)
 return out

def strict_check(pt):
 assert list(map(len,pt))==L
 for i,j in itertools.combinations(range(9),2):assert next(c for c in range(min(L[i],L[j]))if pt[i][c]!=pt[j][c])==fork(i,j)
 flat=sum(pt,[])
 for a,b in V.C.ES:assert flat[a]==flat[b]
 assert all(pt[i][t]!=pt[j][t]for i,j,t in SITES)
 # No cross-block equal substring of length24 after protected openings.
 for i,j in itertools.combinations(range(9),2):
  if BLOCK[i]==BLOCK[j]:continue
  a={tuple(pt[i][c:c+24])for c in range(OPEN[i],L[i]-23)}
  assert not any(tuple(pt[j][c:c+24])in a for c in range(OPEN[j],L[j]-23))
 return True

def validate_rows(rows,expected=None):
 seen=set();sources={}
 for r in rows:
  key=(r['trial'],r['arm']);assert key not in seen;seen.add(key)
  assert r['X']==sum(r['V'][:4])and r['Z']==r['V'][4]and r['X']==r['tie_X']+r['unequal_X']
  assert r['fold']==int(objsha(['split761',r['source_hash']]),16)%2
  assert r['trial']not in sources or sources[r['trial']]==r['source_hash'];sources[r['trial']]=r['source_hash']
 if expected is not None:assert seen==set(map(tuple,expected))
 return dict(status='PASS',rows=len(rows))
def seal_ledger(changes=None,base=P):
 p=base/'CONTROL_LEDGER.json';z=load(p)
 if changes:z.update(changes)
 z['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',z,base);save('CONTROL_STATE_SEAL.json',dict(sha256=sha(p)),base)
def finalizer(rows,placement,base=P):
 validate_rows(rows);s=load(base/'CONTROL_LEDGER.json');assert sha(base/'CONTROL_LEDGER.json')==load(base/'CONTROL_STATE_SEAL.json')['sha256'];assert s['repairs']==load(P/'REPAIRS.json')
 r=s['repairs'];bad=not s['controls_pass']or any(x['status']!='DONE'for x in s['items'].values())or len(r['wrong_value_logic'])>2 or len(r['postblock_no_value'])>2 or len(r['formatting'])>3
 if bad:label='FAILED_CONTROL'
 elif not s['complete']:label='INCOMPLETE'
 elif not s['instrument_pass']:label='INSTRUMENT_WEAK'
 elif placement['above_all']:label='CROSS_ABOVE_ALL'
 elif not s['power_pass']:label='STATISTIC_WEAK'
 elif placement['log2_LR']>=2:label='CROSS_K0'
 elif placement['log2_LR']<=-2:label='CROSS_CONTEXT'
 else:label='CROSS_NEITHER'
 return dict(label=label,state=s,placement=placement)
def render(z):return z['label']+'\n'+json.dumps(z['placement'],sort_keys=True)+'\n'
def verify(p):
 if p['arm']=='K0_BRANCH':
  for i,(pt,s)in enumerate(zip(p['pt'],p['S'])):assert physical_branch(p['key'],pt,i)==s and physical_branch(p['key'],s,i,True)==pt
 else:PH.verify(p)
 assert all(a!=b for s in p['S']for a,b in zip(s,s[1:]))
 for i,j in itertools.combinations(range(9),2):assert p['S'][i][:fork(i,j)]==p['S'][j][:fork(i,j)]
 return sum(L)
def packet_row(p,full=False):
 ev=events(p['S']);cross=[e for e in ev if e['cross']];b=basic(p['S']);col=masked_collision(p['S']);lag=lambda e:e['lag']<=32
 tie=lambda e:p['pt'][e['i']][e['c']]==p['pt'][e['j']][e['c']]
 raw=[sum(len(e['aliases'])for e in cross if e['bin']==k)for k in range(5)]
 X=sum(lag(e)for e in cross);tx=sum(lag(e)and tie(e)for e in cross)
 transfer=[]
 for k in range(5):
  op=[e for e in TREE if e['cross']and e['bin']==k];ties=[e for e in op if tie(e)];hits=[e for e in cross if e['bin']==k];th=sum(tie(e)for e in hits);transfer.append(dict(tie_hits=th,ties=len(ties),unequal_hits=len(hits)-th,unequal=len(op)-len(ties)))
 r=dict(trial=p['trial'],arm=p['arm'],language=p['language'],source_hash=p['source_hash'],fold=int(objsha(['split761',p['source_hash']]),16)%2,V=b['cross'],X=X,Z=b['cross'][4],raw_V=raw,raw_X=sum(raw[:4]),raw_Z=raw[4],tie_X=tx,unequal_X=X-tx,tie_V=[sum(e['bin']==k and tie(e)for e in cross)for k in range(5)],transfer=transfer,E=sum(b['op_cross'][:4])*col,E_Z=b['op_cross'][4]*col,collision=col,profile=profile(p['S']),profile_without_pairs=profile(p['S'],exclude=True))
 if full:
  # The full frozen750/756 pipeline is used for S2,E8 and the five floors.
  q=V.A.score(p);r.update(S2=q['S2'],E8=q['E8'],floors={f:q[f]for f in V.C.FLOORS},floor_hits={f:bool(q[f]>=t and(f!='closures'or q['closure_status']!='UNKNOWN')and(f!='triangle_agreements'or not q['triangle_failures']))for f,t in V.C.FLOORS.items()},H_same=sum(BLOCK[h['i']]==BLOCK[h['j']]for h in p['H']),H_cross=sum(BLOCK[h['i']]!=BLOCK[h['j']]for h in p['H']))
 return r
def describe(v):
 a=sorted(x for x in v if x is not None);n=len(a)
 if not n:return dict(n=0,undefined=len(v),median=None,median95=None)
 k=int(binom.ppf(.025,n,.5));quant=lambda p:a[max(0,min(n-1,math.ceil(p*n)-1))]
 return dict(n=n,undefined=len(v)-n,mean=statistics.mean(a),median=statistics.median(a),median95=[a[k-1]if k else None,a[n-k]if k else None],q005=quant(.005),q995=quant(.995),central95=[quant(.025),quant(.975)],min=a[0],max=a[-1])
def windows(pt):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  index=collections.defaultdict(list)
  for a in range(OPEN[i],L[i]-23):index[tuple(pt[i][a:a+24])].append(a)
  seen=set()
  for b in range(OPEN[j],L[j]-23):
   for a in index.get(tuple(pt[j][b:b+24]),[]):
    if a>OPEN[i]and b>OPEN[j]and pt[i][a-1]==pt[j][b-1]:continue
    n=24
    while a+n<L[i]and b+n<L[j]and pt[i][a+n]==pt[j][b+n]:n+=1
    key=(a,b,n)
    if key not in seen:out.append(dict(i=i,j=j,start=a,other_start=b,length=n,cross=BLOCK[i]!=BLOCK[j]));seen.add(key)
 return out

def detected(h,H,entire=False):
 i,j,a,b,n=h['i'],h['j'],h['start'],h['other_start'],h['length']
 return any(g['i']==i and g['j']==j and g['other_start']-g['start']==b-a and (g['start']<=a and g['start']+g['length']>=a+n if entire else min(a+n,g['start']+g['length'])-max(a,g['start'])>=24)for g in H)
def features(r):return np.asarray(r['V']+[r['Z']],float)
def fit_lda(rows,a,b):
 train=[r for r in rows if r['fold']==0 and r['arm']in(a,b)];assert train and all(r['fold']==0 for r in train)
 x=[np.array([features(r)for r in train if r['arm']==m])for m in(a,b)];mu=[z.mean(0)for z in x];cov=sum((z-u).T@(z-u)for z,u in zip(x,mu))/(sum(len(z)for z in x)-2);w=np.linalg.pinv(cov+np.eye(6)*1e-8)@(mu[0]-mu[1]);bias=-.5*float(w@(mu[0]+mu[1]));return dict(a=a,b=b,w=w.tolist(),bias=bias,train_trials=sorted(set(r['trial']for r in train)))
def scores(model,rows):return np.array([float(np.asarray(model['w'])@features(r)+model['bias'])for r in rows])
def densities(model,rows):
 held=[r for r in rows if r['fold']==1 and r['arm']in(model['a'],model['b'])];assert held and all(r['trial']not in model['train_trials']for r in held),'training rows in densities'
 s=scores(model,held);bounds=np.quantile(s,np.arange(1,10)/10).tolist();bi=np.searchsorted(bounds,s,side='right');counts={m:np.bincount([int(b)for b,r in zip(bi,held)if r['arm']==m],minlength=10)for m in(model['a'],model['b'])};probs={m:(v+.5)/(sum(v)+5)for m,v in counts.items()};lr=np.log2(probs[model['a']]/probs[model['b']]);expect={m:float(np.mean([abs(lr[b])for b,r in zip(bi,held)if r['arm']==m]))for m in counts};return dict(model=model,bounds=bounds,counts={k:v.tolist()for k,v in counts.items()},probabilities={k:v.tolist()for k,v in probs.items()},log2_LR=lr.tolist(),expected_abs_bits=expect,held_trials=sorted(set(r['trial']for r in held)),held_scores=[dict(trial=r['trial'],arm=r['arm'],score=float(t),bin=int(b))for r,t,b in zip(held,s,bi)])
def lr_from_counts(a,b):return np.log2((np.asarray(a)+.5)/(sum(a)+5)/((np.asarray(b)+.5)/(sum(b)+5)))
_packet_row_original=packet_row
def packet_row(p,full=False):
 r=_packet_row_original(p,full);bins=[dict(tie_hits=0,ties=0,unequal_hits=0,unequal=0)for _ in range(64)]
 for e in TREE:
  if not e['cross']:continue
  d=bins[e['lag']-1];tie=p['pt'][e['i']][e['c']]==p['pt'][e['j']][e['c']];hit=p['S'][e['i']][e['c']]==p['S'][e['j']][e['c']];d['ties'if tie else'unequal']+=1;d['tie_hits'if tie else'unequal_hits']+=hit
 r['transfer_lag']=bins;return r
def physical_branch(k,values,body=None,decode=False):
 # Independent inverse-label trajectory. Route only after decoding the fork letter.
 pos=PH.inverse(k['deck']);invs=[[PH.inverse(u)for u in tab]for tab in k['tables']];last=None;out=[];route=0
 for clock_,value in enumerate(values):
  readers=k['read'][:]
  if last is not None and pos[last]in readers:readers[readers.index(pos[last])]=k['spare']
  if decode:a=readers.index(pos[value]);emitted=value;out.append(a)
  else:a=value;emitted=pos.index(readers[a]);out.append(emitted)
  if clock_==2:route=1 if a==k['routing']['first']else 0
  if clock_==5 and route==0:route=int(k['routing']['second'].get(str(a),2))
  pos=[invs[route][a][x]for x in pos];last=emitted
 return out
class Machine:
 def __init__(self):
  self.retries=0;self.ready=False;self._spawn()
 def _spawn(self):
  self.log=(G/'machine.log').open('a');self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(P/'machine761.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1,env=os.environ.copy());self.started=time.monotonic()
 def call(self,q):
  import select
  line=json.dumps(q,separators=(',',':'))+'\n'
  while True:
   self.p.stdin.write(line);self.p.stdin.flush()
   while not self.ready:
    elapsed=time.monotonic()-self.started
    available=select.select([self.p.stdout],[],[],min(60,max(.01,90-elapsed)))[0]
    if available:break
    if time.monotonic()-self.started>=90:
     raw=subprocess.check_output(['/bin/ps','-p',str(self.p.pid),'-o','time='],text=True).strip();parts=list(map(float,raw.split(':')));cpu=0
     for v in parts:cpu=60*cpu+v
     if cpu<1:
      event=dict(event='STARTUP_STALL',child='machine761.cjs',pid=self.p.pid,cpu_seconds=cpu,wall_seconds=time.monotonic()-self.started,relaunch=self.retries<2,utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
      with(P/'STARTUP_STALL.jsonl').open('a')as f:f.write(json.dumps(event)+'\n')
      self.p.kill();self.p.wait(timeout=60);self.log.close();assert self.retries<2,'startup relaunch cap';self.retries+=1;self._spawn();break
     available=select.select([self.p.stdout],[],[],60)[0]
     if available:break
   if not self.ready and self.p.poll()is not None:raise RuntimeError('machine child exited before output')
   if not self.ready and not available:continue
   result=self.p.stdout.readline();assert result,'machine child exited';self.ready=True;return json.loads(result)
 def close(self):
  self.p.stdin.close();assert self.p.wait(timeout=60)==0;self.log.close()
 def __enter__(self):return self
 def __exit__(self,*a):self.close()
