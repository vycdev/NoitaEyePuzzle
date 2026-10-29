import json,pathlib,hashlib
from fields import selected
from support_tight import run
from study import OLD,ROOT
# Positive and negative tests: max openings at one, with distinct first labels.
pos=[[0,0]+[0]*14 for _ in range(9)]
# Independent finite toy fixture for a feasible common motif, unique first symbols
pos=[[i]+[0]*15 for i in range(9)]
assert not run(pos,2)['zero_proved']
neg=[[i]+[0]*15 for i in range(9)];neg[2]=[2]+[1]*15
assert run(neg,2)['zero_proved']
pin=hashlib.sha256((ROOT/'support_tight.py').read_bytes()).hexdigest()
(ROOT/'SUPPORT_TIGHT_SEAL.json').write_text(json.dumps({'sha256':pin,'fixtures':'PASS','note':'Informed geometry after source-objective inspection; conservative BE mask. Sealed before case scoring.'},indent=2)+'\n')
manifest=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lm_source_prior_margin_20261029/GENERATED_MANIFEST.json').read_text());out={}
for rec in manifest['files']:
 if not rec['path'].startswith('generated/case_'):continue
 p=OLD/pathlib.Path(rec['path']).name;_,v=selected(p,{'truth'}); x=v['truth'];A=6 if p.stem.startswith('case_212000') else 4
 out[p.stem]=run(x,A)
(ROOT/'generated'/'support_tight.json').write_text(json.dumps(out)+'\n')
print(json.dumps({'total':len(out),'zero_proved':sum(x['zero_proved'] for x in out.values()),'unresolved':[k for k,v in out.items() if not v['zero_proved']]}))
