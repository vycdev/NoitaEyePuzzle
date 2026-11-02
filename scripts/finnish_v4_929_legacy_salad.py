from finnish_v4_929_legacy_source import *
import bisect
SALADS={};SALADCACHE={}
def salad_segment(A,n,trailing,rng,exclude=()):
 if A not in SALADS:
  m=models(A);by=collections.defaultdict(list)
  for w,c in m['counts'].items():by[len(w)+1].append((w,c/m['total']))
  z=[1.]+[0.]*138
  for i in range(1,len(z)):z[i]=sum(sum(p for _,p in ws)*z[i-k] for k,ws in by.items() if k<=i)
  SALADS[A]=(by,z)
 by,z=SALADS[A];left=n if trailing else n+1;out=[];first=True
 while left:
  ex=tuple(sorted(exclude)) if first else ();opts=[]
  for k,ws in by.items():
   if k>left or z[left-k]<=0:continue
   ck=(A,k,ex)
   if ck not in SALADCACHE:
    ww=[];cum=[];v=0.
    for w,p in ws:
     if alphabet(A).index(w[0]) in ex:continue
     ww.append(w);v+=p;cum.append(v)
    SALADCACHE[ck]=(ww,cum,v)
   ww,cum,v=SALADCACHE[ck]
   if v:opts.append((k,v*z[left-k],ww,cum,v))
  if not opts:raise RuntimeError(('SALAD_LENGTH',A,n,left,exclude))
  u=rng.random()*sum(o[1] for o in opts);opt=opts[-1]
  for o in opts:
   u-=o[1]
   if u<=0:opt=o;break
  k,_,ww,cum,v=opt;w=ww[min(len(ww)-1,bisect.bisect_left(cum,rng.random()*v))]
  out.append(w+' ');left-=k;first=False
 s=''.join(out);return s if trailing else s[:-1]
def salad(A,seed):
 rng=random.Random(seed);texts=['']*9
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[];trailing=False
  else:ids,end,children=node;trailing=True
  s=salad_segment(A,end-start,trailing,rng,exclude)
  for b in ids:texts[b]+=s
  used=[]
  for ch in children:used.append(grow(ch,end,used))
  return alphabet(A).index(s[0])
 grow(TOPO,0);pt=[sequence(s,A).tolist() for s in texts]
 assert all(pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f] for i,j,f in TREE)
 return pt
