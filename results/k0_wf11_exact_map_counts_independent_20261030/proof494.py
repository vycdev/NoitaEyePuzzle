#!/Users/vycdev/eyeloop/venv/bin/python
import importlib.util,json
from pathlib import Path
p=Path(__file__).parent
spec=importlib.util.spec_from_file_location('audit494',p/'audit494.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
r={}
for A in (26,29):
 read,acts=m.wf(83,A);counts=0
 for a in range(3,A):
  t=[(x-1)%83 for x in acts[a]];inv=[0]*83
  for i,v in enumerate(t):inv[v]=i
  candidate=[(v+1)%83 for v in inv]
  assert all(candidate[read[b]]!=read[a] for b in range(A))
  assert set(candidate)==set(range(83));counts+=1
 r[str(A)]={'legal_inverse_alternatives':counts,'generator_alternatives_legal':True}
print(json.dumps(r,indent=2))
