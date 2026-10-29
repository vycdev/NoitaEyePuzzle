import json
from pathlib import Path
p=Path(__file__).resolve().parent;g=p/'generated';x=json.loads((g/'screen_rendered.json').read_text());cells={}
for name,c in x['cells'].items():
 c=dict(c);c['offset_witnesses']=[{k:v for k,v in w.items() if k!='passages'} for w in c['offset_witnesses']];cells[name]=c
out={'cells':cells,'language':x['language'],'note':'Full passage witnesses and per-pair offset sets are in the sealed generated screen_rendered.json and screen_scores.json. n=16 central95 is sample min/max, not a confidence interval.'};(p/'SCREEN_COMPACT.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
