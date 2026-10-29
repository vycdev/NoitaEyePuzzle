#!/usr/bin/env python3
"""Send deliberately altered 49-tick counter carriers through the real finalizer."""
import json,copy,pathlib
p=pathlib.Path(__file__).resolve().parent/'generated'
templates=[json.loads(x) for x in (p/'fixture.jsonl').read_text().splitlines()]
cases=json.loads((p/'FIXTURES.json').read_text())['masks']
assert len(cases)%2==0
with (p/'disk_fixture.jsonl').open('w') as f:
 for i,(name,bits) in enumerate(cases.items()):
  g=copy.deepcopy(templates[i%2]);g['rep']=i
  for r in g['rows']:
   if r['cell']=='k2' and r['reader']=='LF4':r['x']=[0]*49;r['y']=[0 if b=='1' else 1 for b in bits];r['guards']=0
  f.write(json.dumps(g,separators=(',',':'))+'\n')
