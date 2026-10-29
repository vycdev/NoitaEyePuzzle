"""Independent inverse-location emission, decoding and action replay."""
from common import *
def inverse(p):
 q=[0]*len(p)
 for i,v in enumerate(p):q[v]=i
 return q
def codec(k,seq,decode):
 n=len(k['deck']);R=k['read'];A=len(R);loc=inverse(k['deck']);U=[inverse(u) for u in k['actions']];spare=min(set(range(n))-set(R));last=-1;h=[0]*k.get('H',0);out=[];guards=0
 latin=k['id'].startswith('LF')
 for v in seq:
  sites=R[:] if not latin else [R[(sum(x*c for x,c in zip(h,k['coeff']))-a)%A] for a in range(A)]
  P=loc[:]
  if last>=0 and loc[last] in sites:
   other=loc.index(spare);P[last],P[other]=spare,loc[last];guards+=1
  a=sites.index(P[v]) if decode else v;c=v if decode else P.index(sites[a]);assert c!=last
  out.append(a if decode else c);last=c;loc=[U[a][p] for p in loc]
  if latin:h=h[1:]+[a]
 return out,guards
def verify(q):
 k=q['key'];n=len(k['deck']);assert sorted(k['deck'])==list(range(n));assert all(sorted(u)==list(range(n)) for u in k['actions']);chars=0
 for pt,ct,z in zip(q['pt'],q['S'],q['trace']):
  p,g=codec(k,ct,True);c,g2=codec(k,pt,False);assert p==pt and c==ct and g==g2==z['guards'];chars+=len(pt)
 return chars
