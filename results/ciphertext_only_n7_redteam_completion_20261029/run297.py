"""Frozen single-worker pilot and conditional main; no timed search retries."""
import json,time,traceback
from pipeline290 import *

def report(stage,plants,nulls,replay=True):
 rows=read('generated/'+stage+'_ROWS.json')['rows']; summary=clean_finalize(stage,plants,nulls)
 if replay: replay_inputs(plants,nulls,stage)
 info={'summary':summary,'plants':[{k:r[k] for k in ('tag','success','accuracy','distance','full_classes','positive_classes','discovered_classes','all_class_support_equal','positive_support_equal','tv','miss_label','seconds','enumerator_seconds','exact_comparison','source_log_error')} for r in rows if r['tag'] in plants], 'nulls':[{k:r[k] for k in ('tag','accepted','no_key','census','seconds','oracle_seconds')} for r in rows if r['tag'] in nulls]}
 save(stage+'_REPORT.json',info);return info

def clean(stage,plants,nulls):
 subprocess.run([sys.executable,'-B',str(ROOT/'clean297.py'),stage,','.join(map(str,plants)),','.join(map(str,nulls))],check=True,timeout=600)

def run():
 clock('freeze_before')
 assert read('FULL_REHEARSAL.json')['status']=='PASS' and read('BARRIER297.json')['status']=='PASS' and read('REPORT_CONTROL.json')['status']=='PASS'
 files=['check290.py','mass290.py','pipeline290.py','common.py','solver270.py','search270.cpp','oracle_197.cpp','run297.py','clean297.py','barrier297.py','full_rehearsal290.py']
 save('FREEZE297.json',{'files':{x:hashfile(ROOT/x) for x in files},'protocol':'270 unchanged N7 A3 m1 params(7) scale4 common reset TC sampler; 60 native seconds and 180 whole seconds; one attempt; null retains first 7 and draws remaining labels uniformly excluding predecessor','seeds':{'namespace':297000000,'pilot_plants':[297100000],'pilot_nulls':[297110000],'pilot_solver':[297120000,297120001],'plants':list(range(297200000,297200004)),'nulls':list(range(297300000,297300004)),'solver':list(range(297600000,297600008))},'success':'at least 98% (distance <=9 of 468) under one global alignment with legal two-witness exact named-ciphertext replay; pilot null unaccepted and exhaustive zero; main >=3/4 and four unaccepted zero-key nulls; all audit checks pass','conventions':'Fraction TC prior and source, zero-source classes retained, exact normalized posterior, radius9 legal-center ball, TV half L1, tie lexicographic; shared exhaustive enumerator and pinned source; positive class alternate vector tolerance 1e-9','withholding':'all outputs sealed before evaluation; not permission-isolated','forecast':'8 searches and grading at twice pilot pair elapsed plus 1200s reserve','checkpoint':clock('freeze_complete')})
 p=[297100000];n=[297110000];start=time.monotonic()
 s=stage_run('PILOT297',p,n,[297120000,297120001]); report('PILOT297',p,n); clean('PILOT297',p,n)
 elapsed=time.monotonic()-start;remaining=clock('pilot_report_complete')['remaining_seconds'];forecast=8*elapsed+1200
 save('PILOT_DECISION.json',{'status':s['status'],'pair_seconds':elapsed,'forecast_seconds':forecast,'remaining_seconds':remaining,'main_authorized':s['status']=='PASS' and forecast<remaining,'checkpoint':clock('pilot_decision')})
 if s['status']!='PASS' or forecast>=remaining:return
 p=list(range(297200000,297200004));n=list(range(297300000,297300004))
 stage_run('MAIN297',p,n,list(range(297600000,297600008)));report('MAIN297',p,n);clean('MAIN297',p,n);clock('main_report_complete')
if __name__=='__main__':
 try: run()
 except Exception as exc:
  save('FAILED_STAGE297.json',{'error':repr(exc),'traceback':traceback.format_exc(),'checkpoint':clock('stage_failure')});raise
