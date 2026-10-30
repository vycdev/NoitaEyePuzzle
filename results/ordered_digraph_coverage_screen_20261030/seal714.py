#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,hashlib,datetime
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';paths=['PROTOCOL_714.json','PILOT_GATE.json','INPUT_PINS.json','DEPENDENCY_PINS.json','COUNTER_CONTROLS.json','FAULT_CONTROLS.json','REPORT_CONTROLS.json','REFERENCE_TABLES.json','instrument714.py','report714.py','bootstrap714.py','independent714.py','census714.py','audit714.py','generated/census.json','generated/sufficient.jsonl','generated/audit.json','generated/pilot_profile.json','generated/pilot_report.json','generated/replay.json','generated/independent_controls.json','generated/reference_validation.json','generated/reference_rebuild.json','generated/reference_draws.json']
for x in ['generated/audit.json','generated/pilot_report.json','generated/independent_controls.json','generated/reference_validation.json','generated/reference_rebuild.json']:
 assert json.loads((P/x).read_text())['status']=='PASS',x
c=json.loads((G/'census.json').read_text());assert sum(x['physical_originals'] for x in c.values())==10240 and sum(x['nulls'] for x in c.values())==5120
f=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
proto=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030/PROTOTYPES.json');assert f(proto)=='9b470668a33a4cab534308ef66a1c7a56bc26021460a5ee7d4905d6e10c6e5f8'
seal={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'target_access':'not yet started','selected_roles':15360,'originals':10240,'nulls':5120,'files':{s:{'sha256':f(P/s),'bytes':(P/s).stat().st_size} for s in paths},'prototype_compact_sha256':f(proto)}
(P/'REFERENCE_SEAL.json').write_text(json.dumps(seal,indent=2,sort_keys=True)+'\n')
