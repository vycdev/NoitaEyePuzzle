import json,hashlib,collections,datetime
from pathlib import Path
from compare import comparison
from row_projection import project
base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029');out=Path(__file__).resolve().parent;seal=json.loads((out/'SEAL.json').read_text())
for p in seal['files']:
 b=Path(p['path']).read_bytes();assert len(b)==p['bytes'] and hashlib.sha256(b).hexdigest()==p['sha256']
hist=json.loads((base/'PILOT.json').read_text());mine=json.loads((out/'generated/reconstructed_pilot.json').read_text());pilot=comparison(hist,mine)
hs=[json.loads(x) for x in (base/'generated/pilot_scores.jsonl').open()];ours=[json.loads(x) for x in (out/'generated/independent_rows.jsonl').open()];assert len(hs)==len(ours)==96
rows=[]
for h,r in zip(hs,ours):
 assert (h['id'],h['trial'])==(r['id'],r['trial']);c=comparison(h,project(r));rows.append(dict(id=r['id'],trial=r['trial'],matched=len(c['match']),different=c['different'],absent_rebuild=c['absent_rebuild'],absent_historical=c['absent_historical']))
result=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),pilot={k:(len(v) if k=='match' else v) for k,v in pilot.items()},packets=rows,packet_difference_counts=dict(collections.Counter(x for r in rows for x in r['different'])),packet_absent_rebuild_counts=dict(collections.Counter(x for r in rows for x in r['absent_rebuild'])),packet_absent_historical_counts=dict(collections.Counter(x for r in rows for x in r['absent_historical'])))
(out/'COMPARISON.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='packets'},indent=2))
