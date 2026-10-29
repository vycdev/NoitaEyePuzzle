import json,pathlib,time
from streaming import all_records
from independent import records
p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl')
checks=[];t=time.monotonic()
for line in p.open():
 q=json.loads(line)
 if q['id']!='TB3' or q.get('control',False):continue
 a=all_records(q['S']);b=records(q['H']);missing=[x for x in b if x not in a];extra=[x for x in a if x not in b]
 checks.append(dict(trial=q['trial'],actual=len(a),expected=len(b),missing=len(missing),extra=len(extra)))
 if a!=b:raise AssertionError((checks[-1],missing[:1],extra[:1]))
 if len(checks)==8:break
out=dict(status='PASS',checks=checks,seconds=time.monotonic()-t)
(pathlib.Path(__file__).parent/'STREAM_CHECK.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
