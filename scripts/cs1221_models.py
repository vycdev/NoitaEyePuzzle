"""Owned puzzle atlas functions from frozen Git bytes, never active lane files."""
from cs1221_common import *
defs(G/'cache/m108_1216_models.py',{'boundaries','local','rotate7','atlas','pattern'},globals())
defs(ROOT/'scripts/ic1219_models.py',{'context','advance','chart','physical','encode','replay','draw'},globals())
_basechart=chart
@lru_cache(None)
def chart(kind,b):
 if not kind or kind=='IDENTITY':return tuple(range(83))
 return _basechart(kind,b)
def designs():
 a=read(ROOT/'results/isocopy_1219_20261109/ISOCOPY1219.json')['hosts'];b=[d|dict(chart='IDENTITY') for d in read(ROOT/'results/atlascarry_1217_20261109/HYBRIDS1217.json')['hosts'] if d['name'] in ('CARRY_BUTTERFLY','CARRY_SWAP')]
 return [d|dict(order=j,skeleton='S2c') for j,d in enumerate(a+b)]
# Scalar replay for all charts, independently tracking previous source letters.
def replay(d,k,sigma,pt):
 out=[]
 for b,row in enumerate(pt):
  prev=prev2=0;origin=0;rr=[]
  for t,a in enumerate(row):
   if t in (0,28,36,ALIGN[b]):prev=prev2=0;origin=t
   q=prev%3 if d['law']=='CARRY' else (prev+2*prev2+(prev*prev2 if d['law']=='BILINEAR9' else prev2*prev2))%3
   slot=3*a+q if d['index']%2==0 else a+27*q;z=atlas(d['index'],k,t-origin)[slot]
   if t>=ALIGN[b]:z=chart(d.get('chart','IDENTITY'),b)[z]
   rr.append(sigma[z]);prev2,prev=prev%3,a if d['law']=='CARRY' else a%3
  out.append(rr)
 return out
