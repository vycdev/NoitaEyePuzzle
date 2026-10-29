import json,hashlib,datetime
from pathlib import Path
from redteam import write
P=Path(__file__).resolve().parent
files=['redteam.py','census_rehearsal.py','independent_reader.py','pipeline.py','complete_export.py','comparison_v2.py','complete_barrier.py','complete_seal.py','PILOT_IDENTITIES.json','INPUT_CLOSURE.json','IDENTITY_CHECK.json']
checks={'prior_fixture_checks':json.loads((P/'PREPARATION.json').read_text())['all_pass'],'prior_full_rehearsal':json.loads((P/'FULL_REHEARSAL.json').read_text())['all_pass'],'production_comparison_mock':json.loads((P/'COMPLETE_COMPARISON_REHEARSAL.json').read_text())['all_pass'],'actual_pilot_reader':json.loads((P/'generated/complete_pilot/validation.json').read_text())['second_reader_status']=='COMPLETE','complete_pilot_calibration_vectors':len(json.loads((P/'generated/complete_pilot/complete_census.json').read_text())['calibration_records'])==256,'source_key_integrity':not json.loads((P/'PHYSICAL_INTEGRITY.json').read_text())['integrity_errors'],'disjoint_components':json.loads((P/'PHYSICAL_INTEGRITY.json').read_text())['cross_split_shared_hash_count']==0}
assert all(checks.values());pins={f:hashlib.sha256((P/f).read_bytes()).hexdigest() for f in files}
write(P/'COMPLETE_BARRIER.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'frozen_sha256':pins,'scope':'same fixed saved pilot and score; original historical numbers already exposed before continuation; no blinding claim','time_limit':'same 3-hour awake cap from 2026-10-29T18:25:55Z'});print('Complete barrier frozen')
