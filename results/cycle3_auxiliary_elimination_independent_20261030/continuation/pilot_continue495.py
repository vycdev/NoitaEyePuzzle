"""Finish unattempted fixed-seed pilot arms without retry; diagnostic, ineligible."""
import sys,json,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from routes495 import *
C=Path(__file__).resolve().parent;P=G/'pilot'; stamp=lambda:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
with (C/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'pilot continuation start','utc':stamp()})+'\n')
# The interrupted supplied-key variant remains UNKNOWN; do not retry that arm.
interrupted={'arm':'variant','status':'UNKNOWN','reason':'interrupted in original pilot before output; elapsed unavailable','cap':180,'packet_sha':sha(P/'1'/'packet.json')}
dump(P/'1'/'variant.json',interrupted)
for i in (2,3):
 for arm in ('baseline','variant'):
  run(P/str(i)/'packet.json',arm,P/str(i)/(arm+'.json'))
outputs=[[sha(P/str(i)/(arm+'.json')) for arm in ('baseline','variant')] for i in range(4)]
dump(C/'PILOT_OUTPUT_SEAL.json',{'utc':stamp(),'outputs':outputs,'interrupted_arm':'case 1 variant UNKNOWN, no retry','qualification':'ineligible: preparation occurred after initial pilot generation'})
# Only after all outputs are sealed, replay keys and grade planted matches.
rows=[]
for i in range(4):
 f=P/str(i);p=json.loads((f/'packet.json').read_text());answer=unpack(json.loads((f/'answer.json').read_text()));pair=[]
 for arm in ('baseline','variant'):
  x=json.loads((f/(arm+'.json')).read_text());valid=x['status']=='SAT' and audit(p,unpack(x['key']));assert x['status']!='SAT' or valid
  pair.append({'arm':arm,'status':x['status'],'valid':bool(valid),'planted_match':bool(valid and unpack(x['key'])==answer),'total':x.get('total'),'variables':x.get('variables'),'clauses':x.get('clauses'),'cnf_sha':x.get('cnf_sha')})
 rows.append(pair)
passed=all(x['status']=='SAT' for x in rows[1]) and all(any(rows[i][j]['status']=='SAT' for i in (2,3)) for j in (0,1)) and all(all(x['status']=='SAT' for x in pair) and pair[0]['variables']>pair[1]['variables'] and pair[0]['clauses']>pair[1]['clauses'] for pair in rows)
dump(C/'PILOT_CONTINUATION.json',{'utc':stamp(),'rows':rows,'engineering_criteria_pass':passed,'gate':'FAIL: supplied-key variant interrupted; preparation was late','main':'NOT_RUN: fixed pilot gate and chronological barrier','note':'No interrupted arm repeated; no alternative seed or cap.'})
with (C/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'pilot continuation sealed and audited','utc':stamp()})+'\n')
print(json.dumps(rows,indent=2))
