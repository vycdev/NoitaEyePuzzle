from common804 import *
checkpoint('stage1_specification_before')
old=ROOT/'results/donor_context_theorem_20261101'
names=['notes/DONOR_CONTEXT_THEOREM_20261101.md','notes/JOINT_SOURCE_CENSUS_20261101.md',
       'notes/JOINT_SOURCE_FILTER_20261101.md',
       'results/key_selected_return_20261031/boot754.py']
names += ['results/donor_context_theorem_20261101/'+name for name in
          ('THEOREM_FREEZE.md','REPRODUCE.md','GENERATED_MANIFEST.json','INPUT_ALLOWLIST.json',
           'NATIVE.json','DECISION.json','native801.py','observer801.py','model801.py',
           'replay801.py','common801.py','watch801.cpp')]
pins=[digest(ROOT/name) for name in names]
assert next(p['sha256'] for p in pins if p['path'].endswith('boot754.py'))=='f2d7c83994c15543281d69e5360696205134c62d936f5522d860cc81da6c65d8'
pins += [pin for pin,cert in locate_native()]
save(D/'INPUT_ALLOWLIST.json',dict(files=pins,discovery_only=['notes/IDEAS.md','data/research-map.json'],
     excluded=['scratch','Eye data','natural books','source populations','802/803 outputs'],
     exact_native_files=16,authentication='SHA256 and size against immutable 801 manifest; conditional collision resistance'))
save(D/'START.json',dict(start=START.isoformat(),deadline=(START+datetime.timedelta(hours=3)).isoformat(),
    reserve_from=(START+datetime.timedelta(minutes=150)).isoformat(),
    serial_workers=1,thread_libraries=1,scaling_inclusive_cpu_cap_seconds=600,
    historical_production_proposals='UNKNOWN 0/9652',historical_accepted_sources='UNKNOWN 0/4096'))
checkpoint('stage1_input_locator_after')
