print('776_NULL_CERTIFICATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
certs=[]
for q in load(P/'NULL_RESIDUALS.json')['rows']:
 if q['free_positions']!=1 or q['legal_completion_count']!=0:continue
 ff=q['fixed_slots'];holes=[i for i,v in enumerate(ff)if v<0];assert len(holes)==1;t=holes[0];remaining=[int(v)for v,c in q['residual_counts'].items()if c>0];assert len(remaining)==1 and sum(q['residual_counts'].values())==1;v=remaining[0];left=ff[t-1]if t else None;right=ff[t+1]if t+1<len(ff)else None;assert v in [left,right]
 certs.append(dict(trial=q['trial'],body=q['body'],free_clock=t,required_symbol=v,left_fixed=left,right_fixed=right,legal_completions=0,certificate='The histogram fixes the sole free symbol; it equals an adjacent fixed symbol and necessarily violates no-adjacent-equals.'))
save('NULL_SLOT_CERTIFICATES.json',dict(status='PASS',rows=certs,original_residual_receipt_hash=sha(P/'NULL_RESIDUALS.json')))
