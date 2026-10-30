#!/Users/vycdev/eyeloop/venv/bin/python
"""Two independent exact endpoint reducers; input windows use c1 exclusive ends."""
from fractions import Fraction as F
import math
L=(98,102,117,101,136,123,118,119,113)
def validate(h):
 seen=set()
 for w in h:
  i,j=w['i'],w['j']; a,b=w['start'],w['end']; c,d=w['other_start'],w['other_end']; n=w['length']
  if not (0<=i<j<len(L) and 0<=a<b<=L[i] and 0<=c<d<=L[j] and b-a==d-c==n): raise ValueError('malformed window')
  key=(i,j,a,b,c,d)
  if key in seen: raise ValueError('duplicate window')
  seen.add(key)
def stream(h):
 validate(h)
 n=0; s=0; q=0; ns=F(0); nq=F(0)
 for w in h:
  for idx,x in ((w['i'],w['start']),(w['j'],w['other_start'])):
   z=F(x,L[idx]-1); n+=1;s+=x;q+=x*x;ns+=z;nq+=z*z
 if not n:return None
 return (F(s,n),F(n*q-s*s,n*n),ns/n,nq/n-(ns/n)**2)
def literal(h):
 validate(h)
 x=[v for w in h for v in (w['start'],w['other_start'])]
 y=[F(w[key],L[w[body]]-1) for w in h for key,body in (('start','i'),('other_start','j'))]
 if not x:return None
 def calc(v):
  m=sum(v,F(0))/len(v);return m,sum(((t-m)**2 for t in v),F(0))/len(v)
 return (*calc(x),*calc(y))
def corner(r):
 floors={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
 joint=all(r[k]>=v and not(k=='closures' and r['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and r['triangle_failures']) for k,v in floors.items())
 lag=r['lag_counts'];opp=r['opportunities'];s2=sum(lag[:32]);return bool(joint and 45<=s2<=95 and sum(lag[:4])*144<=6*sum(opp[:4]) and sum(lag[4:8])*144>=8*sum(opp[4:8]))
def as_json(x):return None if x is None else [[v.numerator,v.denominator] for v in x]
