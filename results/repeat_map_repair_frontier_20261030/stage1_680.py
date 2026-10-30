from study680 import *
clock('stage1_before');save('source_jobs.json',C0.balanced(680010000,512),G)
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'controls680.cjs'),str(G/'source_jobs.json'),str(G/'source_control_rows.jsonl')],check=True,env=env(),timeout=900)
save('STAGE1.json',dict(status='PASS',source=load(D/'SOURCE_CONTROLS.json')['status'],mechanism=load(D/'MECHANICAL_CONTROLS.json')['status'],law_pin=pin(D/'SOURCE_LAW.md')));clock('stage1_checkpoint')
