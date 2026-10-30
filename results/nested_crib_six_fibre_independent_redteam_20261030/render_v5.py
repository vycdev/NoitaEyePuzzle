#!/usr/bin/env python3
"""Post-seal presentation-only rendering of the pre-frozen numerical report."""
import json,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent;G=H/'generated'/'v5'
def render(folder):
 lines=['|Seed|Reader|Level|Joint|Named texts|log2 support|Increment|Cumulative|Bits/equality|Plant|','|---|---|---|---:|---:|---:|---:|---:|---:|---|']
 for p in sorted(folder.glob('*.json')):
  seed,mode=p.stem.split('_');data=json.loads(p.read_text())['payload']['assessment']
  for r in data['rows']:
   def fmt(x):return '—' if x is None else f'{x:.4f}' if isinstance(x,float) else str(x)
   lines.append('|'+ '|'.join(map(fmt,(seed,mode,r['level'],r['joint'],r['texts'],r['bits'],r['incremental'],r['cumulative'],r['bits_per_equality'],r['planted'])))+'|')
 return '\n'.join(lines)+'\n'
a=render(G/'first');b=render(G/'rebuild');assert a==b
(H/'V5_TABLE.md').write_text(a)
(H/'V5_RENDER_REBUILD.json').write_text(json.dumps({'identical':True,'sha256':hashlib.sha256(a.encode()).hexdigest(),'renderer':'post-seal presentation only; numerical reports sealed pre-pilot'},indent=2,sort_keys=True)+'\n')
