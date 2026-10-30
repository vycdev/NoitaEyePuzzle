"""Independent injection-state/direct word oracle. No full-P oracle import."""
import itertools as it
from collections import Counter
from math import factorial

def setup(c):
 B=[set() for _ in c['S']]
 for w in c['H']:
  for i,t in [(w['i'],w['start']),(w['j'],w['other_start'])]:B[i].update(range(t,t+w['length']))
 U=sorted({c['S'][i][t] for i,b in enumerate(B) for t in b})
 M={c['S'][i][t] for i,b in enumerate(B) for t in b if t<=c['OPEN'][i]}
 return B,U,M

def bases(c,q):
 B,U,M=setup(c);x=dict(zip(U,q))
 if any(x[m]!=m for m in M):return None
 T=[[v if t<=c['OPEN'][i] else x[v] if t in B[i] else None for t,v in enumerate(s)] for i,s in enumerate(c['S'])]
 for s,t in zip(c['S'],T):
  a=Counter(s);b=Counter(v for v in t if v is not None)
  if any(b[v]>a[v] for v in b) or any(v is not None and v==w for v,w in zip(t,t[1:])):return None
 return T

def graph(c):
 B,U,M=setup(c);N=c['N'];states=[q for q in it.permutations(range(N),len(U)) if bases(c,q) is not None];index={q:i for i,q in enumerate(states)}
 K=[[0]*len(states) for _ in states]
 for row,q in enumerate(states):
  # Only quotient coordinates and currently unused IMAGES; no completion of P.
  for i,a in enumerate(U):
   if a in M:continue
   for j in range(i):
    if U[j] in M:continue
    z=list(q);z[i],z[j]=z[j],z[i];z=tuple(z)
    if z in index:K[row][index[z]]+=2
   for v in set(range(N))-set(q):
    z=list(q);z[i]=v;z=tuple(z)
    if z in index:K[row][index[z]]+=2
  K[row][row]=N*N-sum(K[row])
 return states,K

def packets(c,q):
 T=bases(c,q);rows=[];ds=[]
 # Whole Cartesian words, with histogram equality and fixed/protected constraints.
 for s,b in zip(c['S'],T):
  hist=Counter(s);alphabet=sorted(hist);out=[]
  for word in it.product(alphabet,repeat=len(s)):
   if Counter(word)!=hist or any(a==v for a,v in zip(word,word[1:])):continue
   if any(a is not None and a!=v for a,v in zip(b,word)):continue
   out.append(word)
  left=hist-Counter(v for v in b if v is not None);ds.append(factorial(sum(left.values()))//__import__('math').prod(factorial(n) for n in left.values()));rows.append(out)
 return set(it.product(*rows)),[len(x) for x in rows],ds
