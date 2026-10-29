"""Recheck original source pins and the explicit, documented verifier amendment."""
import datetime,hashlib,json
from pathlib import Path
P=Path(__file__).parent;old=Path('results/context_atlas_fresh_redteam_20261029');seal=json.loads((old/'SEAL.json').read_text());out=json.loads((old/'OUTPUT_SEAL.json').read_text());amend={x['path']:x for x in out['amendments']};records=[]
for x in seal['files']:
 raw=(old/x['path']).read_bytes();h=hashlib.sha256(raw).hexdigest();a=amend.get(x['path']);assert (h==x['sha256'] and len(raw)==x['bytes']) or (a and a['before']==x['sha256'] and h==a['after']);records.append({'path':x['path'],'sha256':h,'amended':bool(a)})
pins=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon16_20261029/MODULE_PINS.json').read_text())['pins'];pind={x['path']:x for x in pins}
for x in seal['source_closure']['reads']:
 p=Path(x['path']);raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();assert h==x['sha256'] and len(raw)==x['bytes'] and pind[str(p)]['sha256']==h;records.append({'path':str(p),'sha256':h,'bytes':len(raw)})
closure=json.loads((P/'generated/replay.jsonl.closure.json').read_text());expected=set(seal['source_closure']['loaded_modules']);assert set(closure['loaded_modules'])==expected
for x in closure['reads']:assert pind[x['path']]['sha256']==x['sha256'] and pind[x['path']]['bytes']==x['bytes']
receipt={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'old_verifier_amendment':amend['verify.py'],'checked':len(records),'records':records,'actual_replay_closure':closure,'data_root':'/Users/vycdev/code/NoitaEyePuzzle'}
(P/'AUTH_FINAL.json').write_text(json.dumps(receipt,indent=2)+'\n');print('PASS',len(records),'pins; replay closure',len(closure['loaded_modules']),'modules',len(closure['reads']),'reads')
