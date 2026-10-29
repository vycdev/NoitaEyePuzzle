import datetime,hashlib,json
from pathlib import Path
from verify import validate
from historical_shape import stage
from aggregate import aggregate,read_rows
base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029');out=Path(__file__).resolve().parent;raw=out/'generated/independent_rows.jsonl';rows=read_rows(raw);packets=[json.loads(x) for x in (base/'generated/pilot_packets.jsonl').open()];assert len(rows)==len(packets)==96
for p,r in zip(packets,rows):validate(p,r)
hist=stage(rows);other=aggregate(rows);assert hist['pass_binding']==other['pass_binding'] and hist['paired_test']['positive']==other['paired']['positive'] and hist['paired_test']['negative']==other['paired']['negative'] and hist['paired_test']['p']==other['paired']['p']
for arm in ('SG4','TB3'):
 h=hist['cells'][arm];o=other['arms'][arm];assert h['S2']['central95']==o['S2']['central95'] and h['card']['scalars']['b']['median']==o['scalars']['b']['lower_middle'] and h['card_v3']==o['card_v3'] and h['provisional_cohort_v5']==o['cohort_v5']
 for k in o['floors']:assert h['card']['structure'][k]['hits'][0]==o['floors'][k]['hits']
(out/'generated/reconstructed_pilot.json').write_text(json.dumps(hist,indent=2,allow_nan=True)+'\n');(out/'generated/independent_aggregate.json').write_text(json.dumps(other,indent=2,allow_nan=True)+'\n')
def pin(p):
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
seal=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),rows=96,independent_scalar_lag_oracle=96,physical_bidirectional_roundtrips=sum(x['physical_ok'] for x in rows),balanced_pairs=48,prepared_structure_packets=16,closure_oracle_exact=sum(x['status']=='EXACT' for x in json.loads((out/'PREPARATION.json').read_text())['closure_crosscheck']),freeze=pin(out/'FREEZE.json'),files=[pin(raw),pin(out/'generated/reconstructed_pilot.json'),pin(out/'generated/independent_aggregate.json')],separate_aggregate_core='PASS')
assert seal['physical_bidirectional_roundtrips']==96
p=out/'SEAL.json';assert not p.exists();p.write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps(seal,indent=2))
