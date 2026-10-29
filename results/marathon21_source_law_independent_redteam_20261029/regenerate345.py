"""Regenerate fresh screen into a new, unused directory, then compare sealed files."""
import json,sys,time
from pathlib import Path
import runner345 as R,report345 as P
R.clock('independent regeneration start');t=time.monotonic();original=R.G;target=Path(sys.argv[1]).resolve()
if original not in target.parents:raise ValueError('regeneration directory must be under owned generated directory')
target.mkdir(parents=True,exist_ok=False);R.G=target;P.G=target
ids=json.loads((R.P/'FREEZE.json').read_text())['group_ids'];q=R.export('screen',ids,'screen');z=R.process(q,ids,'screen');P.render('screen');checks={}
for suf in ('packets.jsonl','scores.json','report.json','rendered.json'):
 a=original/('screen_'+suf);b=target/('screen_'+suf)
 checks[suf]=(a.read_bytes()==b.read_bytes()) if suf=='packets.jsonl' else json.loads(a.read_text())==json.loads(b.read_text())
R.dump(R.P/'REGENERATION.json',{'directory':str(target.relative_to(R.P)),'packet_count':z['packets'],'physical_characters':z['physical_chars'],'checks':checks,'elapsed_seconds':time.monotonic()-t,'all_pass':all(checks.values())});R.clock('independent regeneration checkpoint')
if not all(checks.values()):raise AssertionError('regeneration discrepancy')
