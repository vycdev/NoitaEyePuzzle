"""Post-seal equality-kernel audit of both independently rebuilt packet streams."""
import datetime,hashlib,json,pathlib,time
from anatomy import detect
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';start=datetime.datetime.fromisoformat('2026-10-30T00:43:18+00:00')
freeze=json.loads((P/'FREEZE.json').read_text());p=P/'anatomy.py';assert hashlib.sha256(p.read_bytes()).hexdigest()==freeze['pins']['anatomy.py']['sha256']
results={}
for batch in ['main','rebuild']:
 now=datetime.datetime.now(datetime.timezone.utc);assert (now-start).total_seconds()<9600
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage='before '+batch+' equality-kernel audit',utc=now.isoformat(),elapsed=(now-start).total_seconds()))+'\n')
 q=[json.loads(x) for x in (G/batch/'packets.jsonl').read_text().splitlines()];s=json.loads((G/batch/'scores.json').read_text());assert len(q)==len(s)==64
 for n,(packet,record) in enumerate(zip(q,s),1):
  assert (packet['trial'],packet['id'])==(record['trial'],record['id'])
  h=detect(packet['S'],slow=True);assert h==record['passages'],(packet['trial'],packet['id'])
  assert (datetime.datetime.now(datetime.timezone.utc)-start).total_seconds()<9600
  if n%4==0:print(batch,n,flush=True)
 results[batch]=dict(packets=64,exact_passage_array_matches=64)
 now=datetime.datetime.now(datetime.timezone.utc)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=batch+' equality-kernel audit checkpoint',utc=now.isoformat(),elapsed=(now-start).total_seconds()))+'\n')
 (P/'SLOW_AUDIT.json').write_text(json.dumps(results,indent=2)+'\n')
