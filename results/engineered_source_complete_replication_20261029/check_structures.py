import json,pathlib,time
from detector import detect
from score import structures
from validate import independent_structure,physical,checks
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl'); out=[];start=time.monotonic()
for line in P.open():
 q=json.loads(line)
 if q['id']!='TB3' or q.get('control',False):continue
 k=dict(q['key'],id=q['id']);physical(k,q['pt'],q['S']);H=detect(q['S']);checks(q['S'],H)
 a=structures(q['S'],H);b=independent_structure(q['S'],H)
 diff={k:[a[k],v] for k,v in b.items() if a[k]!=v}
 if diff:raise AssertionError((q['trial'],diff))
 out.append(dict(trial=q['trial'],fields=b))
 if len(out)==8:break
z=dict(status='PASS',cases=out,seconds=time.monotonic()-start)
(pathlib.Path(__file__).parent/'STRUCTURE_CHECK.json').write_text(json.dumps(z,indent=2)+'\n');print(z)
