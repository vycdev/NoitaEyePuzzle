print('799_CONTROLS_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
from spec799 import *
from observer799 import observe,probability,legal,canonical
from cnf799 import project
from pipeline799 import *
from validate799 import validate_row,witness
clock('stage2_before_controls')
p=dict(n=6,a=2,k=1,d=1,law='R',lengths=[5,2],prefix=[1],f=3)
cat={};wits={};rows=0
for B,R in banks(p):
 for Us in itertools.product(options(p,B),repeat=p['a']):
  key=(B,R,Us,tuple(range(p['n'])))
  assert legal(p,*key)
  for pt in texts(p):
   assert likelihood(p,pt)==probability(p,pt)>0
   ct=observe(p,*key,pt);flat=sum(ct,());c=canonical(flat);cl=(c[:5],c[5:]);cat.setdefault(cl,set()).add(pt);wits[cl,pt]=key;rows+=1
assert rows==counts(p)['pairs']==288
for ct in cat:assert project(p,ct)==cat[ct]
rival=next((c,len(s)) for c,s in cat.items() if len(s)>1)
mut=[]
for label,kw in [('wrong_delay',dict(wrong_delay=True)),('swapped',dict(swapped=True))]:
 for (ct,pt),key in wits.items():
  if observe(p,*key,pt,**kw)!=ct:
   # Match fixed ciphertext labels by using uncanonical raw ciphertext.
   raw=observe(p,*key,pt)
   assert pt in project(p,raw,key=key)
   assert pt not in project(p,raw,mutant=label,key=key)
   mut.append(dict(mutant=label,detected=True,text=pt,ciphertext=raw));break
 else:raise AssertionError('insensitive '+label)
control_key=next(iter(wits.values()))
empty=observe(p,*control_key,((0,1,0,1,0),(1,0)))
assert not project(p,empty)
double=((0,0,1,2,1),(0,2));assert not project(p,double)
# Contradictory source support is impossible even for otherwise free legal mechanics.
assert not probability(p,((0,1,0,1,0),(1,0)))
# Relaxed source admits a ciphertext with different reset first symbols.
assert project(p,empty,mutant='relaxed_support')
mut.append(dict(mutant='relaxed_support',detected=True))
q={**p,'law':'I','k':2};B,R=banks(q)[0];Us=[options(q,B)[0]]*2
assert legal(q,B,R,Us,list(range(6)))
assert not legal(q,(0,0),(0,0),Us,list(range(6)))
assert not legal(q,B[::-1],R[::-1],Us,list(range(6))) if len(B)>2 else True
assert not legal(q,(0,1),(0,1),Us,list(range(6)))
# A3 reverse traversal cannot be an allowed positive cyclic origin.
q3={**q,'a':3};B3,R3=banks(q3)[0];U3=[options(q3,B3)[0]]*3
assert not legal(q3,B3[::-1],R3[::-1],U3,list(range(6)))
mut.append(dict(mutant='missing_bank_uniqueness',detected=True,admission='separate literal key validator'))
r={**p,'lengths':[5,5]};hi=((0,1,0,0,0),(0,0,0,0,0));lo=((0,1,0,0,0),(0,0,1,1,1))
assert probability(r,hi)>probability(r,lo)>0
assert likelihood(r,hi)==probability(r,hi) and likelihood(r,lo)==probability(r,lo)
# All labels reached via the actual JSON/finalizer/renderer/parser/validator path.
base=dict(controls=True,order=True,inputs=True,complete=True,sensitive=True,timely=True,historical_mismatch=False,confirmed=False,own_mismatch=False,fibres=877,classes=17,empty=860)
changes=[dict(controls=False),dict(order=False),dict(inputs=False),dict(complete=False),dict(sensitive=False),dict(timely=False),dict(historical_mismatch=True,confirmed=True),{}]
labels=[]
for x in changes:
 row={**base,**x};result=roundtrip(row);assert validate_row(row,result);labels.append(result['label'])
assert labels==LABELS
# Every deliberately faulty report consumer must fail independent validation.
for patch,resultpatch in [(dict(complete=False),dict(label='FINITE_EQUIVALENCE')),(dict(classes=17),dict(classes=1)),({},dict(label='RECOVERED'))]:
 row={**base,**patch};bad={**roundtrip(row),**resultpatch}
 try:validate_row(row,bad)
 except AssertionError:mut.append(dict(mutant='cap-as-UNSAT / first-class-as-recovery / count loss',detected=True))
 else:raise AssertionError('faulty consumer accepted')
# C++ constructor/physical/serialized table and independent replay before any pilot.
out,err=run([str(D/'generated/catalogue799'),'6','2','1','1','R','0',str(D/'generated/control.tsv'),'0'])
meta=json.loads(out);assert meta['pairs']==288 and meta['base_keys']==9
seen={}
for line in (D/'generated/control.tsv').read_text().splitlines():
 pair,m,w=line.split('\t');c,t=pair.split('/');ct=tuple(map(int,c));v=tuple(map(int,t));pt=(v[:5],v[5:]);witness(p,ct,pt,w);seen.setdefault((ct[:5],ct[5:]),set()).add(pt)
assert seen==cat
save('CONTROLS.json',dict(passed=True,late_controls=0,labels=labels,mutants=mut,physical_pairs=rows,fibres=len(cat),legal_rival_named_classes=rival[1],adjacent_double_empty=True,delayed_boundary=True,low_positive=str(probability(r,lo)),high_positive=str(probability(r,hi)),zero_probability='0',serialized_table=True,separate_validator=True))
# Final independent code seal, still before historical CNF access.
files=['SPECIFICATION.md','spec799.py','observer799.py','cnf799.py','catalogue799.cpp','pipeline799.py','validate799.py']
save('INDEPENDENT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_historical_cnf=True,files=[dict(path=x,bytes=(D/x).stat().st_size,sha256=sha(D/x)) for x in files]))
clock('stage2_scientific_controls_checkpoint')
