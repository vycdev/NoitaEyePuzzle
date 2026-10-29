#!/usr/bin/env python3
"""Regenerate input packets from the pinned historical synthetic generator only."""
import importlib.util,json,hashlib
from pathlib import Path
base=Path(__file__).resolve().parent
path=Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/differential_crib_solver_20261029/model.py')
assert hashlib.sha256(path.read_bytes()).hexdigest()=='f5aea27a1ededc0a6dd5ddb7ee131ef086c6429977fe18135997eb01fd47e4c5'
spec=importlib.util.spec_from_file_location('pinned_source_model',path); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
inputs=json.loads((base/'generated/ciphertexts.json').read_text());outs=[]
for item in inputs:
 p=m.params(7); p['lengths']=[4*x for x in p['lengths']]
 packet,_=m.plant(p,item['tag']); original=packet['ciphertext'];forward={}; canonical=[]
 for row in original:
  r=[]
  for c in row:
   if c not in forward:forward[c]=len(forward)
   r.append(forward[c])
  canonical.append(r)
 assert canonical==item['ciphertext']
 outs.append({'tag':item['tag'],'ciphertext':original,'canonical_to_named':[x for x,_ in sorted(forward.items(),key=lambda p:p[1])]})
(base/'generated/named_ciphertexts.json').write_text(json.dumps(outs,separators=(',',':'))+'\n')
print('regenerated and matched',len(outs),'named ciphertexts')
