"""Regenerate all completed physical stages and reconstruct frozen numerical reports."""
import ladder as L
B=L.B; O=L.OUT; G=L.GEN
B.clock('Replay before completed-stage regeneration');L.check_freeze()
replay=G/'replay';replay.mkdir(exist_ok=False);checks=[]
for name in ['development_physics',*[f'dose{k}' for k in range(6)],'pilot']:
 B.clock('Replay '+name+' before regeneration')
 src=G/(name+'_jobs.json');original=G/(name+'_raw.jsonl');dest=replay/(name+'_raw.jsonl')
 with (replay/(name+'.log')).open('x') as f:
  B.subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker.cjs'),str(src),str(dest),str(B.time.time()+min(3600,B.CAP-B.clock('Replay '+name+' worker budget')-900))],env=B.environment(),cwd=B.ROOT,stdout=f,stderr=f,check=True)
 assert B.pin(original)['sha256']==B.pin(dest)['sha256'],name+' seed replay'
 expected=B.read(G/name/'tables.json');L.CTX.clear();L.CTX.update(expected['context'])
 jobs=B.read(src);arms=list(dict.fromkeys(q['id'] for q in jobs));trials=list(dict.fromkeys(q['trial'] for q in jobs))
 z,ss=B.export_finalize(B.rows(dest),arms,trials,replay/name)
 assert z==expected,name+' aggregate replay'
 products=[]
 for f in ['packets.jsonl','scores.jsonl','tables.json','report.md','validation.json']:
  p=G/name/f;q=replay/name/f
  assert p.read_bytes()==q.read_bytes(),(name,f)
  products.append(dict(product=f,sha256=B.pin(q)['sha256'],bytes=q.stat().st_size))
 checks.append(dict(stage=name,status='PASS',records=len(ss),originals=len(ss)//2,physical_characters=B.read(replay/name/'validation.json')['physical_characters'],products=products))
 B.clock('Replay '+name+' checkpoint')
# Independently recompute all calibration choices using only stored S2 columns.
curves=B.read(O/'DOSE_CURVES.json');chosen={}
for a,curve in curves.items():
 valid=[r for r in curve if 55<=r['S2']<=80]
 if valid:chosen[a]=min(valid,key=lambda r:(abs(r['S2']-67),r['dose']))['dose']
r=B.read(O/'REFRAIN_DEVELOPMENT.json')
if 55<=r['S2']['median']<=80:chosen['REFRAIN']=1.
assert chosen==B.read(O/'DOSE_SELECTION.json')['chosen']
# Re-run the power route into an empty owned destination; compare its exact result.
L.GEN=replay;ss=B.rows(replay/'pilot'/'scores.jsonl');oldpower=B.read(O/'POWER.json');p=L.power(ss,chosen);assert p==oldpower
L.CTX.update(phase='pilot',matched=list(chosen),controls=all(p['checks'].values()),power_stop=p['verdict']=='PILOT_STOP')
final=L.finalizer(ss,list(dict.fromkeys(q['id'] for q in B.read(G/'pilot_jobs.json'))))
assert final==B.read(O/'PILOT_FINALIZED.json')
assert L.render(final)==(O/'PILOT_REPORT.md').read_text()
# Endpoint function itself and canonical adapters were copied without semantic changes.
old=(B.ROOT/'results/k0_source_side_lateness_20261030/worker.cjs').read_text();new=(O/'worker.cjs').read_text()
def endpoint(s):return s[s.index('function surrogate('):s.index('function qprofile(')]
assert endpoint(old)==endpoint(new)
for f in ['source.cjs','tc109.cjs','encoders.cjs']:assert (O/f).read_bytes()==(B.ROOT/'results/k0_source_side_lateness_20261030'/f).read_bytes()
B.save(O/'REPLAY.json',dict(status='PASS',stages=checks,originals=sum(c['originals'] for c in checks),scored_packets=sum(c['records'] for c in checks),physical_characters=sum(c['physical_characters'] for c in checks),S2_only_selection_reproduced=True,power_and_pilot_finalizer_reproduced=True,endpoint_function_and_adapters_unchanged=True,frozen_pins_unchanged=True))
L.check_freeze();B.clock('Replay final checkpoint')
