"""Independent exact likelihood and key integration of finite enumerator output."""
import itertools as it, math, json
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
C=Q(7836693,500000000)
def canonical(xs):
 d={};return tuple(d.setdefault(x,len(d)) for x in xs)
def source(p,rows):
 a=p['a'];lens=p['lengths']; opens=[0]*9;k=0
 for i in range(9):
  for j in range(i+1,9):
   t=p['prefix'][k];k+=1
   if rows[i][:t]!=rows[j][:t] or rows[i][t]==rows[j][t]:return Q(0)
   opens[i]=max(opens[i],t);opens[j]=max(opens[j],t)
 forks={t:children for t,group,children in p['forks']}
 @lru_cache(None)
 def column(t,indices):
  ch=forks.get(t,[]);total=Q(0)
  for base in range(a):
   for labels in it.permutations(range(a),len(ch)):
    val=Q(1); assigned={i:labels[k] for k,child in enumerate(ch) for i in child}
    for i in indices:
     v=assigned.get(i,base); observed=rows[i][t]
     if t<=opens[i]:
      if observed!=v:val=Q(0);break
     else:val*=Q(22,25) if observed==v else Q(3,25*(a-1))
    total+=val
  return total/(a*math.perm(a,len(ch)))
 pre=Q(1);choices={2:[[0,1,2]],3:[[3],[5]],4:[[4]],5:[[6],[7],[8]]}
 for t in range(6):
  if t not in choices:pre*=column(t,tuple(range(9)));continue
  term=Q(0)
  for child in choices[t]:
   if len({rows[b][t] for b in child})==1:
    term+=column(t,tuple(b for b in range(9) if b not in child))/a
  pre*=term/len(choices[t])
 if not pre:return Q(0)
 out=Q(0)
 for m in range(p['motif_min'],p['motif_max']+1):
  starts=[list(range(6,lens[b]-m-off+1)) for b,off in zip((1,2),p['motif_offsets'])]
  subtotal=Q(0)
  for starts_pair in it.product(*starts):
   cells=[[] for _ in range(m)];covered=set()
   for b,start,off in zip((1,2),starts_pair,p['motif_offsets']):
    for shift in (0,off):
     for j in range(m):cells[j].append((b,start+shift+j));covered.add((b,start+shift+j))
   for edit in (0,1,2):
    if any(len({rows[b][t] for b,t in group if (b,t)!=(edit,6)})>1 for group in cells):continue
    q=Q(1,3*a**(m+1))
    for t in range(6,max(lens)):
     indices=tuple(b for b in range(9) if t<lens[b] and (b,t) not in covered and (b,t)!=(edit,6))
     q*=column(t,indices)
    subtotal+=q
  out+=subtotal/(len(starts[0])*len(starts[1]))
 return pre*out/(p['motif_max']-p['motif_min']+1)

def keyweight(p,S,R,ps):
 n,a,f=p['n'],p['a'],p['f'];rest=set(range(n))-set(R);out=Q(0)
 for extra in it.combinations(sorted(rest),f-a):
  F=set(R)|set(extra);g=n-f;k=sum(S[x] not in F for x in F)
  w=Q(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k))*C**k*(1-C)**(min(f,g)-k)
  w/=math.comb(n,a)*math.comb(n-a,f-a)
  def pw(pair):
   x,y=pair
   return C/n*(Q(1,f)+Q(1,g)) if ((x in F)!=(y in F)) else (1-C)*Q(2,n*(f-1 if x in F else g-1))
  pairs=list(it.combinations(range(n),2))
  for j,pair in enumerate(ps):
   norm=Q(0)
   for x,y in pairs:
    U=list(S);U[x],U[y]=U[y],U[x]
    if all(U[r]!=R[j] for r in R):norm+=pw((x,y))
   w*=pw(pair)/norm
  out+=w
 return out

def evaluate(packet,path,weighter=keyweight):
 p=packet['params'];n,a=p['n'],p['a'];pairs=list(it.combinations(range(n),2));masses={};witnesses={};count=0
 for line in Path(path).read_text().splitlines():
  text,s,r,pr=line.split();S=tuple(map(int,s));R=tuple(map(int,r));ps=[pairs[ord(v)-ord('A')] for v in pr]
  flat=tuple(map(int,text));T=canonical(flat);k=0;out=[]
  for ct in packet['ciphertext']:
   deck=list(range(n));cur=[]
   for c in ct:
    j=flat[k];k+=1; assert deck[R[j]]==c
    U=list(S);x,y=ps[j];U[x],U[y]=U[y],U[x];deck=[deck[z] for z in U];cur.append(j)
   out.append(cur)
  assert all(all((lambda U: U[rr]!=R[j])((lambda U,x,y:(U.__setitem__(x,S[y]),U.__setitem__(y,S[x]),U)[2])(list(S),*ps[j])) for rr in R) for j in range(a))
  masses[T]=masses.get(T,Q())+weighter(p,S,R,ps);witnesses[T]=True;count+=1
 positive={};likes={}
 for text,w in masses.items():
  split=[];k=0
  for length in p['lengths']:split.append(text[k:k+length]);k+=length
  prob=source(p,tuple(split));likes[text]=prob
  if prob:positive[text]=w*prob
 z=sum(positive.values(),Q());post={t:w/z for t,w in positive.items()} if z else {}
 radius=sum(p['lengths'])//50
 def dist(x,y):return min(sum(u!=perm[v] for u,v in zip(x,y)) for perm in it.permutations(range(a)))
 balls={x:sum((v for y,v in post.items() if dist(x,y)<=radius),Q()) for x in post}
 best=max(balls.values()) if balls else None
 fmt=lambda d:{''.join(map(str,k)):str(v) for k,v in sorted(d.items())}
 return {'physical_classes':len(masses),'key_witnesses':count,'positive_classes':len(post),'key_masses':fmt({k:masses[k] for k in positive}),'source':fmt({k:likes[k] for k in positive}),'posterior':fmt(post),'centres':[''.join(map(str,k)) for k,v in sorted(balls.items()) if v==best],'radius':radius}
