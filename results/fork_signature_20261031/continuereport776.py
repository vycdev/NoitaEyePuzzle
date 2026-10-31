print('776_REPORT_CONTINUATION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign776 import *
report=load(P/'REPORT_ONLY_TABLES.json');missing=[m for m in REPORT if report.get(m,{}).get('status')!='DONE']
if missing:
 clock('stage3_report_continuation_before',remaining_arms=missing);bb=books();save('stage3_initial_checkpoint.json',load(P/'STAGE3_CHECKPOINT.json'),G)
 for m in missing:
  # Frozen order, constructor, namespace, key count and equal CPU target; only unused scheduling slack is borrowed.
  j=REPORT.index(m);assert time.time()<STOP-1500,'validation reserve';kk=list(rows(G/(m+'_control_keys.jsonl')));begin=time.process_time()
  for q in kk[:16]:
   if m=='TWIN41':q['key']=oddkey(q['key'],q['trial'])
   n=Native(q['key'])
   for mask,menu in zip(pro['masks'],pro['menus']):n.census(bb[q['book_index']],mask,menu,776700000+j*1000+q['index'],128)
  cost=(time.process_time()-begin)/(16*128);d=max(8,int(30/(512*cost))//8*8);r=run_cell(m,512,d,806100000+j*10000000,bb,806200000+j*10000000);report[m]=dict(status='DONE',selected={i:{k:v for k,v in q.items()if k not in ['bootstrap','key_hits','heldout_indices']}for i,q in r.items()});save('REPORT_ONLY_TABLES.json',report)
 repair('bookkeeping','The provisional report-only scheduling guard left unstarted cells. Completed them in frozen order/count/namespace/CPU using unused overall stage slack before Stage4; no primary value, key, source, threshold or completed cell changed.',arms=missing)
 z=load(P/'STAGE3_CHECKPOINT.json');z['report_status']={m:q['status']for m,q in report.items()};z['clock']=clock('stage3_checkpoint');z['continuation_arms']=missing;save('STAGE3_CHECKPOINT.json',z)
