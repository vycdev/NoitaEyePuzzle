"""Independent label-location scatter implementation, including finite PRF."""
import hashlib,itertools,json
MASK=(1<<32)-1
class Random:
 def __init__(self,*tags):self.s=int.from_bytes(hashlib.sha256(json.dumps([238000000,*tags],separators=(',',':')).encode()).digest()[:4],'little')
 def below(self,n):
  self.s=(self.s+0x6D2B79F5)&MASK;t=((self.s^(self.s>>15))*(1|self.s))&MASK
  t^=(t+(((t^(t>>7))*(61|t))&MASK))&MASK
  return (((t^(t>>14))&MASK)*n)>>32
 def shuffle(self,a):
  a=list(a)
  for i in range(len(a)-1,0,-1):j=self.below(i+1);a[i],a[j]=a[j],a[i]
  return a
class Machine:
 def __init__(self,k):self.k=k;self.n=len(k['deck']);self.A=len(k['read']);self.perms={i:list(itertools.permutations(range(i))) for i in range(4)};self.cache={}
 def alias(self,h):
  k=self.k;g=list(range(self.A))
  if k['id']=='LR4':
   z=sum(a*w for a,w in zip(h,k['weights']))%6
   for j,b in enumerate(k['triples']):
    pp=self.perms[len(b)];p=pp[(z+(k['offsetN'] if j else k['offsetF']))%len(pp)]
    for i,a in enumerate(b):g[a]=b[p[i]]
  return g
 def action(self,h,a):
  k=self.k
  if k['id'] in ('LR4','TB3'):return k['actions'][a]
  tag=tuple(h)
  if tag not in self.cache:
   V=list(range(self.n))
   if k['id']=='BC4':
    r=Random('context',k['id'],k['trial'],h)
    for pool in [k['nonF'],k['nonN']]:
     v=r.shuffle(pool)
     for j in range(0,min(4,len(v)-1),2):
      if r.below(2):V[v[j]],V[v[j+1]]=V[v[j+1]],V[v[j]]
   elif k['id']=='SG4':
    z=sum(a*w for a,w in zip(h,k['weights']))%6
    for b,off in [(k['blockF'],k['offsetF']),(k['blockN'],k['offsetN'])]:
     pp=self.perms[len(b)];p=pp[(z+off)%len(pp)]
     for i,site in enumerate(b):V[site]=b[p[i]]
   self.cache[tag]=V
  return [k['actions'][a][p] for p in self.cache[tag]]
 def codec(self,seq,decode=True,trace=False):
  k=self.k;pos={label:site for site,label in enumerate(k['deck'])};h=[self.A]*k['H'];pi=k.get('pi',list(range(self.A)));out=[];states=[]
  for v in seq:
   g=self.alias(h)
   physical=k['read'].index(pos[v]) if decode else g[pi[v]];a=pi.index(g.index(physical)) if decode else v
   c=next(label for label,site in pos.items() if site==k['read'][physical]);U=self.action(h,physical)
   assert sorted(U)==list(range(self.n));assert all(U[p]!=k['read'][physical] for p in k['read'])
   if trace:states.append(dict(deck=[next(label for label,site in pos.items() if site==p) for p in range(self.n)],h=h[:],a=a,physical=physical,c=c,U=U))
   inv={origin:destination for destination,origin in enumerate(U)};pos={label:inv[site] for label,site in pos.items()};out.append(a if decode else c)
   if k['H']:h=h[1:]+[pi[a]]
  return out,states
