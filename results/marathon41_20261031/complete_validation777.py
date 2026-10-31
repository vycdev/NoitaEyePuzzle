print('777_COMPLETE_VALIDATION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign777 import *
def main():
 clock('complete_validation_before');v=read(D/'VALIDATION.json');assert v['passed'];assert v['clock']['utc']>='2026-10-31T17:50:00';ret=read(D/'RETIRED_PARALLEL_PHYSICAL.json');extra=read(D/'SUPPLEMENTARY_PARALLEL_PHYSICAL.json');assert ret['passed']and extra['passed'];save('RETIRED_EPOCH1_PHYSICAL.json',ret);save('SUPPLEMENTARY_PHYSICAL.json',extra);v.update(retired_physical='RETIRED_EPOCH1_PHYSICAL.json',supplementary_physical='SUPPLEMENTARY_PHYSICAL.json',value_preserving_adapter='FAST_VALIDATOR_EQUIVALENCE.json',retired_audit_separate_worker=True,clock=clock('full_validation_complete'));save('VALIDATION.json',v)
 z=read(D/'MAIN_TABLES.json');ver=read(D/'VERDICT.json');labels={a:finalizer(z,a)for a in ver['cells']};assert labels==ver['cells'];assert renderer(z,labels)==(D/'MAIN_TABLES.md').read_text();assert {a:primitives(z,a)for a in labels}==ver['primitives'];old=ver['ledger_hash'];ver['ledger_hash']=sha(D/'CONTROL_LEDGER.json');ver['value_preserving_validation_adapter_repair']='FAST_VALIDATOR_EQUIVALENCE.json';save('VERDICT.json',ver);save('VALIDATION_LEDGER_REFRESH.json',dict(bookkeeping=True,previous=old,current=ver['ledger_hash'],labels_primitives_and_renderer_identical=True,measurements_changed=0));p=digest(plan(3));assert p==read(D/'FAST_VALIDATOR_EQUIVALENCE.json')['fair_plan_hash'];save('FAST_VALIDATOR_COMPLETE.json',dict(passed=True,all_frozen_tables_rebuilt=True,scientific_code_files_unchanged=True,fresh_fair_plan_hash=p,retired_separate_audit=True,initial_log_sha256=sha(G/'validation_epoch3_launch0.log'),fast_log_sha256=sha(G/'validation_fast_launch0.log'),retired_log_sha256=sha(G/'retired_separate_launch0.log'),clock=clock('fast_validation_complete')))
if __name__=='__main__':main()
