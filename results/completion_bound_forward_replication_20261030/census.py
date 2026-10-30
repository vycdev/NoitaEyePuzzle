#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,sys,time
from fractions import Fraction
from pilot import carrier
from n83 import compact
sys.set_int_max_str_digits(0)
root=pathlib.Path(__file__).parent
spec=json.loads((root/'SPECIFICATIONS.json').read_text())['main']
old=json.loads(pathlib.Path('results/finite_cap_completion_success_bound_20261030/CENSUS.json').read_text())['carriers']
t=time.monotonic(); records=[]; mismatches=[]
for s,p in zip(spec,old):
    print('starting',s['name'],flush=True)
    r=carrier(s,root/'generated'/('law_'+s['name']+'.json'))
    (root/'generated'/('cells_'+s['name']+'.json')).write_text(json.dumps([{k:str(v) if isinstance(v,Fraction) else v for k,v in c.items()} for c in r['cells']],indent=2)+'\n')
    for own,previous in zip(r['cells'],p['comparisons']):
        for k,v in own.items():
            actual=compact(v) if isinstance(v,Fraction) else v
            if actual!=previous[k]: mismatches.append({'name':s['name'],'h':own['h'],'C':own['C'],'field':k,'own':actual,'producer':previous[k]})
    records.append({'name':s['name'],'seconds':r['elapsed_seconds'],'informative':sum(x['certified_conditional_upper'] is not None and x['certified_conditional_upper']<1 for x in r['cells']),'cells':[{k:compact(v) if isinstance(v,Fraction) else v for k,v in x.items()} for x in r['cells']]})
    (root/'generated'/'census_progress.json').write_text(json.dumps({'records':records,'mismatches':mismatches},indent=2)+'\n')
print('completed',len(records)*9,'informative',sum(x['informative'] for x in records),'mismatches',len(mismatches),'seconds',time.monotonic()-t,flush=True)
