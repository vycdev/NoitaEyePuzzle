import itertools as it, random, json, hashlib, pathlib, subprocess, sys, time, math
from check import count, forward
from controls import inverse
P=pathlib.Path(__file__).parent
EDGE=[[0,2,1,2,5]]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def make(n,a,lf,seed):
 rng=random.Random(seed); sites=list(range(n));r=tuple(rng.sample(sites,a));ps=list(it.permutations(sites));ss=[]
 for s in ps:
  x=0;seen=set()
  while x not in seen:seen.add(x);x=s[x]
  if x==0 and len(seen)==n and all(s[x] not in r for x in r):ss.append(s)
 if not ss:return None
 s=rng.choice(ss); ts=[]
 for i in sites:
  for j in range(i+1,n):
   t=sites.copy();t[i],t[j]=t[j],t[i];ts.append(tuple(t))
 acts=[]
 for x in range(a):acts.append(rng.choice([t for t in ts if all(s[t[y]]!=r[x] for y in r)]))
 d=tuple(rng.sample(sites,n));u=tuple(tuple(s[t[i]] for i in sites) for t in acts);k=(d,r,s,u)
 prefixes=list(it.product(range(a),repeat=2));p0=rng.choice(prefixes);p1=rng.choice([x for x in prefixes if x!=p0]);shared=tuple(rng.randrange(a) for _ in range(5));words=[p0+shared+(rng.randrange(a),),p1+shared+(rng.randrange(a),)]
 c=[list(forward(k,w,lf)) for w in words];return {'n':n,'a':a,'lf':lf,'seed':seed,'d':d,'r':r,'s':s,'t':acts,'words':words,'cipher':c,'edges':EDGE}
def key(f):
 n=f['n'];s=f['s'];return (tuple(f['d']),tuple(f['r']),tuple(s),tuple(tuple(s[t[i]] for i in range(n)) for t in f['t']))
def legal(f):
 n=f['n'];a=f['a'];d=f['d'];r=f['r'];s=f['s'];ts=f['t'];sites=set(range(n))
 if set(d)!=sites or len(d)!=n or len(r)!=a or len(set(r))!=a or not set(r)<=sites or set(s)!=sites or len(s)!=n or len(ts)!=a:return False
 x=0;seen=set()
 while x not in seen:seen.add(x);x=s[x]
 if x!=0 or len(seen)!=n or any(s[x] in r for x in r):return False
 for i,t in enumerate(ts):
  if set(t)!=sites or len(t)!=n or sum(t[j]!=j for j in range(n))!=2 or any(t[t[j]]!=j for j in range(n)) or any(s[t[y]]==r[i] for y in r):return False
 return True
def orbit(f):
 assert legal(f);n=f['n'];r=f['r'];q=next(i for i in range(n) if i not in r);tuples=set()
 for g in it.permutations(range(n)):
  rr=tuple(g[x] for x in r);qq=next(i for i in range(n) if i not in rr)
  if f['lf'] and g[q]!=qq:continue
  inv=[g.index(i) for i in range(n)];d=tuple(f['d'][inv[i]] for i in range(n));s=tuple(g[f['s'][inv[i]]] for i in range(n));ts=[tuple(g[t[inv[i]]] for i in range(n)) for t in f['t']];h=dict(f,d=d,r=rr,s=s,t=ts)
  assert legal(h);kk=key(h);tuples.add((d,rr,s,tuple(ts)))
  assert [list(forward(kk,w,f['lf'])) for w in f['words']]==f['cipher']
  assert [inverse(kk,c,f['lf']) for c in f['cipher']]==[tuple(w) for w in f['words']]
 expected=math.factorial(n)//(n-f['a']) if f['lf'] else math.factorial(n);assert len(tuples)==expected;return expected
def observe(f,corrupt=False):
 c=[x.copy() for x in f['cipher']]
 if corrupt:c[1][2]=(c[1][2]+1)%f['n']
 return {'n':f['n'],'a':f['a'],'lf':f['lf'],'cipher':c,'edges':EDGE}
def calculate(o):
 z=count(o['n'],o['a'],o['lf'],o['cipher'],o['edges']);return dict(zip(('K','C0','CE','CEI','isomorph','frame_factor'),z))
def fixture(n,a,lf,seed):
 f=make(n,a,lf,seed);assert f and legal(f); assert [inverse(key(f),c,lf) for c in f['cipher']]==[tuple(x) for x in f['words']];orb=orbit(f)
 rows=[]
 for corrupt in (False,True):
  o=observe(f,corrupt);v=calculate(o); assert v['K']>0 and all(v[x]%orb==0 for x in ('K','C0','CE','CEI'));rows.append({'input':o,'input_hash':digest(o),'counts':v,'orbit':orb,'complete':True})
 assert rows[0]['counts']['CE']>0
 return f,rows
if __name__=='__main__':
 n,a,lf,seed=map(int,sys.argv[1:5]);t=time.monotonic();f,r=fixture(n,a,lf,seed);print(json.dumps({'key':f,'rows':r,'seconds':time.monotonic()-t},sort_keys=True))
