import json,time
import runner345 as R,report345 as P
R.clock('screen rebuild start');t=time.monotonic();ids=json.loads((R.P/'FREEZE.json').read_text())['group_ids'];q=R.export('screen_rebuild',ids,'screen');z=R.process(q,ids,'screen_rebuild');P.render('screen_rebuild')
checks={}
for suf in ('packets.jsonl','scores.json','report.json','rendered.json'):
 a=R.G/('screen_'+suf);b=R.G/('screen_rebuild_'+suf)
 checks[suf]=(a.read_bytes()==b.read_bytes()) if suf=='packets.jsonl' else json.loads(a.read_text())==json.loads(b.read_text())
R.dump(R.P/'REGENERATION.json',{'packet_count':z['packets'],'physical_characters':z['physical_chars'],'checks':checks,'elapsed_seconds':time.monotonic()-t,'all_pass':all(checks.values())});R.clock('screen rebuild checkpoint')
if not all(checks.values()):raise AssertionError('rebuild discrepancy')
