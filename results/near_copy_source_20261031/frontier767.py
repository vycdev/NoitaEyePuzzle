print('767_FRONTIER',flush=True)
import faulthandler;faulthandler.enable()
from common767 import *
def eligible(v):
 med=lambda f:statistics.median(r[f]for r in v)
 return bool(v)and 45<=med('S2')<=95 and sum(r['largest']<=5 for r in v)/len(v)>=.10 and .85*363<=med('R')<=1.15*363 and .85*111<=med('J')<=1.15*111
def ranking(v,order):
 return[-sum(r['joint']and r['gates']['S2_band']and r['largest']<=5 for r in v),-sum(r['C55']for r in v),abs(statistics.median(r['R']for r in v)-363)+abs(statistics.median(r['J']for r in v)-111),order]
def control():
 from controls767 import cohort
 v=[r for r in cohort(win=128)if r['id']=='FIXTURE__K0'];assert eligible(v)
 trials=[]
 for field,value in[('S2',44),('S2',96),('R',308),('R',418),('J',94),('J',128),('largest',6)]:
  bad=copy.deepcopy(v)
  for r in bad:r[field]=value
  assert not eligible(bad);trials.append(dict(field=field,value=value,rejected=True))
 low=copy.deepcopy(v)
 for r in low:r['joint']=False;r['C55']=False
 assert ranking(v,0)<ranking(low,0)
 same=copy.deepcopy(v)
 for r in same:r['C55']=False
 assert ranking(v,0)<ranking(same,0)
 for n,k in[(100,10),(100,9)]:
  rr=copy.deepcopy(v[:100])
  for j,r in enumerate(rr):r['largest']=5 if j<k else 6
  assert eligible(rr)==(k/n>=.10)
 save('FRONTIER_CONSUMER_CONTROL.json',dict(status='PASS',rejected=trials,inclusive_share_boundary=[.10,.09],lexicographic_floor_then_C55=True,serialized_fixture_hash=digest(v)))
