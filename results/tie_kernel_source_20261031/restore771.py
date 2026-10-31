print('771_REPORT_RESTORATION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from campaign771 import *
def run():
 clock('report_restoration_before');assert load(P/'MAIN_STATUS.json')['status']in ['DONE','INCOMPLETE']
 remaining=STOP-time.time();save('REPORT_RESTORATION.json',dict(status='RESTORED_FROM_TIME_ONLY_SHRINK'if remaining>=900 else'NOT_RUN_TIME_LIMIT',remaining_research_seconds=remaining,validation_forecast_seconds=600,report_forecast_seconds=300,rule='Original requested report-only cells/settings/counts; restoration depends only on measured throughput and remaining time, never result values. Primary allocation and labels unchanged.'))
 if remaining<900:return
 if not(G/'report_overlap/rows.jsonl').exists():
  rr=draw('report_overlap',['OVERLAP_L36_B140'],['K0','R_6_3'],1024,0,771800000);save('REPORT_OVERLAP_TABLES.json',tables(rr,[],'report_overlap'))
 if not(G/'report_low/rows.jsonl').exists():
  rr=draw('report_low',['WHOLE_L36_B210'],['K0_LOW'],1024,0,771900000);save('REPORT_LOW_TABLES.json',tables(rr,[],'report_low'))
 save('REPORT_ONLY_STATUS.json',dict(status='DONE',restored=True,original_counts=True));s=load(P/'MAIN_STATUS.json');s['report_only']='DONE_RESTORED';save('MAIN_STATUS.json',s);clock('report_restoration_checkpoint')
