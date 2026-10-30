"""Finish the retained replay after a JSON-key representation assertion in its wrapper."""
import ladder as L
B=L.B;O=L.OUT;G=L.GEN;R=G/'replay'
B.clock('Replay wrapper audit before closeout');L.check_freeze();checks=[]
for name in ['development_physics',*[f'dose{k}' for k in range(6)],'pilot']:
 expected=B.read(G/name/'tables.json');L.CTX.clear();L.CTX.update(expected['context'])
 jobs=B.read(G/(name+'_jobs.json'));arms=list(dict.fromkeys(q['id'] for q in jobs));trials=list(dict.fromkeys(q['trial'] for q in jobs))
 assert B.pin(G/(name+'_raw.jsonl'))['sha256']==B.pin(R/(name+'_raw.jsonl'))['sha256']
 qs=B.rows(R/name/'packets.jsonl');ss=B.rows(R/name/'scores.jsonl');valid=B.validate(qs,ss,arms,trials)
 assert L.finalizer(ss,arms)==expected
 products=[]
 for f in ['packets.jsonl','scores.jsonl','tables.json','report.md','validation.json']:
  a=G/name/f;b=R/name/f;assert a.read_bytes()==b.read_bytes(),(name,f)
  products.append(dict(product=f,sha256=B.pin(b)['sha256'],bytes=b.stat().st_size))
 checks.append(dict(stage=name,status='PASS',records=len(ss),originals=len(ss)//2,physical_characters=valid['physical_characters'],products=products))
curves=B.read(O/'DOSE_CURVES.json');chosen={}
for a,curve in curves.items():
 valid=[r for r in curve if 55<=r['S2']<=80]
 if valid:chosen[a]=min(valid,key=lambda r:(abs(r['S2']-67),r['dose']))['dose']
if 55<=B.read(O/'REFRAIN_DEVELOPMENT.json')['S2']['median']<=80:chosen['REFRAIN']=1.
assert chosen==B.read(O/'DOSE_SELECTION.json')['chosen']
finish=G/'replay_finish';finish.mkdir(exist_ok=False);L.GEN=finish
old=B.read(O/'POWER.json');ss=B.rows(R/'pilot'/'scores.jsonl');p=L.power(ss,chosen)
# Python dict trial keys are integers; persisted JSON object keys are strings.
assert p!=old and all(type(t) is int for t in p['physical_plant']['paired_shifts'])
assert B.json.loads(B.json.dumps(B.clean(p)))==old
for f in ['packets.jsonl','scores.jsonl','tables.json','report.md','validation.json']:
 assert (G/'measurement_plant'/f).read_bytes()==(finish/'measurement_plant'/f).read_bytes(),f
L.CTX.update(phase='pilot',matched=list(chosen),controls=all(p['checks'].values()),power_stop=p['verdict']=='PILOT_STOP')
final=L.finalizer(ss,list(dict.fromkeys(q['id'] for q in B.read(G/'pilot_jobs.json'))))
assert final==B.read(O/'PILOT_FINALIZED.json')
assert L.render(final)==(O/'PILOT_REPORT.md').read_text()
a=(B.ROOT/'results/k0_source_side_lateness_20261030/worker.cjs').read_text();b=(O/'worker.cjs').read_text()
def endpoint(s):return s[s.index('function surrogate('):s.index('function qprofile(')]
assert endpoint(a)==endpoint(b)
for f in ['source.cjs','tc109.cjs','encoders.cjs']:assert (O/f).read_bytes()==(B.ROOT/'results/k0_source_side_lateness_20261030'/f).read_bytes()
B.save(O/'REPLAY_WRAPPER_CORRECTION.json',dict(initial='replay462.py stopped after all8 physical stream/table/report replays matched, at its p==oldpower assertion',cause='new Python power dict has integer trial keys; loaded JSON has string object keys',normalization='JSON serialize/deserialize the new dict, matching the actual persisted contract; every value unchanged',frozen_code_modified=False,post_freeze_failure_retained=True,binding_verdict='FAILED_CONTROL remains; no main or fresh scientific rerun',corrected_power_and_measurement_replay='PASS'))
B.save(O/'REPLAY.json',dict(status='PASS_WITH_RETAINED_WRAPPER_FAILURE',stages=checks,originals=sum(c['originals'] for c in checks),scored_packets=sum(c['records'] for c in checks),physical_characters=sum(c['physical_characters'] for c in checks),S2_only_selection_reproduced=True,power_and_pilot_finalizer_reproduced=True,endpoint_function_and_adapters_unchanged=True,frozen_pins_unchanged=True,wrapper_failure='REPLAY_WRAPPER_CORRECTION.json'))
L.check_freeze();B.clock('Replay final checkpoint')
