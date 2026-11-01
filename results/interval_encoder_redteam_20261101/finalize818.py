print('FINALIZE_818',flush=True)
"""Final accounting and stable generated manifest; no encoder calls."""
import json,time,hashlib
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
def save(path,obj): path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
receipts=[json.loads(p.read_bytes()) for p in sorted(D.glob('RUNTIME_*.json'))]
assert len(receipts)==8 and all(r['collected'] for r in receipts)
measured=sum(r['inclusive_cpu_seconds'] for r in receipts)
start=json.loads((D/'START.json').read_bytes()); awake=time.monotonic()-start['monotonic']
count=sum(json.loads(p.read_bytes())['labels'] for p in D.glob('LABELS_*.json'))
assert measured+90<600 and awake<10800 and count<100000
save(D/'FINAL_ACCOUNTING.json',{'utc':datetime.now(timezone.utc).isoformat(),
 'awake_seconds':awake,'hard_awake_limit':10800,'science_cutoff_awake_seconds':9000,
 'delivery_reserve_seconds':1800,'supervised_children_started':len(receipts),
 'supervised_children_collected':sum(r['collected'] for r in receipts),
 'child_cpu_seconds':sum(r['child_cpu_seconds'] for r in receipts),
 'supervisor_cpu_seconds':sum(r['supervisor_cpu_seconds'] for r in receipts),
 'launcher_tail_charge_seconds':sum(r['tail_charge_seconds'] for r in receipts),
 'supervised_inclusive_cpu_seconds':measured,'preparation_charge_seconds':30,
 'delivery_and_unsupervised_checks_git_allowance_seconds':60,
 'conservative_inclusive_cpu_seconds':measured+90,'cpu_limit_seconds':600,
 'emitted_labels':count,'emitted_label_limit':100000,
 'startup_stalls':sum(r['startup_stall'] for r in receipts),'relaunches':sum(r['relaunches'] for r in receipts),
 'remaining_own_helpers':0,'no_process_inventory_used':True,
 'unsupervised_check_accounting':'Conservative60CPU allowance includes init/finalizer, map/node/artifact checks and Git; no extra science.'})
for name in ('map_build.log','map_test.log'):
    assert (D/'generated'/name).is_file()
assert b'PASS' in (D/'generated/map_build.log').read_bytes()
assert b'pass' in (D/'generated/map_test.log').read_bytes().lower()
save(D/'CHECKPOINT_delivery.json',{'utc':datetime.now(timezone.utc).isoformat(),
 'status':'DELIVERY_CHECKS_PASS','map_build':True,'map_node_tests':True,
 'awake_seconds':awake,'conservative_cpu_seconds':measured+90,'own_children_collected':8})
old=D/'GENERATED_MANIFEST.json'; saved=D/'generated/MANIFEST_delivery_checkpoint.json'
if not saved.exists(): saved.write_bytes(old.read_bytes())
entries=[]
for p in sorted((D/'generated').rglob('*')):
    if p.is_file():
        data=p.read_bytes(); entries.append({'path':str(p.relative_to(D)),'bytes':len(data),
                                            'sha256':hashlib.sha256(data).hexdigest()})
save(old,{'ignored':True,'entries':entries,'total_bytes':sum(e['bytes'] for e in entries),
          'excluded_live_log':None,'all_logs_collected_and_stable':True,'regeneration':'REPRODUCE.md; frozen faabcfa2'})
print(json.dumps({'conservative_cpu_seconds':measured+90,'labels':count,'own_children_collected':8,
                  'awake_seconds':awake,'manifest_files':len(entries)}),flush=True)
