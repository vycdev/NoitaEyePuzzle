from common397 import *
from freeze_frontier397 import baseline
import csv,statistics

def main():
 clock('Stage3 before saved full-size density transfer test')
 seal=read(OUT/'FRONTIER_SEAL.json');assert pin(OUT/'FRONTIER_SEALED.json')==seal['law']
 law=read(OUT/'FRONTIER_SEALED.json');c0,cE,cR=law['coefficients']
 records=list(csv.DictReader((OUT/'GROUPS.csv').open()))
 selected=[('381','main',f'TC{k}') for k in range(4,8)]+[('386','pilot',a) for a in ['AS8','LC8','EQ8','CW8']]
 res=[];predrows=[]
 for study,stage,a in selected:
  for arm in [a,a+'_NULL']:
   xx=[x for x in records if (x['study'],x['stage'],x['arm'])==(study,stage,arm)]
   yy=[]
   for x in xx:
    if not x['delta']:continue
    L=int(x['L']);p=baseline(83,L)*(c0+cE*float(x['E8'])+cR*float(x['rho8']))
    y=dict(study=study,stage=stage,trial=int(x['trial']),arm=arm,observed=float(x['delta']),predicted=p,L=L,rho8=float(x['rho8']),E8=float(x['E8']))
    yy.append(y);predrows.append(y)
   obs=statistics.median(y['observed'] for y in yy);pred=statistics.median(y['predicted'] for y in yy);err=abs(obs/pred-1)
   res.append(dict(study=study,stage=stage,arm=arm,n=len(xx),triangles=len(yy),no_triangle=len(xx)-len(yy),median_observed=obs,median_predicted=pred,relative_error=err,hit=err<=law['tolerance_relative']))
 original=[x for x in res if not x['arm'].endswith('_NULL')];hits=sum(x['hit'] for x in original)
 save('HELDOUT.json',dict(status='PASS' if hits>=6 else 'FAIL',hits=hits,arms=8,tolerance=.15,error='abs(median_observed / median_predicted - 1)',results=res,law_seal=seal,grade='eight original arm density medians only; zeros explicitly excluded, not recovered',limitation='This test predicts density given L; it does not predict triangle existence, L, or all structure floors. Stage1 exposed saved outputs; not blind validation.'))
 with (OUT/'PREDICTIONS.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(predrows[0]),lineterminator="\n");w.writeheader();w.writerows(predrows)
 print(json.dumps(read(OUT/'HELDOUT.json'),indent=2))
 clock('Stage3 checkpoint')
if __name__=='__main__':main()
