#!/usr/bin/env python3
import json,pathlib
from analyze596 import read,summary
from finalize596 import finalize
p=pathlib.Path(__file__).resolve().parent/'generated'/'empty_rebuild';p.mkdir(exist_ok=False)
(p/'rows.jsonl').write_text('');rows=list(read(p/'rows.jsonl'));table=summary(rows);result=finalize(rows)
(p/'summary.json').write_text(json.dumps(table,sort_keys=True,indent=2)+'\n');(p/'verdict.json').write_text(json.dumps(result,sort_keys=True)+'\n')
assert json.loads((p/'summary.json').read_text())==[] and json.loads((p/'verdict.json').read_text())['status']=='EMPTY_DATA'
print(json.dumps({'empty_rows':0,'summary':table,'verdict':result['status'],'disk_roundtrip':True}))
