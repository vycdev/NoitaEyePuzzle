print('786_CLOSURE_STATUS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v3context786 import *

def run():
 clock('delivery_closure_status_before',delivery=True);out={}
 for stage in ['pilot','main','report']:
  groups=collections.defaultdict(list)
  for r in rows(G/stage/'rows.jsonl'):groups[r['id']].append(r)
  out[stage]={a:dict(n=len(v),status=dict(collections.Counter(r['closure_status'] for r in v)),largest_reported_raw_closure_count=max(r['closures'] for r in v)) for a,v in groups.items()}
 save('RAW_CLOSURE_STATUS.json',dict(status='LATE_DESCRIPTIVE',weight=0,cells=out,qualification='The unchanged inherited raw-cycle routine can report AT_LEAST rather than an exact count. Raw-closure quantiles and means are summaries of its censored reported values. Merged closures use the separate untruncated exact counter. No label reads this descriptive audit.'))
 checkpoint('delivery_closure_status',status='DONE')
if __name__=='__main__':run()
