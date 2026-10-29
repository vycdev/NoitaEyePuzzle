"""Membership and hash seal only after output writers, audit, replay and table are closed."""
import datetime,hashlib,json,pathlib,sys
from finalizer import seal
from pipeline import expected
R=pathlib.Path(__file__).parent;D=pathlib.Path(sys.argv[1])
frozen=json.loads((R/'FROZEN.json').read_text());assert frozen['status']=='FROZEN'
for x in frozen['files']:
 p=R/x['name'];assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']
a=json.loads((D/'main_audit.json').read_text());r=json.loads((D/'main_replay.json').read_text());w=seal(D/'main.jsonl',expected('main'))
assert w['count']==a['physical_packets']==a['independent_run_mask_passages_offsets']==256 and a['independent_six_packets']==r['packets']==64 and r['groups']==8
assert w['sha256']==a['sha256'];json.loads((D/'main_summary.json').read_text())
files=[]
for name in ('main.jsonl','main_writer.json','main_audit.json','main_replay.json','main_summary.json'):
 p=D/name;files.append(dict(name=name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
z=dict(stage='main',status='SEALED',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),membership=w,files=files,frozen_sha256=hashlib.sha256((R/'FROZEN.json').read_bytes()).hexdigest())
with (D/'OUTPUT_SEAL.json').open('x') as f:json.dump(z,f,indent=2);f.write('\n')
print('sealed',w['count'],w['sha256'])
