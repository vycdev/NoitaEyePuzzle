"""Step 757 isolated, single-worker synthetic study support."""
import os,sys,pathlib,json,hashlib,datetime,time,collections,statistics,math,itertools,subprocess,ast,copy
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';OLD=ROOT/'results/source_budget_dose_20261030';BULK=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/source_budget_dose_20261030/generated')
START=datetime.datetime.fromisoformat('2026-10-31T03:03:41+00:00');END=START.timestamp()+14400;STOP=END-1500
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='757000000',NOITA_DATA_ROOT=str(G/'pinned745/generated/public'),PYTHONDONTWRITEBYTECODE='1')
sys.path.insert(0,str(P));sys.path.insert(0,str(ROOT/'results/sparse_reader_dose_20261030'))
import common740 as C
sys.path.insert(0,str(G/'pinned745/generated/closure/vendor/results/marathon31_delayed_commit_20261030'))
import counters as Counters
sys.path.insert(0,str(ROOT/'results/sparse_reader_dose_20261030'))
from physical740 import verify as physical
L=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20];OFF=[sum(L[:i]) for i in range(9)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];FLOORS=C.FLOORS;BINS=[(0,4),(4,8),(8,16),(16,32),(32,64)]
GROUPS=[(list(range(9)),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
def fork(i,j):return max(n for g,n in GROUPS if i in g and j in g)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def objsha(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def stream(p):
 with pathlib.Path(p).open() as f:
  for s in f:
   if s.strip():yield json.loads(s)
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);z=dict(stage=stage,utc=now.isoformat(),awake_seconds=now.timestamp()-START.timestamp(),remaining_seconds=END-now.timestamp())
 with (P/'CLOCK.jsonl').open('a') as f:f.write(canon(z)+'\n')
 print(canon(z),flush=True);assert now.timestamp()<(END if delivery else STOP),'delivery reserve';return z
def balanced(base,n):
 en=[];fi=[];t=base
 while min(len(en),len(fi))<n//2:
  a=en if t%9<3 else fi
  if len(a)<n//2:a.append(t)
  t+=1
 return [t for p in zip(en,fi) for t in p]
def node(script,args,log,timeout=600):
 with pathlib.Path(log).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(script),*map(str,args)],env=os.environ.copy(),stdout=f,stderr=f,check=True,timeout=timeout)
def extracted(path,name,ns):
 tree=ast.parse(path.read_text());n=next(x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name==name)
 exec(compile(ast.Module(body=[n],type_ignores=[]),str(path),'exec'),ns);return ns[name]
import types
Slow=types.SimpleNamespace(slow_detect=extracted(G/'pinned745/generated/closure/audit611.py','slow_detect',dict(collections=collections,itertools=itertools,math=math)))
gates=extracted(ROOT/'results/map_corner_confirm_20261031/core752.py','gates',dict(FLOORS=FLOORS))
derive=extracted(ROOT/'results/eye_return_ties_20261030/analysis750.py','derive',dict(C=C))
def components(H):
 adj=collections.defaultdict(set)
 for h in H:
  for t in range(h['length']):
   a=(h['i'],h['start']+t);b=(h['j'],h['other_start']+t);adj[a].add(b);adj[b].add(a)
 seen=set();out=[]
 for a in sorted(adj):
  if a in seen:continue
  stack=[a];seen.add(a);v=[]
  while stack:
   b=stack.pop();v.append(b)
   for c in adj[b]:
    if c not in seen:seen.add(c);stack.append(c)
  out.append(tuple(sorted(v)))
 return sorted(out)
def mapstats(classes,H=None):
 cc=set(map(tuple,classes));starts=[c for c in sorted(cc) if tuple((i,t-1) for i,t in c) not in cc];runs=[]
 for c in starts:
  n=1
  while tuple((i,t+n) for i,t in c) in cc:n+=1
  runs.append(dict(length=n,members=[list(x) for x in c]))
 pairs=collections.defaultdict(set)
 for c in cc:
  for (i,t),(j,u) in itertools.combinations(c,2):pairs[i,j].add((t,u))
 offsets={}
 for (i,j),sites in sorted(pairs.items()):
  spans=[]
  for t,u in sorted(sites):
   if (t-1,u-1) in sites:continue
   n=1
   while (t+n,u+n) in sites:n+=1
   spans.append(dict(start=t,other_start=u,length=n,offset=u-t))
  offsets[NAMES[i]+'>'+NAMES[j]]=spans
 hs=H if H is not None else [dict(i=i,j=j,start=t,other_start=u,length=n) for (i,j),sites in pairs.items() for t,u in sites if (t-1,u-1) not in sites for n in [next((k for k in range(1,1028) if (t+k,u+k) not in sites),1028)]]
 within=lambda i,j:any(i in g and j in g for g in ([0,1,2],[4,6,7,8]))
 used={i for c in cc for i,t in c}
 return dict(R=sum(map(len,cc)),J=len(cc),M=sum(len(c)-1 for c in cc),class_histogram=dict(sorted(collections.Counter(map(len,cc)).items())),rigid_run_count=len(runs),longest_run=max((r['length'] for r in runs),default=0),rigid_length_histogram=dict(sorted(collections.Counter(r['length'] for r in runs).items())),runs=sorted(runs,key=lambda x:(-x['length'],x['members'])),pair_offsets=offsets,passages_small_offset=sum(abs(h['other_start']-h['start'])<=3 for h in hs),passage_small_offset_share=sum(abs(h['other_start']-h['start'])<=3 for h in hs)/len(hs) if hs else 0,within_subtree_share=sum(within(h['i'],h['j']) for h in hs)/len(hs) if hs else 0,bodies_no_class=9-len(used),absent_bodies=[NAMES[i] for i in range(9) if i not in used])
def score(p):
 S=p['S'];H=p['H'];assert list(map(len,S))==L
 z=Counters.structure_count(S,H);lag=Counters.lag_count(S);cs=components(H)
 r={f:z[f] for f in (*FLOORS,'closure_status','triangle_failures')}
 r.update(trial=p['trial'],id=p['id'],machine=p.get('machine',p['id'].split('__')[-1]),control=p['control'],stage=p['stage'],language=p['language'],book=p['book'].get('id',p['book'].get('book')),lag=lag['lag_counts'],opportunities=lag['opportunities'],raw=C.positions(S),component_sizes=sorted(map(len,cs)),doubles=sum(a==b for s in S for a,b in zip(s,s[1:])),source_hash=p.get('source_hash'),key_hash=objsha(p['key']) if not p['control'] else p.get('parent_keyhash'))
 rs=[]
 for i,j in itertools.combinations(range(9),2):
  n=0
  for k in range(1,66):
   hit=k<=64 and fork(i,j)+k<min(L[i],L[j]) and S[i][fork(i,j)+k]==S[j][fork(i,j)+k]
   if hit:n+=1
   elif n:rs.append(n);n=0
 r.update(Lmax=max(rs,default=0),runs13=sum(x>=13 for x in rs),mask_exact=''.join('1' if x==y else '0' for x,y in zip(S[0][:49],S[1][:49]))=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13)
 r=derive(r);r['gates']=gates(r);assert r['CM']==all(r['gates'].values());m=mapstats(cs,H);r.update(rigid_run_count=m['rigid_run_count'],longest_run=m['longest_run'],rigid_length_histogram=m['rigid_length_histogram']);return r
def nullcheck(p,parent):
 perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
 for i,(s,t) in enumerate(zip(parent['S'],p['S'])):
  assert collections.Counter(s)==collections.Counter(t) and all(a!=b for a,b in zip(t,t[1:]))
  end=max(fork(i,j) for j in range(9) if j!=i);assert s[:end+1]==t[:end+1]
 for h in parent['H']:
  for i,t in ((h['i'],h['start']),(h['j'],h['other_start'])):assert p['S'][i][t:t+h['length']]==[perm[x] for x in parent['S'][i][t:t+h['length']]]

# Production union-find; validation keeps the separately written adjacency/BFS routine above.
components_bfs=components

def components(H):
 parent={}
 def root(x):
  if x not in parent:parent[x]=x
  a=x
  while parent[a]!=a:a=parent[a]
  while parent[x]!=x:
   nxt=parent[x];parent[x]=a;x=nxt
  return a
 for h in H:
  for t in range(h['length']):
   a=(h['i'],h['start']+t);b=(h['j'],h['other_start']+t);ra=root(a);rb=root(b)
   if ra!=rb:parent[ra]=rb
 groups=collections.defaultdict(list)
 for a in parent:groups[root(a)].append(a)
 return sorted(tuple(sorted(v)) for v in groups.values() if len(v)>1)

def rigid_independent(classes):
 buckets=collections.defaultdict(list)
 for c in classes:
  c=sorted(c);first=c[0][1];key=tuple((i,t-first) for i,t in c);buckets[key].append(first)
 lengths=[]
 for v in buckets.values():
  a=sorted(v);n=1
  for x,y in zip(a,a[1:]):
   if y==x+1:n+=1
   else:lengths.append(n);n=1
  lengths.append(n)
 return len(lengths),max(lengths,default=0)
