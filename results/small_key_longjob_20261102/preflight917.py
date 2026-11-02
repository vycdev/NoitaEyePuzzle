from common917 import *
from adversaries917 import *
checkpoint('stage1_builder_preflight_before');t=time.monotonic()
rows=[]
for A in [27,30]:
 for kind in ['DICTIONARY','REFRAIN','NUMBERS','MARKOV']:
  for i in range(64):
   pt=structured(A,kind,917050000+A*10000+i);validate_plan(pt,A)
  rows.append(dict(A=A,kind=kind,valid=64));print(rows[-1],flush=True)
write(R/'BUILDER_CHECK.json',dict(rows=rows,all_pass=True,seconds=time.monotonic()-t));charge('stage1_builder_preflight',time.monotonic()-t);checkpoint('stage1_builder_preflight_complete')
