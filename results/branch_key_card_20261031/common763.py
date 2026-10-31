print('COMMON763',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,json,hashlib,time,datetime,collections,itertools,statistics,math,random,ctypes as C,subprocess,select
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
sys.path[:0]=[str(P),str(ROOT/'results/map_corner_redteam_20261031'),str(ROOT/'results/branch_return_20261031')]
import run759 as R,source759 as S,stages759 as W,decision759 as D
import common761 as B
import numpy as np
from scipy.stats import beta,binom
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='763000000')
R.G=G;S.G=G;W.G=G;B.G=G;B.P=P
L,OPEN,OFF=R.L,R.OPEN,R.OFF
BLOCK=[0,0,0,1,3,2,3,3,3];BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
START=datetime.datetime.fromisoformat('2026-10-31T06:06:06+00:00');END=START.timestamp()+14400;RESERVE=1500
canon=R.canon;digest=R.digest;load=R.read;stream=R.rows
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(name,x,base=P):
 p=base/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);z=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=now.timestamp()-START.timestamp(),remaining=END-now.timestamp(),**kw)
 with(P/'CLOCK.jsonl').open('a')as f:f.write(canon(z)+'\n')
 print(canon(z),flush=True);assert now.timestamp()<END-(0 if delivery else RESERVE);return z
def native():
 R.native();global extra
 extra=C.CDLL(str(G/'extra763.dylib'));extra.short763.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int];extra.branch763.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int,C.c_void_p]
def route(pt):return dict(first=pt[0][2],second={str(pt[3][5]):2,str(pt[5][5]):3,str(pt[4][5]):4})
def branch_codec(k,seq,decode=False):
 out=R.ints([0]*len(seq));rr=[-1]*len(k['read'])
 for a,n in k['routing']['second'].items():rr[int(a)]=n
 status=extra.branch763(R.ints(seq),len(seq),R.ints(k['deck']),R.ints(k['read']),R.ints(sum((sum(t,[])for t in k['tables']),[])),len(k['read']),k['routing']['first'],R.ints(rr),decode,out)
 assert status==0,status;return list(out)
def packet(s,key,arm,stage):
 if 'tables'in key:
  key=dict(key,routing=route(s['pt']));ct=[branch_codec(key,a)for a in s['pt']]
 else:ct=[W.codec(key,a)for a in s['pt']]
 q=dict(trial=s['trial'],index=s['index'],id=arm,machine=key['id'],w=s['w'],stage=stage,control=False,language=s['language'],book=s['book'],pt=s['pt'],S=ct,key=key,key_hash=digest(key),source_hash=s['source_hash'])
 q['packet_hash']=digest([q['trial'],arm,stage,q['key_hash'],q['source_hash'],ct]);return q
def physical(q):
 k=q['key'];n=0
 for i,(pt,ct)in enumerate(zip(q['pt'],q['S'])):
  if 'tables'in k:
   assert B.physical_branch(k,pt,i)==ct and B.physical_branch(k,ct,i,True)==pt
  else:
   assert W.codec(k,pt)==ct and W.codec(k,ct,True)==pt
  n+=len(pt)
 return n
TREE=B.TREE
def rank_edges(edges,descending=False,tie_order=0):
 out=[0]*5
 by=collections.defaultdict(list)
 for e in edges:by[e['c']].append(e)
 for c,ee in by.items():
  u=R.UF(9);ee=sorted(ee,key=lambda e:((-e['lag']if descending else e['lag']),(-e['i']if tie_order else e['i']),e['j']))
  for e in ee:
   a,b=e['i'],e['j']
   if u.root(a)!=u.root(b):u.union(a,b);out[e['bin']]+=1
 return out
def rank(seq=None,sites=None):
 ev=B.events(seq,sites)
 raw=[dict(e,i=i,j=j)for e in ev for i,j in e['aliases']]
 counts=rank_edges(raw);cross=[e for e in raw if e['cross']]
 cc=[]
 for e in cross:cc.append(dict(e,i=BLOCK[e['i']],j=BLOCK[e['j']]))
 cr=rank_edges(cc)
 return dict(rank_bins=counts,rank_E8=sum(counts[:2])/sum(counts[:4])if sum(counts[:4])else None,event_bins=[sum(e['bin']==k for e in ev)for k in range(5)],Xc=sum(cr[:4]),Zc=cr[4])
def slow_rank(seq=None,sites=None):
 # Independent partition-component differences at each bin boundary, no Kruskal.
 ss=set(map(tuple,sites))if sites is not None else None;tot=[0]*5;cross=[0]*5
 for c in range(max(L)):
  hit={}
  for i,j,f in S.TREE:
   lag=c-f
   if c>=min(L[i],L[j])or not 1<=lag<=64:continue
   a,b=i,j
   yes=(i,j,c)in ss if ss is not None else seq[i][c]==seq[j][c]
   if yes:hit[a,b]=(lag,BLOCK[i]!=BLOCK[j])
  for iscross,out in [(False,tot),(True,cross)]:
   old=0
   for k,(_,hi)in enumerate(BINS):
    adj=collections.defaultdict(set)
    for (a,b),(lag,xc)in hit.items():
     if lag>hi or(iscross and not xc):continue
     if iscross:a,b=BLOCK[a],BLOCK[b]
     adj[a].add(b);adj[b].add(a)
    seen=set();r=0
    for a in adj:
     if a in seen:continue
     stack=[a];seen.add(a);n=0
     while stack:
      x=stack.pop();n+=1
      for y in adj[x]:
       if y not in seen:seen.add(y);stack.append(y)
     r+=n-1
    out[k]+=r-old;old=r
 return dict(rank_bins=tot,Xc=sum(cross[:4]),Zc=cross[4])
class ShortHit(C.Structure):_fields_=[(x,C.c_int)for x in ('i','j','s','u','n','rich')]
def passages(seq,minimum=16):
 hs=(ShortHit*16384)();n=extra.short763(R.ints(sum(seq,[])),minimum,2,hs,len(hs));assert n>=0,n
 return [dict(zip(('i','j','start','other_start','length','rich'),(h.i,h.j,h.s,h.u,h.n,h.rich)))for h in hs[:n]]
def short(seq):
 hh=passages(seq,16);return [h for h in hh if BLOCK[h['i']]!=BLOCK[h['j']]and 16<=h['length']<=23]
def short_slow(seq,minimum=16):
 cuts=[0]*9
 for j in range(1,9):cuts[j]=max(R.lcp(seq[i],seq[j])for i in range(j))
 out=[]
 for i,j in itertools.combinations(range(9),2):
  if BLOCK[i]==BLOCK[j]:continue
  for d in range(1-L[i],L[j]):
   begin=max(cuts[i],cuts[j]-d);end=min(L[i],L[j]-d)
   for a in range(begin,end-minimum+1):
    f={};v={};t=a;lit=0
    while t<end:
     x,y=seq[i][t],seq[j][t+d]
     if x in f and f[x]!=y or y in v and v[y]!=x:break
     f[x]=y;v[y]=x;lit+=x==y;t+=1
    n=t-a
    if n<minimum or n-len(f)<2 or 4*lit>n:continue
    if a>begin:
     x,y=seq[i][a-1],seq[j][a-1+d]
     if (x not in f or f[x]==y)and(y not in v or v[y]==x):continue
    if n<=23:out.append(dict(i=i,j=j,start=a,other_start=a+d,length=n,rich=n-len(f)))
 return out
def share(seq):
 _,hs,n=R.detect(seq);same=sum(BLOCK[h.i]==BLOCK[h.j]for h in hs[:n]);return same/n if n else None
def bvalue(seq):
 h=collections.Counter(x for i,s in enumerate(seq)for x in s[OPEN[i]:]);n=sum(h.values());return (83*sum(v*v for v in h.values())-n*n)/n
def measured(q):
 r=R.score(q['S']);r.update(rank(q['S']));r.update({k:q[k]for k in('trial','index','id','stage','control','language','book','packet_hash','source_hash','w')})
 if q['control']:r['parent_hash']=q['parent_hash']
 r.update(T_short=len(short(q['S'])),b=bvalue(q['S']),share=share(q['S']),rank_event_ratio=sum(r['rank_bins'])/sum(r['event_bins'])if sum(r['event_bins'])else None)
 if not q['control']:
  z=[]
  for cross in (False,True):
   ee=[e for e in TREE if e['bin']==0 and e['cross']==cross];ties=[e for e in ee if q['pt'][e['i']][e['c']]==q['pt'][e['j']][e['c']]]
   z.append(dict(positions=len(ee),ties=len(ties),tie_hits=sum(q['S'][e['i']][e['c']]==q['S'][e['j']][e['c']]for e in ties),unequal_hits=sum(q['S'][e['i']][e['c']]==q['S'][e['j']][e['c']]for e in ee if e not in ties)))
  r['bin1_transfer']=z
 r['C5']=r['joint']and r['doubles']==0 and 45<=r['S2']<=95 and r['bins'][0]<=6 and r['bins'][1]>=8
 r['C5B15']=r['C5']and abs(r['b']-110.904)<=15
 return r
def join(rs,a,b):
 d={(r['trial'],r['id']):r for r in rs};assert len(d)==len(rs);ts=sorted({t for t,i in d if i==a}&{t for t,i in d if i==b})
 if b.endswith('_NULL'):assert len(ts)==sum(i==b for t,i in d),'unmatched nulls'
 pairs=[(d[t,a],d[t,b])for t in ts]
 for x,y in pairs:
  assert x['source_hash']==y['source_hash']and x['stage']==y['stage']and x['language']==y['language'],'wrong-trial pairing'
  if y['control']:assert y['parent_hash']==x['packet_hash'],'unmatched parent'
 return pairs
def validate(rs):
 assert len({(r['trial'],r['id'])for r in rs})==len(rs)
 for r in rs:
  assert r['CM']==R.gates(r)['CM']and r['bins']==[sum(r['lag'][a:b])for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 return True
def tables(rs):
 validate(rs);out=dict(groups={},comparisons={})
 for arm in sorted({r['id']for r in rs}):
  for lang in ('all','en','fi'):
   vv=[r for r in rs if r['id']==arm and(lang=='all'or r['language']==lang)]
   if not vv:continue
   fs=['S2','E8','rank_E8','Xc','Zc','R','J','M','b','share','T_short','rank_event_ratio',*R.FLOORS]
   out['groups'][arm+'/'+lang]=dict(n=len(vv),scalar={f:D.describe([r[f]for r in vv])for f in fs},**{f:[D.describe([r[f][k]for r in vv])for k in range(5)]for f in ('bins','event_bins','rank_bins')},events={f:D.event([r[f]for r in vv])for f in ('joint','CM','CM_E','NOBIN','C5')},C5_two_sided_b=D.event([r['C5']and abs(r['b']-110.904)<=15 for r in vv]),gates={f:D.event([r['gates'][f]for r in vv])for f in vv[0]['gates']},first_failed=dict(collections.Counter(r['first_failed']for r in vv)),bin1_transfer=[{f:sum(r['bin1_transfer'][k][f]for r in vv if 'bin1_transfer'in r)for f in ('positions','ties','tie_hits','unequal_hits')}for k in (0,1)])
 for other in ('K0','R_6_3','K0_BRANCH_NULL'):
  for lang in ('all','en','fi'):
   pp=join([r for r in rs if lang=='all'or r['language']==lang],'K0_BRANCH',other)
   if not pp:continue
   out['comparisons'][other+'/'+lang]=dict(CM=D.paired([r['CM']for r,s in pp],[s['CM']for r,s in pp]),common_S2={str(a)+str(b):dict(n=len(v:=[(r,s)for r,s in pp if int(r['gates']['S2_band'])==a and int(s['gates']['S2_band'])==b]),CM=D.paired([r['CM']for r,s in v],[s['CM']for r,s in v]))for a,b in itertools.product((0,1),repeat=2)})
 return out
MAPLABELS=['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','UNPOWERED','BRANCH_S2_LOST','BRANCH_FLOORS_LOST','BRANCH_NULL_REACHES','BRANCH_LEADS','BRANCH_LIFTS','BRANCH_NO_GAIN','BRANCH_UNRESOLVED']
SHORTLABELS=['FAILED_CONTROL','NOT_RUN','SHORT_WEAK','SHORT_ONE_TABLE','SHORT_BRANCHED','SHORT_NEITHER']
def state():
 z=load(P/'CONTROL_LEDGER.json');assert sha(P/'CONTROL_LEDGER.json')==load(P/'CONTROL_SEAL.json')['sha256'];assert z['repairs']==load(P/'REPAIRS.json');return z
def seal_state(z):save('CONTROL_LEDGER.json',z);save('CONTROL_SEAL.json',dict(sha256=sha(P/'CONTROL_LEDGER.json')))
def finalizer(z,shortz=None):
 s=state();rep=s['repairs'];bad=not s['controls_done']or any(v['status']!='DONE'for v in s['items'].values())or len(rep['logic'])>2 or len(rep['post_no_value'])>2 or len(rep['formatting'])>3
 if bad:label='FAILED_CONTROL'
 elif not s['complete']:label='INCOMPLETE'
 elif not s['built']:label='NOT_BUILT'
 elif not s['powered']:label='UNPOWERED'
 elif s['s2_lost']:label='BRANCH_S2_LOST'
 elif s['floors_lost']:label='BRANCH_FLOORS_LOST'
 else:
  k=z['comparisons']['K0/all']['CM'];r=z['comparisons']['R_6_3/all']['CM'];n=z['comparisons']['K0_BRANCH_NULL/all']['CM'];nc=z['groups']['K0_BRANCH_NULL/all']['events']['CM']['count']
  if k['p']<.01 and n['p']>=.01 and nc>=1:label='BRANCH_NULL_REACHES'
  elif k['p']<.01 and n['p']<.01 and r['reverse_p']>=.01:label='BRANCH_LEADS'
  elif k['p']<.01 and n['p']<.01 and r['reverse_p']<.01:label='BRANCH_LIFTS'
  elif k['p']>=.01:label='BRANCH_NO_GAIN'
  else:label='BRANCH_UNRESOLVED'
 if bad:sl='FAILED_CONTROL'
 elif not s['short_run']:sl='NOT_RUN'
 elif not s['short_power']:sl='SHORT_WEAK'
 elif shortz is None:sl='NOT_RUN'
 elif shortz['log2_LR']>=3:sl='SHORT_ONE_TABLE'
 elif shortz['log2_LR']<=-3:sl='SHORT_BRANCHED'
 else:sl='SHORT_NEITHER'
 return dict(map_label=label,short_label=sl,control_hash=sha(P/'CONTROL_LEDGER.json'))
def renderer(z):return z['map_label']+'; '+z['short_label']+'\n'
class Keys:
 def __enter__(self):self.retry=0;self.ready=False;self.spawn();return self
 def spawn(self):
  self.log=(G/'keys.log').open('a');self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(P/'keys763.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);self.started=time.monotonic()
 def call(self,A,t):
  while True:
   self.p.stdin.write(canon(dict(A=A,trial=t))+'\n');self.p.stdin.flush()
   while not self.ready:
    if select.select([self.p.stdout],[],[],min(60,max(.01,90-(time.monotonic()-self.started))))[0]:break
    if time.monotonic()-self.started>=90:
     lib=C.CDLL('/usr/lib/libproc.dylib');buf=C.create_string_buffer(4096);err=lib.proc_pid_rusage(self.p.pid,0,buf);cpu=999 if err else(C.c_uint64.from_buffer(buf,16).value+C.c_uint64.from_buffer(buf,24).value)/1e9
     if cpu<1:
      with(P/'STARTUP_STALL.jsonl').open('a')as f:f.write(canon(dict(event='STARTUP_STALL',child='keys763',cpu=cpu,relaunch=self.retry<2))+'\n')
      self.p.kill();self.p.wait();self.log.close();assert self.retry<2;self.retry+=1;self.spawn();break
   else:pass
   if self.p.poll()is not None:raise RuntimeError('key child exited')
   if not select.select([self.p.stdout],[],[],0)[0]and not self.ready:continue
   line=self.p.stdout.readline();assert line;self.ready=True;return json.loads(line)
 def __exit__(self,*a):self.p.stdin.close();assert self.p.wait(timeout=60)==0;self.log.close()
