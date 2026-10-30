#!/usr/bin/env python3
import json, hashlib, pathlib, sys, datetime
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030')
O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True)
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(a):
 d={}; return bytes(d.setdefault(v,len(d)) for v in a).hex()
seal=json.loads((P/'STAGE2_OUTPUT_SEAL.json').read_bytes())['files']
schedule=json.loads((P/'STAGE2_PROTOCOL.json').read_bytes())['schedule']
rows=[]
for s in schedule:
 name='generated/solver/'+s['stem']+'.output.json'; raw=(P/name).read_bytes(); assert sha(raw)==seal[name], name
 x=json.loads(raw); assert x['tag']==s['tag']; classes=[]
 for c in x['classes']:
  t=canon(c['plaintext']); classes.append({'tokens':t,'sha256':sha(bytes.fromhex(t)), 'source':c['source'],'conditional':c['importance_conditional_class_mass']})
 rows.append({'tag':s['tag'],'seed':s['seed'],'replicate':s['replicate'],'draws':x['stats']['draws'],'classes':classes,'input_hash':sha(raw)})
blob=json.dumps(rows,sort_keys=True,separators=(',',':')).encode(); (O/'export.json').write_bytes(blob)
print(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':len(rows),'size':len(blob),'sha256':sha(blob),'rows':[{'tag':r['tag'],'seed':r['seed'],'draws':r['draws'],'classes':len(r['classes']),'positive':sum(c['source']!='0' for c in r['classes']),'alphabets':sorted({len(set(bytes.fromhex(c['tokens']))) for c in r['classes']})} for r in rows]},indent=2))
