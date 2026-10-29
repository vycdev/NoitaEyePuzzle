#!/usr/bin/env python3
"""Independent location-form physical replay, equality-pattern detector and graph checks."""
from physical284 import chart
from graph_tests284 import validate_graph

def inverse(p):
 out=[0]*len(p)
 for i,v in enumerate(p):out[v]=i
 return out

def decode(k,c):
 invbase=inverse(k['deck']);actions=[inverse(u) for u in k['actions']];loc=invbase[:];prev=None;h=[len(k['read'])]*k['H'] if k['id'] in ('RA12','SR12') else []
 result=[];guards=0;spare=min(set(range(83))-set(k['read']));cache={}
 for v in c:
  kind=k['id']
  if kind=='TB3':q=loc[:]
  elif kind in ('RA12','SR12'):
   tag=tuple(h) if kind=='RA12' else sum((2**i)*x for i,x in enumerate(h))%83
   if tag not in cache:cache[tag]=inverse(chart(k,h))
   base=loc if kind=='RA12' else invbase;q=[cache[tag][x] for x in base]
  elif kind=='RP16':
   q=invbase[:]
   for a in h:q=[actions[a][x] for x in q]
  elif kind=='FA16':
   aa=1;bb=0
   for a in h:bb=(bb+aa*k['beta'][a])%83;aa=aa*k['alpha'][a]%83
   mult=pow(aa,-1,83);q=[((x-bb)*mult)%83 for x in invbase]
  if prev is not None and q[prev] in k['read']:
   other=q.index(spare);q[prev],q[other]=q[other],q[prev];guards+=1
  a=k['read'].index(q[v]);result.append(a);prev=v
  if kind in ('TB3','RA12'):loc=[actions[a][x] for x in loc]
  if k['H']:h=(h+[a])[-k['H']:]
 return result,guards

def detector(bodies):
 cuts=[];out=[]
 for j,b in enumerate(bodies):
  c=0
  for a in bodies[:j]:
   z=0
   while z<min(len(a),len(b)) and a[z]==b[z]:z+=1
   c=max(c,z)
  cuts.append(c)
 for i in range(len(bodies)):
  for j in range(i+1,len(bodies)):
   a,b=bodies[i],bodies[j]
   for x in range(cuts[i],len(a)):
    for y in range(cuts[j],len(b)):
     n=0
     while x+n<len(a) and y+n<len(b):
      if any((a[x+n]==a[x+t]) != (b[y+n]==b[y+t]) for t in range(n)):break
      n+=1
     if n<24 or n-len(set(a[x:x+n]))<3 or 4*sum(a[x+t]==b[y+t] for t in range(n))>n:continue
     if x>cuts[i] and y>cuts[j] and all((a[x-1+p]==a[x-1+q])==(b[y-1+p]==b[y-1+q]) for p in range(n+1) for q in range(p)):continue
     out.append((i,j,x,y,n,tuple(sorted(dict(zip(a[x:x+n],b[y:y+n])).items()))))
 return out

def check(q,d):
 for p,c,t in zip(q['pt'],q['S'],q['trace']):
  a,g=decode(q['key'],c);assert a==p and g==t['guards']
 expected=detector(q['S']);got=[(h['i'],h['j'],h['x'],h['y'],h['n'],tuple(tuple(x) for x in h['map'])) for h in d['passages']]
 assert expected==got
 validate_graph(q['S'],d['passages'],d['structure'])
 scalar_check(q['S'],d)
 graph_independent(q['S'],d)

def scalar_check(S,d):
 from fractions import Fraction
 from collections import Counter
 from math import sqrt
 H=d['passages'];opens=(24,24,24,5,9,5,20,20,20)
 keep=[set(range(opens[i],len(b))) for i,b in enumerate(S)];masked=[x.copy() for x in keep]
 for h in H:
  for z in range(h['n']):masked[h['i']].discard(h['x']+z);masked[h['j']].discard(h['y']+z)
 def qscore(c,B):
  n=sum(c.values())
  return Fraction(sum((B*c.get(i,0)-n)**2 for i in range(B)),B*n) if n else None
 allc=Counter(x for b in S for x in b)
 def count(mask):
  return Counter(S[i][t] for i in range(9) for t in mask[i])
 def transitions(mask):
  # Encode ordered distinct labels into 6806 bins.
  c=Counter()
  for i,b in enumerate(S):
   for t in mask[i]:
    if t-1 in mask[i]:
     x,y=b[t-1],b[t];assert x!=y
     c[x*82+y-(y>x)]+=1
  return c
 def qpair(c):
  n=sum(c.values());return Fraction(sum((6806*c.get(i,0)-n)**2 for i in range(6806)),6806*n) if n else None
 checks={'flatness':qscore(allc,83),'b':qscore(count(keep),83),'bc':qscore(count(masked),83),'T_b':qpair(transitions(keep)),'T_bc':qpair(transitions(masked))}
 for k,v in checks.items():assert (None if v is None else [v.numerator,v.denominator])==d['scalar'][k],k
 per=[Counter(S[i][t] for t in keep[i]) for i in range(9)];N=sum(sum(h.values()) for h in per)
 # Expanded covariance form, separate from pairwise product implementation.
 c6=Fraction(83*sum(sum(h[a] for h in per)**2-sum(h[a]**2 for h in per) for a in range(83)),N)-Fraction(N*N-sum(sum(h.values())**2 for h in per),N) if N else None
 assert (None if c6 is None else [c6.numerator,c6.denominator])==d['scalar']['C6']
 # Spearman midranks built by counting smaller and equal entries.
 E=[sum(per[i][x] for i in (0,2,4,6,8)) for x in range(83)];W=[sum(per[i][x] for i in (1,3,5,7)) for x in range(83)]
 def rank(a):return [sum(y<x for y in a)+(sum(y==x for y in a)+1)/2 for x in a]
 a,b=rank(E),rank(W);ma=sum(a)/83;mb=sum(b)/83;den=sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b));v=sum((x-ma)*(y-mb) for x,y in zip(a,b))/den if den else None
 assert v==d['scalar']['EW_b']

def graph_independent(S,d):
 from itertools import permutations,product
 from structure284 import SPECIAL
 H=d['passages'];G=d['structure'];n=len(S)
 arcs={}
 for z,h in enumerate(H):
  for a,b,x,y,m in ((h['i'],h['j'],h['x'],h['y'],dict(h['map'])),(h['j'],h['i'],h['y'],h['x'],{v:k for k,v in h['map']})):
   arcs.setdefault((a,b),[]).append((z,x,y,h['n'],m))
 found=0;cap=False
 # Lexical first vertex and reverse orientation independently enumerate simple
 # cycles. Products select passage arrows, then inspect all offsets and windows.
 for length in range(2,min(8,n)+1):
  for order in permutations(range(n),length):
   if order[0]!=min(order) or (length>2 and order[1]>order[-1]):continue
   options=[arcs.get((order[i],order[(i+1)%length]),[]) for i in range(length)]
   if any(not x for x in options):continue
   for path in product(*options):
    ids=[p[0] for p in path]
    if any(ids[i]==ids[(i+1)%length] for i in range(length)):continue
    if length==2 and ids[0]>ids[1]:continue
    off=0;lo=-10**6;hi=10**6
    for _,x,y,size,_ in path:
     lo=max(lo,x-off);hi=min(hi,x+size-off);off+=y-x
    if not off and lo<hi:
     found+=1
     if found>=69:cap=True;break
   if cap:break
  if cap:break
 closed=G['closures']
 assert closed['status']!='UNKNOWN','independent graph cannot certify UNKNOWN as complete'
 if closed['status']=='AT_LEAST':assert cap and closed['count']>=69
 else:assert not cap and found==closed['count'],(found,closed)
 # Recount noncommuting arrows by explicit jointly-defined compositions.
 count=0
 for i,h in enumerate(H):
  a=dict(h['map'])
  for q in H[i+1:]:
   if (h['i'],h['j'],h['x'],h['y'],h['n']) in SPECIAL and (q['i'],q['j'],q['x'],q['y'],q['n']) in SPECIAL:continue
   b=dict(q['map']); count+=any(x in b and a[x] in b and b[x] in a and b[a[x]]!=a[b[x]] for x in a)
 assert count==G['noncommuting']
