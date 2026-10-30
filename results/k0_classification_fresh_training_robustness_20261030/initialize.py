from pathlib import Path
import datetime as dt,time,json,hashlib,shutil,ast
O=Path(__file__).resolve().parent
P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029')
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(n,z):
 with (O/n).open('x') as f:json.dump(z,f,indent=2,allow_nan=False);f.write('\n')
now=dt.datetime.now(dt.timezone.utc);start=dt.datetime.fromisoformat('2026-10-30T00:19:26+00:00')
save('START.json',dict(start_utc=start.isoformat(),start_monotonic_estimate=time.monotonic()-(now-start).total_seconds(),cap_seconds=14400,delivery_reserve=1800,step=384,workers=1))
names=['PROTOCOL_V3.json','FEATURE_SEAL.json','solver_v3.py','main_v3.py','main_v2.py','study.py','features.py','learn.py','finalizer_v3.py','MAIN_NULL.json','EYE_READ.json','generated/final_models.pkl','REPRODUCE.md','ACCESS.json','common.py','v2.py','physical.py','card_reference.py','legacy_counters.py','worker.cjs','worker_factors.cjs','INPUTS.json','INPUT_CLOSURE.json','audit_solver_v3.py','INPUT_PIN.json']
v3=json.loads((P/'PROTOCOL_V3.json').read_text());v2=Path(v3['base_protocol']['path'])
pins=[pin(P/n) for n in names]+[pin(v2)]
assert pin(v2)==v3['base_protocol']
access=json.loads((P/'ACCESS.json').read_text())
for p in access['read_only_factory_and_corpus_allowlist']:pins.append(pin(p))
# Pin exact referenced executable/feature dependencies; do not open old data packets.
for n in ['INPUTS.json','INPUT_CLOSURE.json','FEATURE_SEAL.json']:
 for q in json.loads((P/n).read_text())['files']:
  p=Path(q['path']);assert '/scratch/' not in str(p)
  actual=pin(p);assert actual==q,(p,actual,q);pins.append(actual)
for q in v3['unchanged_scientific_protocol']['code']:
 actual=pin(q['path']);assert actual==q;pins.append(actual)
save('INPUT_PINS.json',dict(files=list({p['path']:p for p in pins}.values()),old_model_scope='saved-vector replay only; never new training',raw_eye_reads=0))
for n in ['features.py','legacy_counters.py','learn.py','physical.py','card_reference.py','study.py','solver_v3.py','main_v2.py','v2.py','worker.cjs']:
 shutil.copyfile(P/n,O/n)
# Historical code pinned but consumable finalizer/old drivers are never executed.
shutil.copyfile(P/'PROTOCOL_V3.json',O/'FROZEN_PROTOCOL_V3.json')
shutil.copyfile(v2,O/'FROZEN_PROTOCOL_V2.json')
access.update(own_directory=str(O),eye_finalizer_only=None,forbidden_running_steps=[379,380],prior_information='346 full saved feature vector and outcome exposed; no raw Eye input authorized')
save('ACCESS.json',access)
eye=json.loads((P/'EYE_READ.json').read_text())
assert len(eye['full']['features'])==189
assert len(eye['leave_one_message_out'])==9
assert all('features' not in x for x in eye['leave_one_message_out'].values())
save('CACHE_SCHEMA.json',dict(full_features=189,omissions=9,omission_feature_vectors=0,status='Fresh Eye LOMO UNAVAILABLE; no reconstruction from scores permitted',historical=[dict(message=n,historical_verdict=z['verdict'],historical_K0_out_probability=z['probabilities']['out']['K0'],historical_K0_all_probability=z['probabilities']['all']['K0'],historical_K0_out_typicality=z['typicality']['out']['K0']['typicality'],historical_K0_all_typicality=z['typicality']['all']['K0']['typicality']) for n,z in eye['leave_one_message_out'].items()]))
save('ADAPTATIONS.json',dict(routing='Owned common.py sets output per cohort with K0_OUTPUT_DIR; worker code remains byte-identical and all writes remain under task directory. No old driver or finalizer executed.',clock='14400 seconds max UTC/monotonic from00:19:26UTC; reserve1800; Mac monotonic, no Windows helpers',namespace='Only cohort group/test/bootstrap selectors change. EDIT_NAMESPACE=271000000 and K0-independent +9000000, all internal offsets/rejections remain unchanged.',science='189 feature order, seven arms + independent duplicate-law control, ten feature sets, all grids/folds/train-only preprocessing/summed loss/ridge/temperature/shrinkage/verdict unchanged',tolerances=dict(old_probability_distance=1e-9,new_prediction_gradient=1e-8),numerical_pools=1,priority='os.nice(10) at process start',forbidden='No raw Eye read/hash/recompute,379/380,private fixture,other running outputs'))
print('Stage0 pinned',len(pins),'inputs; cached omissions unavailable')
