"""Post-seal bookkeeping, not a replacement scientific constructor/consumer."""
import json,hashlib,subprocess,sys
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
def load(p): return json.loads(p.read_text())
def save(name,x): (D/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def git(*args):
    return subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false',
        '-c','pack.threads=1','-c','index.threads=1',*args],check=True,capture_output=True,text=True).stdout
freeze='e2c52f53a0d66f3385630bec6f939af31d4bf811'
try:
    tree=git('ls-tree','-r',freeze,'--',str(D.relative_to(D.parents[1])))
    pins={}
    for line in tree.splitlines():
        meta,path=line.split('\t'); name=Path(path).name
        raw=git('show',freeze+':'+path).encode()
        pins[name]=dict(blob=meta.split()[2],sha256=hashlib.sha256(raw).hexdigest())
    raw_commit=git('cat-file','-p',freeze)
except subprocess.CalledProcessError:
    # A fresh clone after rebase may lack the old commit object. Its original
    # bytes, source blob IDs and hashes were committed before rebasing.
    previous=load(D/'FROZEN_PINS.json')
    pins=previous['source_pins']; raw_commit=previous['raw_commit']
save('FROZEN_PINS.json',dict(original_commit=freeze,original_utc='2026-11-01T17:35:54Z',
    raw_commit=raw_commit,source_pins=pins,
    boot754_sha256=hashlib.sha256((D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py').read_bytes()).hexdigest(),
    scientific_sources_unchanged=all(git('hash-object',str(D/name)).strip()==pins[name]['blob'] for name in
        ('engine.py','consumer.py','worker.py','interface.py','supervise.py','PROOF.md','PROTOCOL.md'))))
controls=load(D/'generated/controls/SUMMARY.json')
rs={job:load(D/'generated'/job/'SUMMARY.json') for job in
    ('pilot_A','pilot_B','mutant_edit','mutant_decode')}
meters={k:sum(x['meters'][k] for x in [*controls,*rs.values()]) for k in rs['pilot_A']['meters']}
runtime=[json.loads(line) for line in (D/'generated/RUNTIME.jsonl').read_text().splitlines()]
save('RUNTIME.json',runtime)
save('CONTROLS.json',[{k:r[k] for k in ('name','expected_accept','accepted','control_pass','errors','checks','meters')} for r in controls])
save('PILOT.json',dict(routes=rs,invariants_equal=rs['pilot_A']['invariants']==rs['pilot_B']['invariants'],
    all_checks_completed=len({r['checks'] for r in rs.values()})==1,
    physical_contrast_pass=(rs['pilot_A']['invariants']['distance2_K_separated']>0 and
       all(n[1]==n[3] for n in rs['pilot_A']['invariants']['native'])),
    all_semantic_streams_sealed_before_historical_comparison=True,
    main='NOT_RUN',independent_main_rebuild='NOT_RUN',cadence='COMPLETED837/NEXT_DUE842 remains'))
save('FAILED_PRE_MAIN_FORECAST.json',dict(status='BLOCKED_BY_FROZEN_RULE',
    actual_spent=meters,remaining_exact_physical=32114,twice_remaining_physical=64228,
    spent_plus_twice_remaining_physical=meters['physical']+64228,
    cap_physical=100000,minimum_without_controls_or_delivery=128456,
    cpu_spent=sum(r['cpu'] for r in runtime),
    cpu_spent_plus_twice_remaining_plus_delivery_upper=300,
    labels_executed=meters['labels'],labels_remaining_per_A=1250000,
    labels_remaining_per_B=1600000,
    label_forecast=meters['labels']+2*(1250000+1600000)+200000,
    cap_labels=6000000,main_authorized=False,
    explanation='Physical forecast impossible by fixed row counts. No main or cadence renewal; label reserve also fails.'))
save('ACCOUNTING.json',dict(actual_scientific_meters=meters,physical_limit=100000,
    label_delivery_reserve=200000,labels_inclusive_upper=meters['labels']+200000,
    cpu_supervised_sum=sum(r['cpu'] for r in runtime),
    cpu_preparation_tooling_delivery_reserve=250,cpu_launch_tail_reserve=len(runtime),
    cpu_conservative_inclusive=300,supervised_children=len(runtime),
    collected=sum(r['collected'] for r in runtime),stalls=0,relaunches=0,
    small_controls=len(controls),small_physical=sum(r['meters']['physical'] for r in controls),
    full_catalogues=4,main_catalogues=0,
    note='Report/parser/consumer reuse existing physical rows; their label/check work is charged separately. Bounds that were not run earn no credit.'))
for r in rs.values():
    if r['meters']['physical']!=16057: raise RuntimeError('full-domain row accounting failure')
print(json.dumps(dict(meters=meters,cpu=sum(r['cpu'] for r in runtime),children=len(runtime),
    checks=[r['checks'] for r in rs.values()],bounds=rs['pilot_A']['certificate_bounds']),sort_keys=True))
