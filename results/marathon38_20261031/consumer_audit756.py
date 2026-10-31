import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import finalize756 as F
from finalize756 import *
clock('final_consumer_audit_before',True);fixture=G/'late_family_fixture';fixture.mkdir(exist_ok=True)
for name in('CONTROL_LEDGER.json','CONTROL_STATE_SEAL.json','REPAIRS.json'):shutil.copyfile(P/name,fixture/name)
late=load(P/'CATALOG.json');late['laws'][0]['scoreboard_family']='Heavy';save('CATALOG.json',late,fixture);oldP=F.P;F.P=fixture
try:F.state();caught=False
except AssertionError:caught=True
finally:F.P=oldP
assert caught;x=load(P/'FAULTY_CONSUMERS.json');x['faults']['family_assigned_after_main']=caught;x['family_consumer']='Production sealed-state reader runs against copied serialized ledger/seal/repairs and mutated fixture catalog; rejects changed family, originals untouched.';save('FAULTY_CONSUMERS.json',x)
# Literal three-repair injected state must beat every scientific branch.
s=state();s['repairs']['wrong_value_logic']=['fixture1','fixture2','fixture3'];d=dict(null_count=0,vs_null=0,vs_K0=0,vs_R_6_3=0,S2=66,E8=.227,bin1=4,bin2=11,T_inside=True,Omega_status='IN');assert decision(s,d)=='FAILED_CONTROL'
# Empty-menu production path runs through the actual measurement adapter and renderer.
rows=list(stream(G/'menu/rows.jsonl'));expected=load(G/'menu/expected.json');s=state();s['cohort']='menu';z=finalizer(rows,None,s,expected);assert z['label']=='NO_ELIGIBLE_ARM'and render(z).startswith('NO_ELIGIBLE_ARM\n')
save('FINAL_CONTROL_AUDIT.json',dict(status='PASS',real_late_family_tamper_rejected=True,sealed_repair_budget_injection='FAILED_CONTROL',whole_measurement_rows=len(rows),empty_menu_production_label=z['label'],renderer_sha256=objsha(render(z)),fixture_defaults_used=False,state_source='sealed CONTROL_LEDGER and REPAIRS',stage4_to6='NOT_APPLICABLE_EMPTY_MENU',new_cohorts=0))
clock('final_consumer_audit_checkpoint',True)
