print('803_DELIVERY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import os,sys,json,hashlib,datetime,resource,collections
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'generated';ROOT=D.parents[1]
sys.path.insert(0,str(D))
for key in ('TMPDIR','TMP','TEMP'):os.environ[key]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache')
from observer803 import canonical
from verify803 import validate_pair,parse_render
def write(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def pin(p):return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
payload=json.loads((G/'main/candidate001.json').read_text())
assert validate_pair(payload,True)
assert parse_render((G/'main/candidate001.md').read_text())==payload
expected_unions=[[0,1,-60,60,88],[0,1,0,0,88],[0,1,60,0,28]]
expected_raw=[[( -60,60,88,3),(0,0,88,7),(60,0,28,3)],[(-60,60,88,3),(0,0,54,3),(0,31,88,3),(60,0,28,3)]]
for k,side in enumerate(payload['sides']):
    row=side['observation'];g=row['G']
    assert g['lengths']==[88,88] and g['cuts']==[0,0] and g['unions']==expected_unions
    assert len(g['edges'])==144 and collections.Counter(map(len,g['components']))=={2:32,4:28}
    assert hashlib.sha256(canonical(g).encode()).hexdigest()==row['G_sha256']
    assert [(w['d'],w['s'],w['e'],w['richness']) for w in row['raw']]==expected_raw[k]
    assert all(w['literal']==0 for w in row['raw'])
assert canonical(payload['sides'][0]['observation']['G'])==canonical(payload['sides'][1]['observation']['G'])
for name in ('candidate001.json','candidate001.md'):
    (D/('WITNESS.json' if name.endswith('.json') else 'WITNESS.md')).write_bytes((G/'main'/name).read_bytes())
for name in ('H.json','isolation.json','histograms.json'):(D/(Path(name).stem.upper()+'.json')).write_bytes((G/'main'/name).read_bytes())
historical=json.loads((ROOT/'results/legal_segmentation_20261101/INPUT_PINS.json').read_text());preserved=[]
for row in historical:
    actual=pin(ROOT/row['path']);assert actual==row,(row,actual);preserved.append(actual)
write(D/'PRESERVATION.json',dict(status='PASS',exact_792_allowlist=preserved,scientific_code_inputs=[x['path'] for x in preserved if x['path'].endswith(('.py','.cpp'))],ignored_historical_bulk_read=False,notes_792_read_as_explicit_task_context=True))
sealed=json.loads((D/'OBSERVER_SEAL.json').read_text())
assert pin(D/'observer803.py')['sha256']==sealed['observer_sha256']
assert pin(D/'FREEZE.json')['sha256']==sealed['freeze_sha256']
evaluation=json.loads((D/'EVALUATION_SEAL.json').read_text())
for f in ('engine803.py','verify803.py','run803.py','watch803.cpp'):assert pin(D/f)['sha256']==evaluation[Path(f).stem+'_sha256']
watch={p.stem:json.loads(p.read_text()) for p in sorted(G.glob('*.watch.json'))}
assert len(watch)==5 and all(r['collected'] and not r['capped'] and not r['startup_stall'] and not r['cpu_error'] and r['status']==0 for r in watch.values())
assert watch['interrupt_0.watch']['forwarded'] and watch['interrupt_0.watch']['signal']==15
native=[watch[k] for k in ('main_0.watch','rebuild_0.watch')]
allnumerical=[watch[k] for k in ('controls_0.watch','pilot_0.watch','main_0.watch','rebuild_0.watch')]
write(D/'WATCH_SUMMARY.json',dict(receipts=watch,worker_cpu_seconds_sum=sum(r['cpu_seconds'] for r in watch.values()),native_main_and_rebuild_worker_cpu_seconds=sum(r['cpu_seconds'] for r in native),native_including_controllers_cpu_upper_bound_seconds=2*sum(r['wall_seconds'] for r in native),all_numerical_including_controllers_cpu_upper_bound_seconds=2*sum(r['wall_seconds'] for r in allnumerical),bound_justification='At most one serial worker plus its controller, neither creates descendants; combined CPU<=2*wall. wait4 records exact worker inclusive CPU; controller CPU is conservatively bounded, not claimed measured.',startup_stalls=0,numerical_relaunches=0,late_controls=0,scientific_logic_repairs=0,setup='One compile-only correction removed unavailable rusage_v0 child fields; worker creates no descendants. No scientific run preceded complete controls. All sealed scientific/runtime source hashes unchanged.'))
assert 2*sum(r['wall_seconds'] for r in allnumerical)<600
write(D/'CERTIFICATION.json',dict(status='PASS',label='NATIVE_LEGAL_COUNTEREXAMPLE',frozen_templates=1,completed_templates=1,censored_templates=0,independent_expected_counts='Proof-derived complete raw interval lists, zero literals, richness values, entire union list,144 edges,32 two-components+28 four-components, exact closures0/1 and merged0/0',literal_canonical_full_G_equality=True,code_seals_unchanged=True,controls_before_pilot=True,rebuild_before_delivery=True,readable_Eye_text=False,recovery_credit=0,family_points=0,key_bits=0,actual_input_permission=False))
write(D/'STAGES.json',dict(start_utc='2026-11-01T06:29:53Z',hard_deadline_utc='2026-11-01T09:29:53Z',delivery_reserve_seconds=1800,stage1_checkpoint_utc='2026-11-01T06:33:20Z',stage1_record_source='Initial tool clock, FREEZE and OBSERVER_SEAL; before historical scientific code read',other_stage_clocks='CLOCK.jsonl',delivery_checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
write(D/'GENERATED_MANIFEST.json',[pin(p) for p in sorted(G.rglob('*')) if p.is_file()])
now=datetime.datetime.now(datetime.timezone.utc)
assert now < datetime.datetime.fromisoformat('2026-11-01T09:29:53+00:00')
with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage='checkpoint_delivery_certification',utc=now.isoformat(),inclusive_cpu_seconds=resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime),sort_keys=True)+'\n')
artifacts=[p for p in sorted(D.iterdir()) if p.is_file() and p.name!='ARTIFACT_MANIFEST.json']
artifacts.extend([ROOT/'notes/NATIVE_SEGMENTATION_ANCHORS_20261101.md',ROOT/'notes/pending/step803_IDEAS_ROWS.md'])
write(D/'ARTIFACT_MANIFEST.json',[pin(p) for p in artifacts])
print(json.dumps(dict(status='PASS',historical_pins=len(preserved),native_upper_bound_seconds=2*sum(r['wall_seconds'] for r in native),delivery_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())),flush=True)
