#!/usr/bin/env python3
"""Independent second 155 calculation on all O3 ciphertexts before resampling."""
import collections,datetime,json,math
from fractions import Fraction as F
from pathlib import Path
R=Path(__file__).resolve().parent
source=Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl')
saved={(r['cohort'],r['trial']):r['values'] for r in map(json.loads,(R/'generated/scalars.jsonl').open()) if r['cohort']=='124_O3'}
errors=[];n=0
for p in map(json.loads,source.open()):
 if p['id']!='O3' or p['stage']!='confirm':continue
 c=[0]*4;o=[0]*4
 for j in range(9):
  for i in range(j):
   a,b=p['S'][i],p['S'][j];lim=min(len(a),len(b));d=next((t for t in range(lim) if a[t]!=b[t]),lim)
   if not 0<d<lim:continue
   for k in range(1,min(33,lim-d)):
    z=0 if k<=4 else 1 if k<=8 else 2 if k<=16 else 3
    o[z]+=1;c[z]+=int(a[d+k]==b[d+k])
 total=sum(c);v=[None]*4
 if total and all(o):
  v[0]=F(c[0],total);v[1]=F(c[3],total);x=[2.5,6.5,12.5,24.5];y=[math.log((c[i]+.5)/o[i]) for i in range(4)];sw=sum(o);xm=math.fsum(o[i]*x[i] for i in range(4))/sw;ym=math.fsum(o[i]*y[i] for i in range(4))/sw
  v[2]=math.fsum(o[i]*(x[i]-xm)*(y[i]-ym) for i in range(4))/math.fsum(o[i]*(x[i]-xm)**2 for i in range(4))
  if sum(c[1:]) and sum(c[1:3]):
   early=F(c[0]*sum(o[1:]),o[0]*sum(c[1:]));flat=F(c[3]*sum(o[1:3]),o[3]*sum(c[1:3]));v[3]=early/flat if flat else math.inf if early else None
 a=saved['124_O3',p['trial']]['marginals']
 for i,x in enumerate(v):
  old=a[i]
  if x is None:equal=old is None
  elif i==2:equal=x==old
  elif x==math.inf:equal=old in ('inf','Infinity')
  else:equal=F(old)==x
  if not equal:errors.append([p['trial'],i,str(x),old])
 n+=1
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packets':n,'marginal_cells':4*n,'discrepancies':errors,'all_match':n==256 and not errors}
(R/'O3_MARGINAL_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
