import time,json,hashlib
from pathlib import Path
from pipeline import *
clock('pilot start')
assert json.loads((P/'PREFLIGHT.json').read_text())['status']=='PASS'
assert json.loads((P/'REHEARSAL.json').read_text())['status']=='PASS'
ids=json.loads((G/'pilot_ids.json').read_text());start=time.monotonic()
runnode(G/'pilot_ids.json',G/'pilot_packets.jsonl');gen=time.monotonic()-start
start=time.monotonic();make_scores(G/'pilot_packets.jsonl',G/'pilot_scores.jsonl');v=validate(G/'pilot_packets.jsonl',G/'pilot_scores.jsonl',ids);val=time.monotonic()-start
r=aggregate(read(G/'pilot_scores.jsonl'),False);floors={a:r['directional'][a] for a in ARMS[1:]}
remaining=10800-(time.time()-START);forecast=2*(gen+val)*8+1500
ok=all(x['floor_pass'] and not x['missing'] for x in floors.values()) and forecast<remaining
z={'status':'PASS' if ok else 'STOP','validation':v,'floors':floors,'generation_seconds':gen,'validation_seconds':val,'remaining_seconds':remaining,'forecast_seconds':forecast,'forecast':'twice pilot measured generation and scoring/validation times eight plus 1500-second delivery reserve','gate':'resolution and correctness only; no effect threshold'}
dump(P/'PILOT.json',z);clock('pilot checkpoint');assert ok,z
# Final scientific freeze after power, full rehearsal, physical pilot and runtime gates.
files=['source.cjs','tc109.cjs','encoders.cjs','adapter.cjs','physical.py','preflight.py','pipeline.py','rehearsal.py','pilot.py','main.py','audit.py','IDENTITIES_LAW_SEAL.json','PREFLIGHT.json','REHEARSAL.json','PILOT.json']
seal={name:{'sha256':sha(P/name),'bytes':(P/name).stat().st_size} for name in files}
dump(P/'STUDY_SEAL.json',{'status':'PASS','files':seal,'tolerance':{'absolute':1e-9,'relative':1e-10},'bootstrap_replicates':4096,'bootstrap_seed':287900000,'alpha':.01,'holm_arms':['FA16','RA12'],'groups':128,'selection_frozen_before_draw':True,'excludes_eye_arrays':True})
