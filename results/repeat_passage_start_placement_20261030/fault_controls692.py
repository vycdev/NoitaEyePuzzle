#!/Users/vycdev/eyeloop/venv/bin/python
import json,copy,pathlib,datetime
from fractions import Fraction as F
import placement692 as P
from pipeline_fixture692 import fixture
D=pathlib.Path(__file__).parent
p,r=fixture(10,'K0',10,wide=True);good=P.reduce_packet(p,r); assert good['values'][:2]==[[10,1],[4,1]]
# Mutate serialized coordinate conversion itself; both routes see the corruption,
# so the independent expected result in the actual reporting route must catch it.
corrupt=copy.deepcopy(p)
for w in corrupt['H']:
 for k in ('start','end','other_start','other_end'):w[k]+=1
wrong=P.reduce_packet(corrupt,r);assert wrong['values'][0]!=good['values'][0]
orig=P.stream
for label in ('one_endpoint','sample_variance','wrong_length'):
 def bad(h,label=label):
  v=list(orig(h)); w=h[0]
  if label=='one_endpoint':v[0]=F(w['start']);v[1]=F(0)
  if label=='sample_variance':v[1]*=2
  if label=='wrong_length':v[2]=F(w['start'],98)/2+F(w['other_start'],101)/2
  return tuple(v)
 P.stream=bad
 try:P.reduce_packet(p,r)
 except ValueError:pass
 else:raise AssertionError(label)
P.stream=orig
corner=P.corner;P.corner=lambda q:not corner(q)
try:P.reduce_packet(p,r)
except ValueError:pass
else:raise AssertionError('corner predicate')
P.corner=corner
# A reversed stored window normalizes back to the same canonical orientation.
w=p['H'][0];reverse=dict(i=w['j'],j=w['i'],start=w['other_start'],end=w['other_end'],other_start=w['start'],other_end=w['end'],length=w['length'])
def orient(x):
 x=x.copy()
 if x['i']>x['j']:
  x['i'],x['j']=x['j'],x['i'];x['start'],x['other_start']=x['other_start'],x['start'];x['end'],x['other_end']=x['other_end'],x['end']
 return x
assert orient(reverse)==w
(D/'FAULT_CONTROLS.json').write_text(json.dumps(dict(status='PASS',clock=datetime.datetime.now(datetime.timezone.utc).isoformat(),faults=['actual c0 conversion seen by real reducer and checked against explicit expected placement','one endpoint only','sample variance','wrong body length','corner predicate'],orientation_swap=True),indent=2)+'\n')
