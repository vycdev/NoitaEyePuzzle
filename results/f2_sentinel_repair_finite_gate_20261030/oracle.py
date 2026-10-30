"""Step 367 independent finite physical oracle; no producer imports."""
import itertools, random, json, hashlib, pathlib, time
P=pathlib.Path(__file__).parent
G=P/'generated'
def compose(p,q): return tuple(p[x] for x in q)
def inverse(p):
 out=[0]*len(p)
 for i,v in enumerate(p): out[v]=i
 return tuple(out)
def domain(n,m):
 ident=tuple(range(n)); swaps=[]
 for i in range(n):
  for j in range(i+1,n):
   a=list(ident);a[i],a[j]=a[j],a[i];swaps.append(tuple(a))
 cur={ident}
 for _ in range(m): cur={compose(x,s) for x in cur for s in swaps}
 return sorted(cur)
def distance(p):
 unseen=set(range(len(p))); c=0
 while unseen:
  x=next(iter(unseen));c+=1
  while x in unseen: unseen.remove(x);x=p[x]
 return len(p)-c
def cycles(n):
 for tail in itertools.permutations(range(1,n)):
  order=(0,)+tail;p=[0]*n
  for a,b in zip(order,order[1:]+order[:1]):p[a]=b
  yield tuple(p)
def parse(path):
 t=iter(path.read_text().split());n=int(next(t));a=int(next(t));m=int(next(t));cy=int(next(t));next(t);next(t);next(t);b=int(next(t));known=[]
 for _ in range(b):
  l=int(next(t));known.append({'pt':[int(next(t)) for _ in range(l)],'ct':[int(next(t)) for _ in range(l)]})
 return dict(N=n,A=a,m=m,cell='uniform-tiny' if cy else 'generic-tiny',known=known)
def emit(k,pt):
 deck=list(range(len(k['S'])));out=[]
 for a in pt:
  out.append(deck[k['r'][a]]);deck=[deck[x] for x in k['U'][a]]
 return out
def replay(k,p):
 n=p['N'];r=k['r'];s=tuple(k['S']);u=k['U'];assert k['D']==list(range(n));assert len(set(r))==p['A'];assert sorted(s)==list(range(n))
 si=inverse(s)
 if p['cell'].startswith('uniform'):
  x=0; seen=set()
  for _ in range(n): seen.add(x);x=s[x]
  assert len(seen)==n and x==0 and not set(r)&{s[x] for x in r}
 for a,v in enumerate(u):
  assert sorted(v)==list(range(n));d=distance(compose(si,v));assert d<=p['m'] and (p['m']-d)%2==0
  assert all(v[x]!=r[a] for x in r)
 for b in p['known']:
  assert emit(k,b['pt'])==b['ct'];pos=list(range(n))
  for a,c in zip(b['pt'],b['ct']):
   assert pos[c]==r[a];inv=inverse(u[a]);pos=[inv[x] for x in pos]
 return True
def signature(k): return json.dumps([k['S'],k['r'],k['U']],separators=(',',':'))
def enumerate_keys(p,cap=600):
 n=p['N'];A=p['A'];m=p['m'];start=time.monotonic();out=[]; ds=domain(n,m);ids=tuple(range(n));first={}
 for b in p['known']:
  if b['pt']:
   a=b['pt'][0];c=b['ct'][0]
   if a in first and first[a]!=c:return [],True
   first[a]=c
 readers=[r for r in itertools.permutations(range(n),A) if all(r[a]==c for a,c in first.items())]
 ss=cycles(n) if p['cell'].startswith('uniform') else itertools.permutations(range(n))
 for s in ss:
  if time.monotonic()-start>cap:return sorted(out),False
  for r in readers:
   if p['cell'].startswith('uniform') and set(r)&{s[x] for x in r}:continue
   opts=[]
   for a in range(A): opts.append([compose(s,t) for t in ds if all(s[t[x]]!=r[a] for x in r)])
   for us in itertools.product(*opts):
    # A mismatch at any observed prefix is final for this complete physical key.
    k={'D':list(ids),'S':list(s),'r':list(r),'U':[list(x) for x in us]}
    if all(emit(k,b['pt'])==b['ct'] for b in p['known']):
     replay(k,p);out.append(signature(k))
 return sorted(out),True
def fresh(seed,n,m):
 rng=random.Random(seed);ss=list(cycles(n));ds=domain(n,m);rejections=0
 while True:
  s=rng.choice(ss);r=rng.sample(range(n),2);us=[compose(s,rng.choice(ds)) for _ in range(2)]
  if not set(r)&{s[x] for x in r} and all(us[a][x]!=r[a] for a in range(2) for x in r):break
  rejections+=1
 k=dict(D=list(range(n)),S=list(s),r=r,U=[list(u) for u in us]);prefix=[rng.randrange(2) for _ in range(3)];known=[]
 for l in (9,11,13):
  pt=prefix+[rng.randrange(2) for _ in range(l-3)];known.append(dict(pt=pt,ct=emit(k,pt)))
 p=dict(N=n,A=2,m=m,cell='uniform-tiny',known=known);replay(k,p)
 return p,rejections
if __name__=='__main__':
 report=[]
 for n in range(2,7):
  for m in range(5):
   d=domain(n,m);rule=[p for p in itertools.permutations(range(n)) if distance(p)<=m and (m-distance(p))%2==0];assert d==rule
   report.append(dict(n=n,m=m,count=len(d)))
 (G/'domains.json').write_text(json.dumps(report,indent=2)+'\n')
