import json,pathlib,hashlib
from fields import selected
from support_informed import certificates,tests
from study import OLD,ROOT
tests(); manifest=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/lm_source_prior_margin_20261029/GENERATED_MANIFEST.json').read_text());out={}
for rec in manifest['files']:
 if not rec['path'].startswith('generated/case_'):continue
 p=OLD/pathlib.Path(rec['path']).name; _,v=selected(p,{'truth'}); text=v['truth']; assert list(map(len,text))==[13,14,16,13,18,16,16,16,15];out[p.stem]=certificates(text)
(ROOT/'generated'/'support.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'total':len(out),'zero_proved':sum(x['zero_proved'] for x in out.values()),'unresolved':[k for k,v in out.items() if not v['zero_proved']]}))
