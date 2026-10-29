#!/Users/vycdev/eyeloop/venv/bin/python
"""Authenticate explicitly allowed saved inputs against committed receipts."""
import hashlib,json,pathlib,subprocess,sys
old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/context_atlas_prospective_replication_20261029')
root=pathlib.Path(__file__).resolve().parent
receipts=('MODEL.md','REPRODUCE.md','AUTH_FINAL.json','FREEZE.json','SELECTOR.json','OUTPUT_SEAL.json','GENERATED_MANIFEST.json','VALIDATION.json','DELIVERY_CHECKS.json')
inputs=('generated/main/packets.jsonl','generated/main_jobs.json','generated/main_source.jsonl','generated/main_source.jsonl.closure.json','generated/pilot/packets.jsonl','generated/pilot_source.jsonl','generated/pilot_source.jsonl.closure.json')
def info(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
manifest=json.loads((old/'GENERATED_MANIFEST.json').read_text());pins={x['path']:x for x in manifest['files']};out={'commit':'1a03eb3f','receipts':{},'inputs':{}}
for name in receipts:
 b=(old/name).read_bytes();ref=subprocess.check_output(['git','show','1a03eb3f:results/context_atlas_prospective_replication_20261029/'+name]);assert b==ref,name
 out['receipts'][name]=info(old/name)
for name in inputs:
 entry=info(old/name);assert entry['bytes']==pins[name]['bytes'] and entry['sha256']==pins[name]['sha256'],name
 dest=root/'generated/inputs'/name;assert info(dest)==entry,name
 out['inputs'][name]=entry
print(json.dumps(out,indent=2,sort_keys=True))
