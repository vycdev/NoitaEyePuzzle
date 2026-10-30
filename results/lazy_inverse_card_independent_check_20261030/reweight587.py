import json
from pathlib import Path
from fractions import Fraction
from evaluate587 import evaluate
from weights587 import weight
r=Path(__file__).parent;g=r/'generated';dst=g/'corrected';dst.mkdir(exist_ok=False)
for tag in range(463000000,463000012):
 p=json.loads((g/'inputs'/f'packet{tag}.input.json').read_text());x=evaluate(p,g/'suite'/f'{tag}.0.raw');y=evaluate(p,g/'suite'/f'{tag}.1.raw',weight)
 assert x==y
 old=json.loads((g/'suite'/f'{tag}.json').read_text())
 assert x['posterior']==old['posterior'] and x['centres']==old['centres']
 assert all(Fraction(x['key_masses'][k])==6*Fraction(v) for k,v in old['key_masses'].items())
 (dst/f'{tag}.json').write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
 print(tag,x['positive_classes'],flush=True)
