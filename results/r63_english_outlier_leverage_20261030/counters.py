"""Independent definitions for the two frozen coordinates; no producer reducers."""
import collections, math
import numpy as np
OPEN=(24,24,24,5,9,5,20,20,20)
A=83

def exclusions(seq,passages,opening=OPEN):
 cut=[set(range(min(len(s),o))) for s,o in zip(seq,opening)]
 for h in passages:
  for i,start,end in ((h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])):
   cut[i].update(range(max(0,start),min(len(seq[i]),end)))
 return cut

def ranks(v):
 order=sorted(range(len(v)),key=lambda i:v[i]);r=[0.]*len(v);k=0
 while k<len(v):
  j=k+1
  while j<len(v) and v[order[j]]==v[order[k]]:j+=1
  for t in order[k:j]:r[t]=(k+j+1)/2
  k=j
 return r

def correlation(x,y):
 a,b=ranks(x),ranks(y);m=(len(x)+1)/2
 xx=sum((u-m)**2 for u in a); yy=sum((v-m)**2 for v in b)
 return sum((u-m)*(v-m) for u,v in zip(a,b))/math.sqrt(xx*yy) if xx and yy else None

def sparse(seq,H,opening=OPEN):
 body=[collections.Counter(s[o:]) for s,o in zip(seq,opening)];n=[sum(x.values()) for x in body];N=sum(n)
 # Expand the centred dot product exactly; every unordered pair occurs twice.
 cross=sum(2*(A*sum(body[i][k]*body[j][k] for k in body[i])-n[i]*n[j]) for i in range(len(seq)) for j in range(i+1,len(seq)))
 c=cross/N if N else None
 cut=exclusions(seq,H,opening); e=collections.Counter();w=collections.Counter()
 for i,s in enumerate(seq):
  for t,v in enumerate(s):
   if t not in cut[i]: (e if i%2==0 else w)[v]+=1
 return c,correlation([e[k] for k in range(A)],[w[k] for k in range(A)])

def dense(seq,H,opening=OPEN):
 h=np.zeros((len(seq),A),dtype=np.int64);g=np.zeros_like(h)
 mask=[np.zeros(len(s),dtype=bool) for s in seq]
 for i,o in enumerate(opening):mask[i][:o]=True
 for p in H:
  mask[p['i']][p['start']:p['end']]=True
  mask[p['j']][p['other_start']:p['other_end']]=True
 for i,s in enumerate(seq):
  for t,x in enumerate(s):
   if t>=opening[i]:h[i,x]+=1
   if not mask[i][t]:g[i,x]+=1
 ns=h.sum(axis=1); N=int(ns.sum()); sums=h.sum(axis=0); numerator=A*(int(sums@sums)-int((h*h).sum()))-(int(ns.sum())**2-int(ns@ns))
 c=numerator/N if N else None
 from scipy.stats import rankdata
 ev=rankdata(g[::2].sum(axis=0));wv=rankdata(g[1::2].sum(axis=0));ev-=ev.mean();wv-=wv.mean();den=float(np.linalg.norm(ev)*np.linalg.norm(wv))
 return c,float(ev@wv/den) if den else None
