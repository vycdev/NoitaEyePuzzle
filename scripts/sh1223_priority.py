"""Prioritize already-powered variants after the pilot-boundary scheduler fix."""
from sh1223_gate import *
def main():
 clock('priority_gate_start');boundary=R/'CONTROLLER_BOUNDARY1223.json'
 if boundary.exists():assert read(boundary)['all_numerical_children_reaped']
 else:assert (R/'TAIL1223.json').exists()or(R/'CONTROLLER_EXIT1223.json').exists(),'ACTIVE_CONTROLLER_HAS_NOT_FINISHED'
 live=collections.Counter()
 for line in (G/'logs/runtime_CHILDREN1223.jsonl').read_text().splitlines():
  event_row=json.loads(line);live[event_row['pid']]+=1 if event_row['action']=='launch'else-1
 assert all(v==0 for v in live.values()),'NUMERICAL_CHILD_STILL_ACTIVE'
 cases=[]
 for path in R.glob('PILOT1223_*.json'):
  number=int(path.stem.rsplit('_',1)[1])
  for row in read(path)['rows']:
   if row['POWERED']and not(R/('GATE1223_'+row['name']+'.json')).exists():cases.append((min(3600,8*max(x['seconds']for x in row['plants'])),number,row['name']))
 for cap,number,name in sorted(cases):
  if freeze_gate(number,name):
   result=gate(name)
   if result['status']=='PASS':freeze_eye(name);eye(name)
 clock('priority_gate_complete');checkpoint('priority fresh owner gate and qualified Eye opportunities complete')
if __name__=='__main__':main()
