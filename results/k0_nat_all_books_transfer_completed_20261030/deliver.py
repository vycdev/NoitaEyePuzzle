import json,sys,statistics,hashlib
from pathlib import Path
import calibrate as c,report,analysis502 as a
D=Path(sys.argv[1]); rows=c.readrows(D/'scores.jsonl');seal=json.loads((D/'sealed.json').read_text());assert seal['scores']==c.sha(D/'scores.jsonl') and seal['raw']==c.sha(D/'raw.jsonl')
z=c.summarize(rows);assert z==json.loads((D/'summary.json').read_text());assert report.render(z)==(D/'report.md').read_text()
s=a.run(D)
for i,p in enumerate(z['paired']):
 block=rows[16*i:16*i+16];assert len(block)==16 and [x['cohort'] for x in block]==[2*i]*8+[2*i+1]*8
 assert p['S2_union']==statistics.median(x['S2'] for x in block);assert p['joint_rates'][2]==(p['joint_rates'][0]+p['joint_rates'][1])/2
for r in rows:
 assert c.flags(r['graph'])==(r['hits'],r['joint'])
assert sum(v['n'] for v in s['books'].values())==384
(D/'numerical.md').write_text(report.render(z)+'\n## Book and bootstrap results\n\n```json\n'+json.dumps(s,indent=2)+'\n```\n')
print('aggregation and paired union checks PASS')
