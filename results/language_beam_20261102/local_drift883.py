"""Protocol's paired postdecision margin curve; descriptive, never a gate input."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common883 import *
import csv,collections,statistics
clock('local_drift_before');rows=read(D/'PILOT.json')['rows'];knots=[];summary=[]
for r in rows:
 name=r['id'];k=r['k'];tr=read(G/'traces'/f'{name}_k{k}_annotated.json');c=read(G/'curves'/f'{name}_k{k}.json');sums=collections.defaultdict(float);costs=collections.defaultdict(float);counts=collections.Counter()
 for sample in c['samples']:
  if sample['no_matching_completion']:continue
  detail=read(G/'wrong'/f'{name}_k{k}_s{sample["sample"]}.json');i=sample['decision'];start=sample['start'];future=tr['decisions'][i:];at=0;cost=0.
  for lag in range(1,len(detail['positions'])+1):
   while at<len(future) and future[at]['events']<=start+lag:
    cost+=math.log2(len(future[at]['values']));at+=1
   sums[lag]+=detail['margin'][start+lag-1];costs[lag]+=cost;counts[lag]+=1
 curve=[dict(lag=lag,live_samples=counts[lag],margin_bits=sums[lag]/counts[lag],branch_bits=costs[lag]/counts[lag],net_bits=(sums[lag]-costs[lag])/counts[lag]) for lag in sorted(counts)]
 write(G/'local_curves'/f'{name}_k{k}.json',dict(curve=curve,scope='Paired cumulative log2margin and true-path local PI branch cost starting at the sampled decision; conditional on a full legal completion and surviving to lag. No imputation after legality death.'))
 for lag in (1,8,16,32,64,128,200):
  q=next((x for x in curve if x['lag']==lag),dict(lag=lag,live_samples=0,margin_bits=None,branch_bits=None,net_bits=None));knots.append(dict(id=name,kind=r['kind'],language=r['language'],k=k,**q))
 summary.append(dict(id=name,k=k,stays_positive=bool(curve and all(x['net_bits']>0 for x in curve)),last_supported_lag=curve[-1]['lag'] if curve else None))
with (D/'LOCAL_DRIFT_KNOTS.csv').open('w') as f:
 writer=csv.DictWriter(f,fieldnames=list(knots[0]));writer.writeheader();writer.writerows(knots)
write(D/'LOCAL_DRIFT.json',dict(rows=summary,postpilot_arithmetic=True,gate_unchanged=True,stays_positive_by_k={str(k):sum(x['k']==k and x['stays_positive'] for x in summary) for k in (8,12,16,27)}))
checkpoint('local_drift_complete')
