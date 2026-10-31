print('769_FINISH_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base769 import *
clock('delivery_final_audit',delivery=True);cs=list(rows(D/'CLOCK.jsonl'));find=lambda name:next(x for x in cs if x['stage']==name)
parts=[('stage0',0,find('stage0_complete')['awake_seconds'],15),('stage1 including uncapped supplement',find('stage1_start')['awake_seconds'],find('stage1_uncapped_complete')['awake_seconds'],25),('stage2 including writing interval',find('stage1_uncapped_complete')['awake_seconds'],find('stage2_complete')['awake_seconds'],20),('stage3 including writing interval',find('stage2_complete')['awake_seconds'],find('stage3_complete')['awake_seconds'],15),('validation including late independent rebuild',find('validation_start')['awake_seconds'],find('validation_all_verdict_rebuild_complete')['awake_seconds'],20)]
save('STAGE_BUDGET_AUDIT.json',dict(start_utc=START.isoformat(),hard_cap_seconds=14400,delivery_reserve_seconds=1500,UTC_charged_as_awake=True,stages=[dict(name=n,start_seconds=a,end_seconds=b,charged_seconds=b-a,cap_minutes=m,within_cap=b-a<=m*60)for n,a,b,m in parts],stage4_5_6='NOT_RUN_EXPLICIT_NO_ELIGIBLE_STOP',no_time_cut_cohort=True,late_descriptive=['finalownerassertions','cutcompanions','signaturequalification'],stage6_wait_not_activated=True))
assert all(b-a<=m*60 for _,a,b,m in parts)
# Frozen scientific law/catalogue pins and historical inputs are still identical.
f=read(D/'STAGE2_FREEZE.json');assert sha(D/'CATALOG.json')==f['catalog_sha256'];assert sha(D/'PROTOCOL.json')==f['protocol_sha256']
for n,h in f['code'].items():assert sha(D/n)==h,n
for n,h in read(D/'PINS.json')['files'].items():assert sha(ROOT/n)==h,n
s=state();assert s['instrument']=='NOT_APPLICABLE'and s['eligible']is False;assert sha(D/'REPAIRS.json')==s['repairs_sha256'];assert read(D/'VERDICT.json')['cells']['NO_ARM']['label']=='NO_ELIGIBLE_ARM';assert read(D/'ALL_VERDICT_EMPTY_REBUILD.json')['all_canonical_equal'];assert read(D/'OWNER_COUNTS_CHECK.json')['all_confirmed']
save('FINAL_CONTROL_AUDIT.json',dict(status='PASS',frozen_laws_unchanged=True,all_historical_pins_unchanged=True,repair_state_authenticated=True,instrument='NOT_APPLICABLE_NOT_A_MEASURED_PASS',no_menu=True,verdict='NO_ELIGIBLE_ARM',all_verdict_empty_rebuild=True,STARTUP_STALL=0))
