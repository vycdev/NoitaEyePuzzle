#!/usr/bin/env python3
"""Authenticate only protocol-sealed candidate paths and manifest-listed seed outputs."""
import hashlib,json,pathlib,re
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030')
O=pathlib.Path(__file__).resolve().parent
manifest={x['path']:x for x in json.loads((P/'GENERATED_MANIFEST.json').read_text())['files']}
records=[]
for stage in ('STAGE2','DEVELOPMENT','RUNG'):
 for kind in ('INPUT','OUTPUT'):
  seal=json.loads((P/f'{stage}_{kind}_SEAL.json').read_text())['files']
  for path,expected in sorted(seal.items()):
   f=P/path
   actual=hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None
   entry=manifest.get(path)
   records.append({'stage':stage,'kind':kind,'path':path,'expected':expected,'actual':actual,'manifest_agrees':bool(entry and entry['sha256']==expected),'bytes':f.stat().st_size if f.exists() else None})
# Resolve only explicitly named candidate-output patterns from manifest; do not traverse generated.
pattern=re.compile(r'generated/solver/(?:miss28910000[1357]_r[0-7]|(?:dev34920000[0-7]|rung34930000[0-7])_r[0-3])\.output\.json\Z')
for path,entry in sorted(manifest.items()):
 if pattern.fullmatch(path):
  f=P/path;actual=hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None
  records.append({'stage':'constituent','kind':'OUTPUT','path':path,'expected':entry['sha256'],'actual':actual,'manifest_agrees':True,'bytes':f.stat().st_size if f.exists() else None})
result={'records':records,'complete':all(r['actual']==r['expected'] and r['manifest_agrees'] for r in records),'count':len(records)}
(O/'AUTHENTICATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print('count',len(records),'complete',result['complete']);print('failures',[(r['path'],r['actual'],r['manifest_agrees']) for r in records if r['actual']!=r['expected'] or not r['manifest_agrees']])
