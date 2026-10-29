import datetime,hashlib,json
from pathlib import Path
out=Path(__file__).resolve().parent;base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029');
def pin(p):
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for name in ['PRECHECK.json','TESTS.json','BOUNDARIES.json','EXPORT_TESTS.json','FINALIZER_TEST.json','STAGE_TESTS.json','DETECTOR_TEST.json']:
 z=json.loads((out/name).read_text());assert z.get('status','PASS')=='PASS' and z.get('pass',True)
prep=json.loads((out/'PREPARATION.json').read_text());assert prep['pairing']=='PASS' and prep['eight_pair_physical_scalar_lag']=='PASS'
now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-29T19:12:49+00:00');remaining=10800-(now-start).total_seconds();assert remaining>1500+120
files=['rebuild.py','aggregate.py','oracle.py','closure_oracle.py','detector_oracle.py','verify.py','compare.py','row_projection.py','historical_shape.py','exporter.py','precheck.py','tests.py','boundaries.py','export_tests.py','finalizer_test.py','stage_tests.py','detector_test.py','prep_gate.py','SCHEMA.json','PRECHECK.json','TESTS.json','BOUNDARIES.json','EXPORT_TESTS.json','FINALIZER_TEST.json','STAGE_TESTS.json','DETECTOR_TEST.json','PREPARATION.json']
z=dict(utc=now.isoformat(),cap_seconds=10800,remaining_seconds=remaining,reserve_seconds=1500,forecast_seconds=120,model='saved 248 SG4/TB3 pilot only',inputs=[pin(base/'generated/pilot_jobs.json'),pin(base/'generated/pilot_packets.jsonl'),pin(base/'protocol.json')],code_and_preparation=[pin(out/x) for x in files],pilot_pairs=48,languages='24 EN,24 FI',workers=1,closure_limit=69,closure_timeout_seconds=10,control='262000000 analysis-only n48 count shift and identical pairs',rule='six floors >=ceil(.1n), no doubles, central95 S2 contains 66, lower-middle b >=110.904, positive mean E8 decrease, exact inclusive sign p<.01 with abs ties <=1e-12',historical_numerical_comparison='only after output seal',scientific_development='first eight saved pairs scored before controlling freeze as explicitly requested; report and implementation exposed; no blindness claim')
p=out/'FREEZE.json';assert not p.exists();p.write_text(json.dumps(z,indent=2)+'\n');print(json.dumps({'freeze':str(p),'utc':z['utc'],'remaining_seconds':remaining}))
