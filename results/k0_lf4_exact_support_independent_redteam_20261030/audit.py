#!/usr/bin/env python3
import hashlib,itertools,json,math,os,pathlib,sys,time
P=pathlib.Path(__file__).parent
G=P/'generated'
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def parity(p): return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def legal(p,a): return all(p[b]!=a for b in range(2))
def kernel(y):
 d={};return ''.join(str(d.setdefault(x,len(d))) for x in y) or '-'
def scatter(n,p,q,w,reader,initial=None, trace=False):
 # Inverse deck: the location of each face. Persistent actions move faces by inverse permutation.
 loc=list(range(n)) if initial is None else [initial.index(f) for f in range(n)]
 prev=None; hist=[]; out=[]; states=[]
 for a in w:
  site=(sum(hist)-a)%2 if reader else a
  at=[loc.index(s) for s in range(n)]
  if prev is not None and loc[prev]<2:
   at[loc[prev]],at[2]=at[2],at[loc[prev]]
  y=at[site];out.append(y)
  action=(p,q)[a]; inv=[action.index(s) for s in range(n)]
  loc=[inv[s] for s in loc];prev=y;hist=(hist+[a])[-3:]
  states.append((tuple(loc.index(s) for s in range(n)),prev,tuple(hist)))
 return out,states
def gather(n,p,q,w,reader,initial=None):
 d=list(range(n)) if initial is None else list(initial);prev=None;hist=[];out=[];states=[]
 for a in w:
  site=(sum(hist)-a)%2 if reader else a
  tmp=d.copy()
  if prev is not None and d.index(prev)<2:
   j=d.index(prev);tmp[j],tmp[2]=tmp[2],tmp[j]
  y=tmp[site];out.append(y);action=(p,q)[a];d=[d[action[s]] for s in range(n)];prev=y;hist=(hist+[a])[-3:];states.append((tuple(d),prev,tuple(hist)))
 return out,states
def targets(n,l):
 if not l:return {'-'}
 r=set()
 def rec(s,k):
  if len(s)==l:r.add(s);return
  for x in range(min(k+1,n)):
   if x!=int(s[-1]):rec(s+str(x),max(k,x+1))
 rec('0',1);return r
def factors(perm,count):
 # Construct transpositions by repeatedly exchanging images to sort to identity.
 q=list(perm);sw=[]
 for i in range(len(q)):
  if q[i]!=i:
   j=q.index(i);q[i],q[j]=q[j],q[i];sw.append((i,j))
 # q = original after right multiplication by swaps; reversed product gives original
 sw=sw[::-1]
 assert len(sw)<=count and (count-len(sw))%2==0
 sw += [(0,1)]*(count-len(sw))
 v=list(range(len(q)))
 for i,j in sw:v=[(j if x==i else i if x==j else x) for x in v]
 assert v==list(perm)
 return sw
def validate(n,r,m,l,line):
 parts=line.split();assert len(parts)==5
 k,pp,qq,ww,raw=parts;p=tuple(map(int,pp));q=tuple(map(int,qq));w=[] if ww=='-' else list(map(int,ww))
 assert sorted(p)==list(range(n)) and sorted(q)==list(range(n)) and legal(p,0) and legal(q,1)
 assert len(w)==l and all(x in (0,1) for x in w)
 if m:
  assert parity(p)==parity(q)
  S=p if m==1 else tuple((i+1)%n for i in range(n))
  assert m!=2 or parity(p)==(n-1)%2
  inv=[S.index(i) for i in range(n)]
  for u in (p,q):
   t=[inv[u[i]] for i in range(n)]
   for c in (4,8):factors(t,c)
 out,_=scatter(n,p,q,w,r);assert (''.join(map(str,out)) or '-')==raw and kernel(out)==k
 return k
def reduce(d,n,pilot=False,validate_all=True):
 report={}
 for r in range(2):
  for m in range(3):
   for l in range(11):
    path=d/f'n{n}r{r}m{m}l{l}.txt'; rows=path.read_text().splitlines();ks=[]
    for line in rows:
     k=line.split()[0];ks.append(k)
     if validate_all or l==10:validate(n,r,m,l,line)
    assert len(ks)==len(set(ks)); target=targets(n,l);assert set(ks)<=target
    report[f'{r},{m},{l}']={'covered':len(ks),'target':len(target),'missing':sorted(target-set(ks))}
 return report
def controls():
 n=5;perms=list(itertools.permutations(range(n)));p0=[p for p in perms if legal(p,0)];p1=[p for p in perms if legal(p,1)]; checks=0
 for p in p0:
  for q in p1:
   if parity(p)!=parity(q):continue
   for l in range(7):
    for w in itertools.product(range(2),repeat=l):
     for r in range(2):assert scatter(n,p,q,w,r)==gather(n,p,q,w,r);checks+=1
 p,q=next((p,q) for p in p0 for q in p1 if parity(p)==parity(q))
 for perm in perms:
  for r in range(2):
   for w in ((0,), (0,1,1,0,1,0,1)):
    y,s=scatter(n,p,q,w,r,perm); y0,s0=scatter(n,p,q,w,r);assert kernel(y)==kernel(y0) and (y,s)==gather(n,p,q,w,r,perm)
 for n in (5,6):
  for l in range(11):
   v=sum(math.prod(range(n-int(max(k))+0,n+1)) if False else math.factorial(n)//math.factorial(n-(int(max(k))+1)) for k in targets(n,l)) if l else 1
   assert v==(n*(n-1)**(l-1) if l else 1)
 return {'pairs':sum(parity(p)==parity(q) for p in p0 for q in p1),'input_reader_checks':checks,'all_initial_permutations':120,'falling_factorial':'pass'}
if __name__=='__main__':
 op=sys.argv[1]
 if op=='controls': print(json.dumps(controls(),sort_keys=True))
 if op=='reduce':
  d=pathlib.Path(sys.argv[2]);n=int(sys.argv[3]);out=reduce(d,n);(d/f'report{n}.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('reduced',n,flush=True)
