"""Reproduce the pre-draw protocol seal or seal completed pilot outputs."""
import datetime,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sys.argv[1]=='freeze':
 assert json.loads((P/'PREPARATION.json').read_text())['status']=='PASS'
 assert json.loads((P/'ANALYSIS_REHEARSAL.json').read_text())['pass']
 q=json.loads((P/'FREEZE.json').read_text());q['freeze_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
 for x in q['pins']:x['sha256']=sha(ROOT/x['path'])
 for x in q['books']:assert sha(Path(x['path']))==x['sha256']
 (P/'FREEZE.json').write_text(json.dumps(q,indent=2)+'\n');(P/'FREEZE.sha256').write_text(sha(P/'FREEZE.json')+'  FREEZE.json\n')
elif sys.argv[1]=='pilot':
 files=[]
 for name in ['pilot_jobs.json','pilot_packets.jsonl','pilot_scores.jsonl']:
  p=P/'generated'/name;files.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)})
 (P/'PILOT_SEAL.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':files},indent=2)+'\n')
else:raise ValueError('choose freeze or pilot')
