print('776_DECISION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common776 import *
def decide(ledger,summary):
 assert set(['failed_control','main','repairs'])<=ledger.keys()
 r=ledger['repairs'];bad=ledger['failed_control']or len(r['logic'])>2 or len(r['post_no_value'])>4 or len(r['formatting'])>3
 if bad:return 'FAILED_CONTROL'
 for m in PRIMARY:
  for i in ['MASK1','MASK2']:
   q=summary.get(m,{}).get(i)
   if not q or q['keys']<2048 or q['rate']is None:return 'INCOMPLETE'
 lr=summary['LR'];lo,hi=lr['joint']['bounds'];hi=math.inf if hi is None else hi;hit=min(summary['R_6_3'][i]['hits']for i in ['MASK1','MASK2'])
 if lo<100<hi and hit<10:return 'UNRESOLVED'
 if hi<=.1 and all((lr[i]['bounds'][1] is not None and lr[i]['bounds'][1]<=1/3) for i in ['MASK1','MASK2']):return 'SIGNATURE_K0'
 if lo>=100 and all(lr[i]['bounds'][0]>=3 for i in ['MASK1','MASK2']):return 'SIGNATURE_DELAY'
 return 'SIGNATURE_WEAK'
def render(ledger,summary):
 label=decide(ledger,summary)
 return label+'\n'+canon(dict(label=label,repairs={k:len(v)for k,v in ledger['repairs'].items()},rates={m:{i:summary[m][i]['rate']for i in ['MASK1','MASK2']}for m in PRIMARY if m in summary},LR=summary.get('LR')))+'\n'
def finalizer(summary,out=P):
 ledger=state();label=decide(ledger,summary);save('FINAL_LABEL.json',dict(label=label,control_ledger_hash=sha(P/'CONTROL_LEDGER.json'),repair_counts={k:len(v)for k,v in ledger['repairs'].items()}),out);(out/'FINAL_RENDER.txt').write_text(render(ledger,summary));return label
