"""Reproduce frozen pilot/main into a fresh owned destination, at any later date."""
import datetime,hashlib,json,sys
from pathlib import Path
sys.dont_write_bytecode=True
import study342 as s
s.START=datetime.datetime.now(datetime.timezone.utc)
s.clock=lambda stage: print(stage,flush=True)
s.check_seal();original=s.GEN;fresh=original/'reproduction';
if fresh.exists():raise FileExistsError('reproduction destination must not exist; use a clean generated directory')
fresh.mkdir();s.GEN=fresh;p=json.loads((s.OUT/'PROTOCOL.json').read_text());out={}
for stage,key in [('pilot','pilot_ids'),('main','main_ids')]:
 ids=p[key];path=s.generate(ids,stage);got,scores,table,det,tp,rp=s.finalizer(path,ids,stage)
 expected=json.loads((s.OUT/('PILOT_ROWS.json' if stage=='pilot' else 'MAIN_ROWS.json')).read_text());assert s.safe(table)==expected
 seal=json.loads((s.OUT/('PILOT_SEAL.json' if stage=='pilot' else 'MAIN_SEAL.json')).read_text())
 for item in seal['files']:
  name=Path(item['path']).name
  candidate=path if name==stage+'_packets.jsonl' else fresh/(stage+'_scores.json') if name==stage+'_scores.json' else tp if name in ('MAIN_ROWS.json','pilot_table.json') else rp if name in ('MAIN_REPORT.md','pilot_report.md') else None
  if candidate is not None:
   data=candidate.read_bytes();assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256'],name
 if stage=='pilot':assert s.power(ids,scores,1000)==json.loads((s.OUT/'PILOT_GATE.json').read_text())['projection']
 out[stage]={'groups':len(ids),'records':len(got),'physical_null_detector':True,'sealed_outputs_equal':True};print(stage,'passed',flush=True)
s.write(fresh/'REPRODUCTION.json',out)
