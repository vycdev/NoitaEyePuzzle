print('798_FINAL_AUDIT_ENTRY',flush=True)
from base798 import *
import re
clock('final_metadata_audit_before',delivery=True)
manifest=read(D/'EXECUTABLE_MANIFEST.json')
for n,h in manifest['files'].items():assert sha(D/n)==h,n
assert sha(ROOT/'results/key_selected_return_20261031/boot754.py')==manifest['unchanged754']
bulk=read(D/'GENERATED_MANIFEST.json')
for pin in bulk['files']:
 p=D/pin['path'];assert p.stat().st_size==pin['bytes'] and sha(p)==pin['sha256'],pin['path']
for p in G.rglob('*.watch.json'):
 r=read(p);assert r['collected'] and not r['startup_stall'] and not r['cpu_error'] and not r['capped'],str(p)
for p in [ROOT/'notes/JOINT_SOURCE_CENSUS_20261101.md',ROOT/'notes/pending/step798_IDEAS_ROWS.md',D/'REPRODUCE.md']:
 for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if not target.startswith('http'):assert (p.parent/target).is_file(),(str(p),target)
assert read(D/'DECISION.json')['label']=='PILOT_TOO_SLOW'
assert read(D/'VALIDATION.json')['control_order']=='BEFORE_ANY_PRODUCTION'
assert not (D/'FREEZE.json').exists() and not (G/'main_sources.jsonl').exists() and not (G/'census_sources.jsonl').exists()
save('DELIVERY_VALIDATION.json',dict(status='PASS',executable_pins=len(manifest['files']),generated_pins=len(bulk['files']),all_prior_own_children_collected=True,all_report_links_resolve=True,no_production=True,clock=clock('final_metadata_audit_after',delivery=True)))
