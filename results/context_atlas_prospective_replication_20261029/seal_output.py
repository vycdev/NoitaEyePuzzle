import datetime,hashlib,json
from pathlib import Path
P=Path(__file__).parent;g=P/'generated';sel=json.loads((P/'SELECTOR.json').read_text());files=[P/'FREEZE.json',P/'SELECTOR.json',g/'main_jobs.json',g/'main_source.jsonl',g/'main_source.jsonl.closure.json',g/'main/packets.jsonl',g/'main/scores.jsonl',g/'main/COMPLETE.json']
assert json.loads((g/'main/COMPLETE.json').read_text())['packets']==192
out=[]
for f in files:
 raw=f.read_bytes();out.append({'path':str(f.relative_to(P)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
(P/'OUTPUT_SEAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sealed_before_aggregate':True,'files':out},indent=2)+'\n');print('sealed',len(out),'full streams')
