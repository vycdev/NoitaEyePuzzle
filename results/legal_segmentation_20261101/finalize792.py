print('792_FINALIZE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from study792 import *
clock('final_manifest_before',delivery=True)
watch=[]
for tag in ['interrupt_demo','pilot','enumeration','native','validation','delivery']:
 p=G/(tag+'_0.watch.json');r=read(p);assert r['collected']and not r['startup_stall']and not r['cpu_error']and not r['capped']and r['status']==0;watch.append(dict(tag=tag,**r))
assert watch[0]['forwarded_signal']==15
for v in read(D/'INPUT_PINS.json'):
 blob=(ROOT/v['path']).read_bytes();assert len(blob)==v['bytes']and hashlib.sha256(blob).hexdigest()==v['sha256']
assert hashlib.sha256((D/'study792.py').read_bytes()).hexdigest()==read(D/'SEAL.json')['code_sha256']
save(D/'WATCH_SUMMARY.json',dict(collected=True,numerical_relaunches=0,startup_stalls=0,completed=watch,setup_failures_preserved=[str(p.relative_to(ROOT))for p in sorted(G.glob('demo_initial*'))]+[str(p.relative_to(ROOT))for p in sorted(G.glob('interrupt_demo_ok*'))]))
def entry(p):return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
# Current/future manifest and budget watchdog logs are live administrative files.
files=[p for p in sorted(G.rglob('*'))if p.is_file()and not(p.name.startswith('finalize_')or p.name.startswith('budget_'))]
save(D/'GENERATED_MANIFEST.json',dict(files=[entry(p)for p in files],scope='Owned ignored bulk only; excludes live administrative finalize_* and budget_* watchdog receipts. Completed scientific and setup watcher files are included.'))
clock('delivery_checkpoint',delivery=True,first_match='CONTROL_ORDER_MISSED',historical_hashes_unchanged=14,scientific_code_seal_unchanged=True)
paths=[p for p in D.iterdir()if p.is_file()and p.name not in ['ARTIFACT_MANIFEST.json']]+[ROOT/'notes/LEGAL_SEGMENTATION_20261101.md',ROOT/'notes/pending/step792_IDEAS_ROWS.md']
save(D/'ARTIFACT_MANIFEST.json',dict(files=[entry(p)for p in sorted(paths)],self_excluded=True,clock_frozen_at_delivery_checkpoint=True))
# Verify all declared hashes, after creating manifests; no later clock writes.
for manifest in ['GENERATED_MANIFEST.json','ARTIFACT_MANIFEST.json']:
 for r in read(D/manifest)['files']:
  p=ROOT/r['path'];assert p.stat().st_size==r['bytes']and hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
print('792_FINAL_MANIFESTS_VERIFIED',flush=True)
