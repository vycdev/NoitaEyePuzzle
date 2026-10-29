"""Reproduce sealed screen in a new ignored directory, without overwriting receipts."""
import json,sys
from pathlib import Path
import runner345 as R,report345 as P
original=R.G;dest=Path(sys.argv[1]).resolve()
if original not in dest.parents:raise ValueError('destination must lie under the owned generated directory')
dest.mkdir(parents=True,exist_ok=False);R.G=P.G=dest
ids=json.loads((R.P/'FREEZE.json').read_text())['group_ids'];q=R.export('screen',ids,'screen');R.process(q,ids,'screen');P.render('screen')
checks={}
for suffix in ('packets.jsonl','scores.json','report.json','rendered.json'):
 a=original/('screen_'+suffix);b=dest/('screen_'+suffix);checks[suffix]=a.read_bytes()==b.read_bytes() if suffix=='packets.jsonl' else json.loads(a.read_text())==json.loads(b.read_text())
(dest/'comparison.json').write_text(json.dumps(checks,indent=2)+'\n')
if not all(checks.values()):raise AssertionError(checks)
print(json.dumps(checks))
