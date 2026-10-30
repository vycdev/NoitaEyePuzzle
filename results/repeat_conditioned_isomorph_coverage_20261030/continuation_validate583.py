import json,time,hashlib
import continuation_main583 as m
from counter583 import count
m.clock('continuation validation begin');js=json.loads((m.G/'main_jobs.json').read_text());chosen=[]
for lang in ('en','fi'):chosen += [j for j in js if j['language']==lang][:4]
(m.G/'replay').mkdir();orig=[json.loads(x) for x in (m.G/'main_packets.jsonl').read_text().splitlines()];orig={x['trial']:x for x in orig};rp=m.generate(chosen,'replay/replay');assert all(x==orig[x['trial']] for x in rp)
rows=json.loads((m.G/'rows.json').read_text());old={x['trial']:[] for x in rp}
for row in rows:
 if row['trial'] in old:old[row['trial']].append(row)
for i,x in enumerate(rp):
 start=time.monotonic();assert m.score(x)==m.score(x,slow=True)==old[x['trial']];print('continuation replay',i+1,x['trial'],round(time.monotonic()-start,1),flush=True)
summ=json.loads((m.G/'SUMMARY.json').read_text());assert m.summary(rows)==summ
z=count([[0,1,2,3],[4,5,6,7]],4);assert z['match_rate'] is None
p=m.G/'SUMMARY.json';data=p.read_bytes();m.save(m.P/'CONTINUATION_REPLAY.json',{'status':'PASS','trials':[x['trial'] for x in rp],'languages':[x['language'] for x in rp],'canonical_packets_scores_equal':True,'slow_bijection_oracle':True,'independent_physical_engine':True,'summary_rebuild_equal':True,'empty_eligibility_missing':True,'synthetic_summary_sha256':hashlib.sha256(data).hexdigest()});m.clock('continuation validation complete')
