#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,datetime
from fractions import Fraction as F
from endpoints692 import stream,literal,as_json
D=pathlib.Path(__file__).parent
h=[dict(i=0,j=1,start=0,end=1,other_start=101,other_end=102,length=1)]
assert stream(h)==literal(h)==(F(101,2),F(10201,4),F(1,2),F(1,4))
h2=[dict(i=0,j=1,start=20,end=22,other_start=20,other_end=22,length=2),dict(i=0,j=1,start=20,end=23,other_start=21,other_end=24,length=3)]
assert stream(h2)==literal(h2) and stream(h2)[:2]==(F(81,4),F(3,16))
assert stream([]) is None and literal([]) is None
for bad in (h+[h[0]], [dict(h[0],end=2)], [dict(h[0],other_start=102,other_end=103)]):
 for f in (stream,literal):
  try:f(bad)
  except ValueError:pass
  else:raise AssertionError('invalid input accepted')
t=json.loads((D/'TARGET_PROJECTION.json').read_text()); assert stream(t['windows'])==literal(t['windows'])
(D/'ENDPOINT_CONTROLS.json').write_text(json.dumps(dict(status='PARTIAL',clock=datetime.datetime.now(datetime.timezone.utc).isoformat(),expected_endpoint_zero_end=as_json(stream(h)),overlap=as_json(stream(h2)),target=as_json(stream(t['windows'])),covered=['endpoints 0 and body end','unequal body lengths','overlap','empty','one passage','malformed','duplicate'],missing=['serialized placement/report path','fault injection','full allocation','resampling consumers','orientation swap','constant variance','zero-corner branches']),indent=2)+'\n')
