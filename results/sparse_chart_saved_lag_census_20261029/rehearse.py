from counters import direct,scan,packet,summary
from itertools import product
from fractions import Fraction
import json
n=0
for length in range(1,13):
 for bits in product(range(2),repeat=length):
  a=[0]+[0]*length;b=[0]+[1-x for x in bits]
  d,x=direct(a,b);dd,y,r=scan(a,b);assert (d,x)==(dd,y)
  for l,h in r: assert all(x[k-1]==1 for k in range(l,h+1)) and (l==1 or x[l-2]!=1) and (h==64 or x[h]!=1)
  n+=1
for length in (13,17):
 a=[0,0]+[0]*64;b=[0,1]+[0]*length+[1]*(64-length)
 d,x,r=scan(a,b);assert r==[[1,length]]
 b[2+length//2]=1; assert max(h-l+1 for l,h in scan(a,b)[2])<length
# Includes trailing lag64 run and no-prefix / no-mismatch / empty opportunities.
a=[0,0]+[1]*63+[0];b=[0,1]+[0]*64
assert scan(a,b)[2]==[[64,64]]
assert all(v is None for v in direct([0],[1])[1])
assert all(v is None for v in direct([0],[0])[1])
q=packet([[0,0],[0,1]]);z=summary(q);assert z['S2']==0 and z['E8'] is None and z['RF'] is None
print(json.dumps({'binary_masks':n,'lag64':True,'planted13_17':True,'zero_undefined':True}))
# Exercise production record, validation, table and intervals on 336 full-shaped rows.
import random,copy
from pipeline import record,validate,tables,interval
rng=random.Random(296000000)
inputs=[]
for stage,groups,arms in [('development',8,['TB3','K1W4','K1W8','K1W12','K2W4','K2W8','K2W12','K4W4','K4W8','K4W12','TB8','SP0']),('screen',16,['TB3','K1W8','K2W8']),('calibration',32,['TB3','K1W8','K2W8']),('pilot',32,['TB3','K1W8','K2W8'])]:
 for g in range(groups):
  for arm in arms:
   lengths=[98,102,117,101,136,123,118,119,113]
   messages=[[0]+[rng.randrange(4) for _ in range(n-1)] for n in lengths]
   inputs.append(({'stage':stage,'trial':g,'arm':arm,'language':['en','fi'][g%2]},messages))
records=[record(*x) for x in inputs];assert len(records)==336 and validate(records,inputs)==336
T=tables(records);assert len(T)==42 and interval(0,4)[0]==0 and interval(4,4)[1]==1
for mode in ('missing','duplicate','truncated','lag','denominator','run','stage','semantic_rehash'):
 broken=copy.deepcopy(records)
 if mode=='missing':broken.pop()
 elif mode=='duplicate':broken[0]=copy.deepcopy(broken[1])
 elif mode=='truncated':broken[0]['sufficient']['counts'].pop()
 elif mode in ('lag','semantic_rehash'):broken[0]['sufficient']['counts'][0]+=1
 elif mode=='denominator':broken[0]['sufficient']['opportunities'][0]+=1
 elif mode=='run':broken[0]['sufficient']['runs']['13']=1
 elif mode=='stage':broken[0]['identity']['stage']='pilot'
 try:validate(broken,inputs)
 except (AssertionError,IndexError,KeyError):pass
 else:raise AssertionError(mode)
print(json.dumps({'full_shaped_rows':len(records),'tables':len(T),'corruptions_rejected':8,'event_interval_boundaries':True}))
