import json,copy
from pathlib import Path
from exporter import export,read_checked,finalize
p=[json.loads(x) for x in open('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029/generated/pilot_packets.jsonl')][:16]
r=[json.loads(x) for x in open('generated/pilot8_v2.jsonl')];d=Path('generated/export_tests');d.mkdir(exist_ok=True);dest=d/'rows.jsonl'
for k in range(4):
 cases=copy.deepcopy(r)
 if k==1:cases=cases[:-1]
 if k==2:cases[-1]=cases[0]
 if k==3:cases[0]['b']+=1
 pin=export(cases,dest)
 try:out=read_checked(dest,pin,p,full=k==3)
 except (AssertionError,ValueError,KeyError,json.JSONDecodeError):assert k!=0
 else:assert k==0;assert finalize(out)['n']==8
pin=export(r,dest);dest.write_bytes(dest.read_bytes()[:-10])
try:read_checked(dest,pin,p)
except (ValueError,AssertionError,json.JSONDecodeError):pass
else:raise AssertionError('truncation accepted')
print(json.dumps({'status':'PASS','actual_exporter':['valid','missing','duplicate','valid-hash altered b','truncated'],'actual_finalizer':'eight balanced pairs'}))
