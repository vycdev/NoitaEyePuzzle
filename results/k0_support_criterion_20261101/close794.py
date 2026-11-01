print('794_CLOSE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
checkpoint('closeout_before')
assert read(D/'VALIDATION.json')['status']=='PASS'
assert read(D/'FINAL_LABEL.json')['label']=='CRITERION_PARTIAL'
seal=read(D/'FINAL_CONTROL_SEAL.json')
for name,h in seal['hashes'].items():assert sha(D/name)==h
pins=read(D/'INPUT_PINS.json')
for r in pins['constructors']+pins['historical_receipts']:assert sha(ROOT/r['path'])==r['sha256']
boot=ROOT/'results/key_selected_return_20261031/boot754.py'
old=read(ROOT/'results/arc_parity_20261101/INPUT_PINS.json')['code'][str(boot.relative_to(ROOT))]
assert sha(boot)==old['sha256']
write(D/'RUNTIME_PINS.json',dict(bootstrap=dict(path=str(boot.relative_to(ROOT)),**old),
    python='/Users/vycdev/eyeloop/venv/bin/python',python_flags=['-I','-S','-B'],
    node_flags=['--single-threaded','--v8-pool-size=1'],one_serial_numerical_worker=True,
    source_launcher_sha256=sha(D/'launch794.cpp'),
    initial_compiler_TMPDIR='not explicitly overridden; transient paths unaudited',
    later_compiler_TMPDIR=str(G/'tmp'),no_persistent_configuration_change=True))
watches=[]
for p in sorted(G.glob('*.watch.json')):
    r=read(p)
    assert r['collected'] and not r['stalled'] and not r['capped'],(p,r)
    expected=143 if p.name=='forward_child.watch.json' else 1 if p.name=='report.watch.json' else 0
    assert r['exit']==expected,(p,r,expected)
    watches.append(dict(path=str(p.relative_to(ROOT)),**r))
write(D/'WORKER_CLOSEOUT.json',dict(status='PASS',receipts=watches,
   research_helpers_collected=True,no_process_inventory_used=True,
   STARTUP_STALL=0,relaunches=0,expected_forwarding_test_exit=143,
   delivery_report_error_preserved=True,
   active_closure_wrapper='Its own receipt is checked after this process exits; it has no children.'))
paths=[]
for name in ('pilot','finite','census','controls','retained_controls','empty_validation'):
    p=G/name
    if p.exists():paths.extend(x for x in p.rglob('*') if x.is_file())
paths.append(G/'manifest_frame_candidates.json')
rows=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(set(paths))]
manifest=G/'manifest_closed.jsonl'
with manifest.open('w') as f:
    for r in rows:f.write(canonical(r)+'\n')
write(D/'GENERATED_MANIFEST.json',dict(path=str(manifest.relative_to(ROOT)),
  sha256=sha(manifest),bytes=manifest.stat().st_size,files=len(rows),
  total_bytes=sum(r['bytes'] for r in rows),regeneration='REPRODUCE.md',
  historical_bulk_copied=False,scope='Closed task-local scientific bulk and empty replays; excludes mutable heartbeat/log/watcher files and compiler binaries.'))
code=list(D.glob('*.py'))+list(D.glob('*.cjs'))+list(D.glob('*.cpp'))+[D/'PROTOCOL.json',D/'THEORY.md']
write(D/'FINAL_CODE_PINS.json',dict(files={p.name:dict(sha256=sha(p),bytes=p.stat().st_size) for p in sorted(code)}))
checkpoint('closeout_complete',generated_files=len(rows),all_research_helpers_collected=True,
           final_label='CRITERION_PARTIAL',within_awake_cap=time.time()-START<10800)
