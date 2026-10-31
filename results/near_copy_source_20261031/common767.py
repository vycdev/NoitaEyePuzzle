print('767_COMMON',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,pathlib,json,hashlib,datetime,time,collections,itertools,statistics,math,subprocess,select,ctypes as C,copy
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
START=datetime.datetime.fromisoformat('2026-10-31T08:53:32+00:00');END=START.timestamp()+14400;STOP=END-1500
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='767000000',PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(ROOT/'results/whole_window_source_20261031/generated/pinned745/generated/public'))
sys.path[:0]=[str(P),str(ROOT/'results/map_corner_redteam_20261031')]
import run759 as R,source759 as S,stages759 as W,decision759 as D
import numpy as np
from scipy.stats import binom,beta
R.G=G;S.G=G;W.G=G
L,OPEN,OFF=R.L,R.OPEN,R.OFF
BLOCK=[0,0,0,1,3,2,3,3,3];NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
canon=R.canon;digest=R.digest;load=R.read;stream=R.rows
def trial(base,index):
 return base+(-base)%9+index*9+((index//2)%3 if index%2==0 else 3+(index//2)%6)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);z=dict(stage=stage,utc=now.isoformat(),awake_seconds=now.timestamp()-START.timestamp(),remaining_seconds=END-now.timestamp(),**kw)
 with(P/'CLOCK.jsonl').open('a')as f:f.write(canon(z)+'\n')
 print(canon(z),flush=True);assert now.timestamp()<(END if delivery else STOP),'delivery reserve';return z
def native():
 R.native();global ext
 ext=C.CDLL(str(G/'count767.dylib'));ext.closures767.argtypes=[C.c_void_p,C.c_int,C.c_void_p]
def hslist(hs,n):return [dict(i=h.i,j=h.j,start=h.s,other_start=h.u,length=h.n,offset=h.d)for h in hs[:n]]
def hits(hh):
 out=(R.Hit*len(hh))()
 for h,q in zip(out,hh):
  h.i=q['i'];h.j=q['j'];h.s=q['start'];h.u=q['other_start'];h.n=q['length'];h.t=h.s+h.n;h.v=h.u+h.n;h.d=h.u-h.s
  for a in range(83):h.f[a]=a
 return out
def merged(hh):
 d=collections.defaultdict(list)
 for h in hh:d[h['i'],h['j'],h['other_start']-h['start']].append((h['start'],h['start']+h['length']))
 out=[]
 for(i,j,delta),v in sorted(d.items()):
  unions=[]
  for a,b in sorted(v):
   if unions and a<=unions[-1][1]:unions[-1]=(unions[-1][0],max(b,unions[-1][1]))
   else:unions.append((a,b))
  out.extend(dict(i=i,j=j,start=a,other_start=a+delta,length=b-a,offset=delta)for a,b in unions)
 return out
def closures(hh):
 out=(C.c_int64*528)();ext.closures767(hits(hh),len(hh),out)
 return dict(total=out[0],depth={str(k):out[k]for k in range(1,9)if out[k]},body_sets={','.join(NAMES[i]for i in range(9)if mask>>i&1):out[16+mask]for mask in range(512)if out[16+mask]})
def closures_slow(hh):
 # Independently enumerate directed simple body paths, then pair edge choices.
 by=collections.defaultdict(list)
 for k,h in enumerate(hh):
  i,j,a,b,n=h['i'],h['j'],h['start'],h['other_start'],h['length']
  by[i,j].append((a,a+n,b-a,2*k));by[j,i].append((b,b+n,a-b,2*k+1))
 counts=collections.Counter();sets=collections.Counter()
 def visit(root,path,choices):
  # The intersection only shrinks when a further edge is appended. Pruning an
  # already empty prefix cannot delete a closing walk; it changes no count.
  shift=0;lo=-10000;hi=10000
  for a,b,d,_ in choices:lo=max(lo,a-shift);hi=min(hi,b-shift);shift+=d
  if lo>=hi:return
  at=path[-1]
  for nxt in sorted({j for i,j in by if i==at}):
   if nxt==root:
    for e in by[at,root]:
     es=choices+[e]
     if e[3]==(choices[-1][3]^1)or choices[0][3]>=(e[3]^1):continue
     shift=0;lo=-10000;hi=10000
     for a,b,d,_ in es:lo=max(lo,a-shift);hi=min(hi,b-shift);shift+=d
     if shift==0 and lo<hi:counts[len(es)]+=1;sets[','.join(NAMES[i]for i in sorted(path))]+=1
   elif nxt>root and nxt not in path and len(path)<8:
    for e in by[at,nxt]:visit(root,path+[nxt],choices+[e])
 for root in range(9):
  for nxt in range(root+1,9):
   for e in by[root,nxt]:visit(root,[root,nxt],[e])
 return dict(total=sum(counts.values()),depth={str(k):v for k,v in sorted(counts.items())},body_sets=dict(sorted(sets.items())))
def concentration(cu):
 if not cu['total']:return dict(share=None,bodies=[],public_block_share=None)
 entries=[(set(k.split(',')),v)for k,v in cu['body_sets'].items()]
 options=[(sum(v for s,v in entries if s<=set(g)),g)for g in itertools.combinations(NAMES,4)]
 best=max(options,key=lambda x:(x[0],x[1]));blocks=[{'E1','W1','E2'},{'E3','E4','W4','E5'}]
 return dict(share=best[0]/cu['total'],bodies=list(best[1]),public_block_share=max(sum(v for s,v in entries if s<=g)for g in blocks)/cu['total'])
def bfs(hh,internal=False):
 adj=collections.defaultdict(set)
 for h in hh:
  for k in range(h['length']):
   a=(h['i'],h['start']+k);b=(h['j'],h['other_start']+k);adj[a].add(b);adj[b].add(a)
 out=[];seen=set()
 for x in sorted(adj):
  if x in seen:continue
  seen.add(x);stack=[x];v=[]
  while stack:
   a=stack.pop();v.append(a)
   for b in adj[a]:
    if b not in seen:seen.add(b);stack.append(b)
  if len(v)>1:out.append(sorted(v))
 return out
def literal(pt,internal=True):
 out=[]
 for i in range(9):
  for j in range(i if internal else i+1,9):
   for d in range(1 if i==j else 1-L[i],L[j]):
    lo=max(OPEN[i]+1,OPEN[j]+1-d,0,-d);hi=min(L[i],L[j]-d);a=lo
    for t in range(lo,hi+1):
     if t==hi or pt[i][t]!=pt[j][t+d]:
      if t-a>=24:out.append(dict(i=i,j=j,start=a,other_start=a+d,length=t-a,offset=d))
      a=t+1
 return out
def plainstats(pt):
 hh=literal(pt);cs=bfs(hh);sizes=list(map(len,cs));return dict(R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes),largest=max(sizes,default=0),histogram=dict(sorted(collections.Counter(sizes).items())),passages=len(hh),closures=closures([h for h in hh if h['i']!=h['j']]),H=hh)
def rank(Sq):
 counts=[0]*5
 for t in range(max(L)):
  u=R.UF(9)
  edges=[]
  for i,j,f in S.TREE:
   lag=t-f
   if t<min(L[i],L[j])and 1<=lag<=64 and Sq[i][t]==Sq[j][t]:edges.append((lag,i,j))
  for lag,i,j in sorted(edges):
   if u.root(i)!=u.root(j):u.union(i,j);counts[0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4]+=1
 return counts
def measured(q,extra=True):
 r=R.score(q['S']);r.update({k:q[k]for k in('trial','index','id','stage','control','language','book','packet_hash','source_hash','w')})
 if q['control']:r['parent_hash']=q['parent_hash']
 r['largest']=max(r['component_sizes'],default=0);r['C5']=r['joint']and r['doubles']==0 and r['gates']['S2_band']and r['gates']['bin1']and r['gates']['bin2'];r['C55']=r['C5']and r['largest']<=5;r['CM5']=r['CM']and r['largest']<=5;r['NOBIN5']=r['NOBIN']and r['largest']<=5
 _,hs,n=R.detect(q['S']);hh=hslist(hs,n);cu=closures(hh);cm=closures(merged(hh));r.update(closures_u=cu['total'],closures_m=cm['total'],closure_depth=cu['depth'],closure_body_sets=cu['body_sets'],closure_concentration=concentration(cu)['share'],closure_public_block_share=concentration(cu)['public_block_share'],share=sum(BLOCK[h['i']]==BLOCK[h['j']]for h in hh)/n if n else None,rank_bins=rank(q['S']))
 cs=bfs(hh);sets={tuple(map(tuple,c))for c in cs};runs=[]
 for c in sets:
  if tuple((i,t-1)for i,t in c)in sets:continue
  n=1
  while tuple((i,t+n)for i,t in c)in sets:n+=1
  runs.append(n)
 r.update(rigid_runs=len(runs),longest_run=max(runs,default=0),histogram_distance=sum(abs(r['class_histogram'].get(str(k),0)-v)for k,v in {2:41,3:17,4:35,5:18}.items())+sum(v for k,v in r['class_histogram'].items()if int(k)not in(2,3,4,5)),role_seal=digest([q['trial'],q['id'],q['stage'],q['packet_hash']]))
 return r
class Node:
 def __enter__(self):self.retry=0;self.spawn();return self
 def spawn(self):
  self.log=(G/'node.log').open('a');self.p=subprocess.Popen(['node','--single-threaded','--v8-pool-size=1',str(P/'worker767.cjs')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);self.started=time.monotonic();self.ready=False
 def call(self,job):
  for attempt in range(3):
   self.p.stdin.write(canon(job)+'\n');self.p.stdin.flush()
   while not select.select([self.p.stdout],[],[],min(30,max(.1,90-(time.monotonic()-self.started)))if not self.ready else 30)[0]:
    assert self.p.poll()is None,'node exited'
    if not self.ready and time.monotonic()-self.started>=90:
     lib=C.CDLL('/usr/lib/libproc.dylib');buf=C.create_string_buffer(4096);err=lib.proc_pid_rusage(self.p.pid,0,buf);cpu=None if err else(C.c_uint64.from_buffer(buf,16).value+C.c_uint64.from_buffer(buf,24).value)/1e9
     if cpu is not None and cpu<1:
      with(P/'WATCHDOG.jsonl').open('a')as f:f.write(canon(dict(event='STARTUP_STALL',tag='node',attempt=self.retry,cpu=cpu,wall=time.monotonic()-self.started))+'\n')
      self.p.terminate();self.p.wait();self.log.close();assert self.retry<2;self.retry+=1;self.spawn();break
   else:
    line=self.p.stdout.readline();assert line;self.ready=True;z=json.loads(line);assert 'error'not in z,z;return z
  raise RuntimeError('node startup exhausted')
 def __exit__(self,*args):
  self.p.stdin.close();assert self.p.wait(timeout=30)==0;self.log.close()
