#!/usr/bin/env python3
"""Serialized instrument calibration composed from validated carriers, not a population."""
import json,pathlib,copy,sys
from finalize import count
base=pathlib.Path(__file__).resolve().parent/'generated'; groups=[json.loads(x) for x in (base/'fixture.jsonl').read_text().splitlines()]; found={}
for g in groups:
 for row in g['rows']:
  if row['reader']=='LF4' and row['cell']=='k2':
   event=int(count(row['x'],row['y'],row['guards'])[1]);found[(g['lang'],row['prior'],event)]=(g['rep'],row)
assert len(found)==8
for kind in ['shift','self']:
 with (base/f'calibration_{kind}.jsonl').open('w') as f:
  for i in range(2000):
   lang=i%2;j=i//2;g=copy.deepcopy(groups[lang]);g['rep']=i
   for row in g['rows']:
    if row['reader']=='LF4' and row['cell']=='k2':
     event=int(j<(500 if row['prior']=='wrong' or kind=='self' else 600))
     row.update(copy.deepcopy(found[(lang,row['prior'],event)][1]))
   f.write(json.dumps(g,separators=(',',':'))+'\n')
(base/'CALIBRATION_CARRIERS.json').write_text(json.dumps({str(k):v[0] for k,v in found.items()},indent=2)+'\n')
