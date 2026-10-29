import json,hashlib
import pipeline_234_v2 as P
from pathlib import Path
P.clock('clean regeneration before')
for x in json.loads((P.O/'PIPELINE_SEAL_V2.json').read_text())['files']:assert P.pin(x['path'])==x
for x in json.loads((P.O/'CLOSED_OUTPUT_SEAL_V2.json').read_text())['files']:assert P.pin(x['path'])==x
jobs=json.loads((P.O/'PROTOCOL_V2.json').read_text())['main_jobs'];qs=P.node(jobs,'clean_replay_v2')
with (P.G/'clean_replay_v2_scores.jsonl').open('x') as f:
 for q in qs:f.write(json.dumps(P.score(q),allow_nan=True)+'\n')
def compare(a,b):
 a=P.G/a;b=P.G/b;h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();return dict(equal=h(a)==h(b),sha256=h(a),bytes=a.stat().st_size)
r={'packets':compare('main_v2_packets.jsonl','clean_replay_v2_packets.jsonl'),'scores':compare('main_v2_scores.jsonl','clean_replay_v2_scores.jsonl')};assert all(x['equal'] for x in r.values());P.dump(P.O/'CLEAN_REGENERATION_V2.json',dict(status='PASS',groups=256,records=512,comparisons=r));P.clock('clean regeneration checkpoint')
