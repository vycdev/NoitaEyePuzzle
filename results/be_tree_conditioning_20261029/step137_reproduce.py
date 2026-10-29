"""Regenerate frozen pilot/main packets and scores in a new ignored directory."""
import step137 as m
import json,time,datetime
from pathlib import Path
assert m.sha(m.HERE/'PROTOCOL.json')['sha256']==(m.HERE/'PROTOCOL.sha256').read_text().strip()
p=json.loads((m.HERE/'PROTOCOL.json').read_text())
for v in p['historical_pins']+p['historical_manifests']:
 assert m.sha(v['path'])=={k:v[k] for k in ('sha256','bytes')},v['path']
manifest=json.loads((m.HERE/'GENERATED_MANIFEST.json').read_text())['files'];expected={x['path']:x for x in manifest}
dest=m.GEN/('reproduce_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));dest.mkdir();(dest/'tmp').mkdir();(dest/'cache').mkdir();m.GEN=dest;m.START=datetime.datetime.now(datetime.timezone.utc);m.checkpoint=lambda stage:print(stage,flush=True)
for name,ids in [('pilot',p['pilot_ids']),('main',p['main_ids'])]:
 q=m.gen(name,ids);m.checktrip(q)
 if name=='main':
  with (dest/'main_scores.jsonl').open('w') as f:
   for x in q:f.write(json.dumps(m.score(x))+'\n')
 for suffix in ['_jobs.json','_packets.jsonl']+(['_scores.jsonl'] if name=='main' else []):
  f=dest/(name+suffix);got=m.sha(f);want=expected[f.name];assert got=={k:want[k] for k in ('sha256','bytes')},(f,got,want)
print('EXACT pilot/main jobs, packets and main scores:',dest)
