"""Independent integer return and full-suffix audit for synthetic packets."""
from collections import Counter
from fractions import Fraction
import math
from itertools import combinations

def measure(packet):
 hits=[0]*64;opp=[0]*64;hist=Counter();full=Counter();eligible=templates=0
 for a,b in combinations(packet,2):
  end=min(len(a),len(b));d=0
  while d<end and a[d]==b[d]:d+=1
  if not 0<d<end:continue
  bits=[a[t]==b[t] for t in range(d+1,end)]
  for i,v in enumerate(bits[:64]):opp[i]+=1;hits[i]+=int(v)
  for seq,c in ((bits[:64],hist),(bits,full)):
   n=0
   for v in seq+[False]:
    if v:n+=1
    elif n:c[n]+=1;n=0
  if d==24 and end>=49:
   eligible+=1;templates+=int(all((a[t]==b[t]) == (28<=t<32 or 36<=t<49) for t in range(24,49)))
 total=sum(hits[:32]);early=sum(hits[:8]);allhits=sum(hits)
 bins=[sum(hits[i:j]) for i,j in ((0,4),(4,8),(8,16),(16,32),(32,64))]
 os=[sum(opp[i:j]) for i,j in ((0,4),(4,8),(8,16),(16,32),(32,64))]
 marg=[None]*4
 if total and all(os[:4]):
  xs=[2.5,6.5,12.5,24.5];ys=[math.log((v+.5)/w) for v,w in zip(bins[:4],os[:4])];W=sum(os[:4]);xm=sum(x*w for x,w in zip(xs,os))/W;ym=sum(y*w for y,w in zip(ys,os))/W
  slope=sum(w*(x-xm)*(y-ym) for x,y,w in zip(xs,ys,os))/sum(w*(x-xm)**2 for x,w in zip(xs,os))
  plateau=sum(bins[1:4])/sum(os[1:4]);near=sum(bins[1:3])/sum(os[1:3]);flat=(bins[3]/os[3])/near if near else None;er=(bins[0]/os[0])/plateau if plateau else None
  ratio=er/flat if er is not None and flat else ('+inf' if er and flat==0 else None)
  marg=[bins[0]/total,bins[3]/total,slope,ratio]
 return {'hits':hits,'opportunities':opp,'S2':total,'E8':[early,total] if total else None,'histogram':dict(sorted(hist.items())),'full_histogram':dict(sorted(full.items())),'d24_opportunities':eligible,'d24_masks':templates,'marginals155':marg,'Lmax':max(hist,default=0),'N4':sum(v for k,v in hist.items() if k>=4),'N8':sum(v for k,v in hist.items() if k>=8),'RF':sum(k*v for k,v in hist.items() if k>=2)/allhits if allhits else None}


def test():
 def packet(bits):return [[0,1]+[1]*len(bits),[0,2]+[1 if b else 2 for b in bits]]
 a=measure(packet([0]*64));assert a['E8'] is None and not a['histogram']
 for lag in (1,8,32,64):
  v=[0]*64;v[lag-1]=1;x=measure(packet(v));assert x['hits'][lag-1]==1 and sum(x['hits'])==1
 for n in (2,13,17):
  x=measure(packet([1]*n));assert x['histogram']=={n:1}
 a=[0]*49;b=[0]*24+[1]*4+[0]*4+[1]*4+[0]*13
 x=measure([a,b]);assert x['d24_opportunities']==x['d24_masks']==1
 x=measure([a,b[:48]]);assert x['d24_opportunities']==0
 x=measure([a,a]);assert x['E8'] is None
 bits=[0]*64;bits[0]=bits[8]=1;x=measure(packet(bits));assert Fraction(*x['E8'])==Fraction(1,2)
 bits=[0]*70+[1]*13;x=measure(packet(bits));assert not x['histogram'] and x['full_histogram']=={13:1}
 return {'zero_return':True,'lags':[1,8,32,64],'lengths':[2,13,17],'d24_mask_and_censoring':True,'no_divergence':True,'rational_tie':True,'full_suffix_censoring':True}
if __name__=='__main__':
 import json;print(json.dumps(test()))
