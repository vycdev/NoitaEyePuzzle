"""Descriptive only: join historical rows to their saved realized geometry."""
from common870 import *
import sys
sys.path.insert(0,'/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages')
from scipy.stats import beta
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def run():
 checkpoint('dose_before'); groups=defaultdict(list); old=ROOT/'results/k0_lawful_support_parity_20261102/generated/main'
 for slot in [0,1]:
  geo={g['trial']:g for g in map(json.loads,(old/f'part{slot}/geometry.jsonl').open())}
  for r in map(json.loads,(old/f'part{slot}/rows.jsonl').open()):
   if r['id'] not in ['K0P_F1L','K0P_FSL']:continue
   g=geo[r['trial']]
   for factor,value in [('WF',g['WF']),('span',g['canonical_order_circular_span']),('cycles',len(g['cycle_spans']))]:
    groups[r['id'],factor,value].append(r)
 out=[]
 for (cell,factor,value),rr in sorted(groups.items()):
  out.append(dict(cell=cell,factor=factor,value=value,n=len(rr),**{e:dict(k=sum(r[e] for r in rr),exact95=interval(sum(r[e] for r in rr),len(rr))) for e in ['LATE5','CMm5']}))
 write(D/'DOSE.json',dict(descriptive=True,gates_nothing=True,selects_nothing=True,rows=out));checkpoint('dose_complete',strata=len(out),historical_keys=4096)
if __name__=='__main__':run()
