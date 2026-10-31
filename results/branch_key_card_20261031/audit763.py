print('AUDIT763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,ast
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
clock('delivery_audit_start',delivery=True)
cl=list(stream(P/'CLOCK.jsonl'))
def timestamp(z):return datetime.datetime.fromisoformat(z['utc']).timestamp()
def spans(a,b):
 out=[];start=None
 for z in cl:
  if z['stage']==a:start=z
  elif z['stage']==b and start is not None:out.append(dict(start=start['utc'],end=z['utc'],seconds=timestamp(z)-timestamp(start)));start=None
 return out
stage1=spans('stage1_start','stage1_complete');pilot=spans('pilot_start','pilot_complete');stage4=spans('stage4_before','stage4_complete');stage5=spans('stage5_before','stage5_checkpoint');validation=spans('validation_before','all_tables_rebuild_complete');raw=spans('raw_transfer_start','raw_transfer_complete')
main=load(P/'MAIN_TIMING.json')['seconds']if(P/'MAIN_TIMING.json').exists()else None;initial=next(z for z in cl if z['stage']=='stage0_complete');main_charge=900+(main or 0)+sum(z['seconds']for z in raw)
bud=dict(initial_stage0=dict(start=START.isoformat(),end=initial['utc'],seconds=timestamp(initial)-START.timestamp(),cap=1800),stage1=dict(passes=stage1,total_seconds=sum(z['seconds']for z in stage1),cap=1800),stage2=dict(passes=pilot,total_seconds=sum(z['seconds']for z in pilot),cap=1200),stage3=dict(final_main_seconds=main,retired_main_conservative_seconds=900,raw_transfer_seconds=sum(z['seconds']for z in raw),charged_total=main_charge,cap=3600,within_cap=main_charge<=3600,final_time_cut=(P/'MAIN_INCOMPLETE.json').exists()),stage4=dict(passes=stage4,cap=1500),stage5=dict(passes=stage5,cap=600),validation=dict(passes=validation,cap=1800),control_repair_windows=dict(logic1='REPAIR1_DECISION.json plus CLOCK.jsonl; includes overlap with retired pilot and repeated Stage1, not an additional uncharged interval',logic2='REPAIR2_DECISION.json through final07:19:19 reseal; includes control implementation and whole-rule sizing; all wall time charged to original4h cap'),stage0_scope='Initial Stage0 is11.3min. Later allowed repair windows are disclosed separately and include repeated stages; no time is removed from the overall charge.',delivery_reserve_seconds=1500,overall_awake_seconds=datetime.datetime.now(datetime.timezone.utc).timestamp()-START.timestamp(),hard_cap_seconds=14400,clock_policy='UTC-as-awake on owner-described never-sleeping Mac; no time excluded; no OS power/event-log inspection')
save('STAGE_BUDGET_AUDIT.json',bud)
for p in sorted(P.glob('*.py')):ast.parse(p.read_text(),filename=str(p))
for f,h in load(P/'PRE_COHORT_SEAL.json')['code'].items():assert sha(P/f)==h,('changed frozen code',f)
for f,h in load(P/'SHORT_SEAL.json')['code'].items():assert sha(P/f)==h,('changed short seal',f)
for f,h in load(P/'SHORT_SEAL.json')['row_sha256'].items():assert sha(G/f)==h
s=state();assert s['repairs']==load(P/'REPAIRS.json')and len(s['repairs']['logic'])<=2 and len(s['repairs']['post_no_value'])<=2 and len(s['repairs']['formatting'])<=3
for n in ('VALIDATION.json','ALL_TABLES_REBUILD.json','OWNER_COUNTS_REBUILD.json','RAW_TRANSFER_REBUILD.json'):assert load(P/n)['status']=='PASS',n
actual=load(P/'EYE_SHORT.json')['open_attempts']if(P/'EYE_SHORT.json').exists()else 0;assert actual==load(P/'STAGE5_CHECKPOINT.json')['open_attempts'];assert actual in(0,1)
save('DELIVERY_CHECKS.json',dict(status='PASS',syntax=True,frozen_pins=True,short_seal=True,required_rebuilds=True,repair_budget=True,actual_raw_Eye_opens=actual,retired_main_session_exit=130,other_processes_touched=False,raw_Eye_rereads=0,shared_ledger_edits=False,research_map_build=False,Git_and_artifact_budget='run after staging; budget763.py adds per-command Git thread/maintenance flags',clock=clock('delivery_audit_complete',delivery=True)))
