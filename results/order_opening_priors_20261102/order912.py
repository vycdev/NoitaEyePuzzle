"""Frozen order laws: finite exact topology history sums and copy-depth DP."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
import collections,ctypes as C,datetime,decimal,functools,hashlib,itertools,json,math,pathlib,random,sys,time
sys.dont_write_bytecode=True
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';G.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONPYCACHEPREFIX=str(G/'pycache'))
from fractions import Fraction as F
ORDERS={'PUB':tuple(range(9)),'EAST':(0,2,4,6,8,1,3,5,7),'WEST':(1,3,5,7,0,2,4,6,8)}
LAWS=['RECENCY_COPY','INTERVAL_BATCH','ADJACENT_BATCH','EW_BATCH','EW_PREFIX']
GRID=[0,1,2,4];LENGTHS=[98,102,117,101,136,123,118,119,113]
EYE=(7,448,464,504,511)
START=datetime.datetime.fromisoformat(json.loads((P/'START.json').read_text())['start_utc'])
def write(name,obj):(P/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();row=dict(stage=stage,utc=now.isoformat(),awake_seconds_conservative=elapsed,**kw)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True);assert elapsed<10800,'three-hour measured awake cap';return row

def seed(*args):return int.from_bytes(hashlib.sha256('|'.join(map(str,args)).encode()).digest()[:8],'little')
def settings():
 for law in LAWS:
  for alpha in GRID if law=='RECENCY_COPY' else [None]:
   for name,order in ORDERS.items():yield law,alpha,name,order

def sid(law,alpha,name):return law+('a'+str(alpha) if alpha is not None else '')+'__'+name

def library():
 lib=C.CDLL(str(G/'sampler912.dylib'));lib.copy_probability912.argtypes=[C.POINTER(C.c_int),C.POINTER(C.c_int),C.c_int];lib.copy_probability912.restype=C.c_double;return lib
LIB=None

def children(key):
 out={}
 for m in key:
  inside=[c for c in key if c!=m and c&m==c]
  kids=[c for c in inside if not any(c!=d and c&d==c for d in inside)]
  used=0
  for c in kids:used|=c
  kids.extend(1<<b for b in range(9) if m&(1<<b) and not used&(1<<b));out[m]=tuple(sorted(kids))
 return out

@functools.lru_cache(maxsize=None)
def draft_orders(law,order):
 if law=='INTERVAL_BATCH':return (order,)
 if law=='ADJACENT_BATCH':base=list(order)
 else:
  units=[]
  for b in order:
   group=b//2
   if group not in units:units.append(group)
  base=[b for group in units for b in ([8] if group==4 else [2*group,2*group+1])]
 out=[]
 for swaps in itertools.product([0,1],repeat=4):
  o=base.copy()
  # singleton is last for all declared orders after unit ordering.
  if law!='ADJACENT_BATCH':assert o[-1]==8
  for j,x in enumerate(swaps):
   if x:o[2*j],o[2*j+1]=o[2*j+1],o[2*j]
  out.append(tuple(o))
 return tuple(out)


def ordered_probability(key,order,prefix=False):
 cc=children(key);pos={b:i for i,b in enumerate(order)};p=F(1)
 for m,kids in cc.items():
  labels=[b for b in order if m&(1<<b)];n=len(labels)
  if max(pos[b] for b in labels)-min(pos[b] for b in labels)+1!=n:return F(0)
  ordered=sorted(kids,key=lambda c:min(pos[b] for b in labels if c&(1<<b)))
  sizes=[c.bit_count() for c in ordered]
  if n<=3:
   if sizes!=[1]*n:return F(0)
  elif prefix:
   local=F(0)
   for b in [1,2,3]:
    if sizes==[b,n-b]:local+=F(1,3) if b==1 else F(1,6)
    if b>=2 and sizes==[1]*b+[n-b]:local+=F(1,6)
   p*=local
  else:
   k=len(kids)
   if k not in [2,3]:return F(0)
   p*=F(1,2*math.comb(n-1,k-1))
 return p


def probability(key,law,alpha,order,exact=False):
 key=tuple(sorted(k for k in key if k))
 if law=='RECENCY_COPY':
  global LIB
  if LIB is None:LIB=library()
  return LIB.copy_probability912((C.c_int*8)(*([0]*(8-len(key))+list(key))),(C.c_int*9)(*order),alpha)
 oo=draft_orders(law,tuple(order));p=sum((ordered_probability(key,o,law=='EW_PREFIX') for o in oo),F(0))/len(oo)
 return p if exact else float(p)


def decimal_copy(key,order,alpha,precision=80):
 with decimal.localcontext() as ctx:
  ctx.prec=precision;D=decimal.Decimal;p=D(1)/13;q=D(12)/13;cc=children(key);nodes=sorted(key,key=lambda m:(m.bit_count(),m));w={m:[D(1)]*135 for m in nodes};powers=[q**d for d in range(135)];prior={order[0]}
  for j,b in enumerate(order[1:],1):
   node=min((m for m in nodes if m&(1<<b) and any(m&(1<<a) for a in prior)),key=int.bit_count)
   weights={order[i]:D(1)/(D(j-i)**alpha) for i in range(j)};den=sum(weights.values())
   for d in range(135):
    mass=D(0)
    for a,weight in weights.items():
     if not node&(1<<a):continue
     cap=min(LENGTHS[a],LENGTHS[b])-2
     if d<=cap:mass+=weight*powers[d]*(D(1) if d==cap else p)
    w[node][d]*=mass/den
   prior.add(b)
  suffix={}
  for node in nodes:
   arr=[D(0)]*136
   for d in range(134,-1,-1):
    v=w[node][d]
    for child in cc[node]:
     if child in cc:v*=suffix[child][d+1]
    arr[d]=arr[d+1]+v
   suffix[node]=arr
  return suffix[511][0]


def norm_recursive(n,prefix=False):
 if n<=3:return F(1)
 if prefix:
  return sum((F(1,3)*norm_recursive(n-b,prefix)*(F(1) if b==1 else (norm_recursive(b,prefix)+1)/2) for b in [1,2,3]),F(0))
 out=F(0)
 for k in [2,3]:
  for cut in itertools.combinations(range(1,n),k-1):
   ends=(0,)+cut+(n,);v=F(1,2*math.comb(n-1,k-1))
   for a,b in zip(ends,ends[1:]):v*=norm_recursive(b-a,prefix)
   out+=v
 return out


def topology_tree(key,rng):
 cc=children(key);h={};depth={}
 def height(m):
  if m not in cc:return -1
  h[m]=1+max(height(c) for c in cc[m]);return h[m]
 height(511)
 def visit(m,parent):
  if m not in cc:return
  raw=int(math.log1p(-rng.random())/math.log(12/13));cap=min(LENGTHS[b] for b in range(9) if m&(1<<b))-2-h[m];depth[m]=min(parent+1+raw,cap)
  for child in cc[m]:visit(child,depth[m])
 visit(511,-1)
 return [[a,b,depth[min((m for m in key if m&(1<<a) and m&(1<<b)),key=int.bit_count)]] for a,b in itertools.combinations(range(9),2)]


def draw_topology(law,order,rng):
 if law=='INTERVAL_BATCH':o=list(order)
 else:o=list(rng.choice(draft_orders(law,tuple(order))))
 clades=[]
 def rec(o):
  n=len(o)
  if n==1:return
  clades.append(sum(1<<b for b in o))
  if n<=3:ends=list(range(1,n+1))
  elif law=='EW_PREFIX':
   b=rng.choice([1,2,3]);group=b==1 or rng.randrange(2)==0;ends=([b] if group else list(range(1,b+1)))+[n]
  else:ends=sorted(rng.sample(range(1,n),rng.choice([2,3])-1))+[n]
  start=0
  for end in ends:rec(o[start:end]);start=end
 rec(o);return tuple(sorted(clades)),o


def pricing():
 clock('stage2_exact_prices_before');rows=[];checks=[]
 for law,alpha,name,order in settings():
  p=probability(EYE,law,alpha,order);param=2 if alpha is not None else 0;bits=-math.log2(p) if p else None
  second=decimal_copy(EYE,order,alpha) if alpha is not None else probability(EYE,law,alpha,order,exact=True)
  assert abs(float(second)-p)<=1e-11*max(p,1e-300)
  rows.append(dict(id=sid(law,alpha,name),law=law,alpha=alpha,order=name,probability=p,probability_second_method=str(second),component_bits=bits,menu_bits=math.log2(15),parameter_bits=param,total_bits=bits+math.log2(15)+param if p else None,zero_support=not bool(p)))
 best=min(enumerate(rows),key=lambda iv:(iv[1]['total_bits'] if iv[1]['total_bits'] is not None else math.inf,iv[0]))[1]
 write('PRICES.json',dict(status='COMPLETE',rows=rows,cheapest=best,priors_sha256=hashlib.sha256((P/'PRIORS.md').read_bytes()).hexdigest(),second_method='80-digit independent Decimal copy DP; exact rational recursive history sums',tie_rule='law,alpha,order freeze order'))
 clock('stage2_exact_prices_complete',cheapest=best)


def relabels():
 clock('stage2_relabellings_before');keys=set()
 clade_leaves=[[b for b in range(9) if m&(1<<b)] for m in EYE]
 for perm in itertools.permutations(range(9)):keys.add(tuple(sorted(sum(1<<perm[b] for b in group) for group in clade_leaves)))
 assert len(keys)==5040;keys=sorted(keys);write('generated/relabel_keys.json',keys);rows=[]
 for law,alpha,name,order in settings():
  eye=probability(EYE,law,alpha,order);less=equal=greater=0;mass=0.;positive=0;precision_checks=0
  if alpha is not None:deye=decimal_copy(EYE,order,alpha)
  else:deye=probability(EYE,law,alpha,order,exact=True)
  for key in keys:
   v=probability(key,law,alpha,order);mass+=v;positive+=v>0
   if alpha is None:
    ev=probability(key,law,alpha,order,exact=True);cmp=(ev>deye)-(ev<deye)
   elif abs(v-eye)<=max(v,eye)*1e-10:
    ev=decimal_copy(key,order,alpha);precision_checks+=1
    # 80 digits resolves all physically relevant capped tails. Equal rational
    # circuits agree to roundoff; retain 65 significant digits for comparison.
    tol=abs(deye)*decimal.Decimal('1e-65');cmp=0 if abs(ev-deye)<tol else (ev>deye)-(ev<deye)
   else:cmp=(v>eye)-(v<eye)
   less+=cmp<0;equal+=cmp==0;greater+=cmp>0
  row=dict(id=sid(law,alpha,name),N=5040,less=less,equal=equal,greater=greater,inclusive_percentile=100*(less+equal)/5040,strict_percentile=100*less/5040,positive_support=positive,total_shape_probability=mass,decimal80_near_tie_checks=precision_checks)
  rows.append(row);write('NULL_PERCENTILES.json',dict(status='RUNNING',rows=rows));clock('relabel_setting_complete',**row)
 write('NULL_PERCENTILES.json',dict(status='COMPLETE',method='enumerate all9!/72=5040 distinct labelings; exact Fraction recursive comparisons; independent80-digit copy near-tie checks,65-digit equality tolerance',rows=rows))
 clock('stage2_relabellings_complete',n=5040)
if __name__=='__main__':{'pricing':pricing,'relabels':relabels}[sys.argv[1]]()
