#!/usr/bin/env python3
import ast,hashlib,importlib.util,json,math,statistics,sys
from pathlib import Path
P=Path(__file__).resolve().parent; root=Path('/Users/vycdev/code'); r1=root/'NoitaEyePuzzle'; r2=root/'NoitaEyePuzzle-lane2'; r13=root/'NoitaEyePuzzle-lane13'
sys.dont_write_bytecode=True

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin(p,digest):
    assert sha(p)==digest,(str(p),sha(p),digest)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def load(name,p):
    spec=importlib.util.spec_from_file_location(name,p); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
pins=[]
onset=r1/'results/return_onset_20261029/onset.py'; pins.append(pin(onset,'83a5a90e4bd4341fe314ce6ebbddc8c2ac1b98dd27372c099dbb2335aba40b1c'))
manifest=json.loads((r13/'results/tc_key_regime_audit_20261029/GENERATED_MANIFEST.json').read_text())
for item in manifest['files'][1:]: pins.append(pin(r13/item['path'],item['sha256']))
shape=r2/'results/tc_lag_profile_20261029/shape.py'; pins.append({'path':str(shape),'bytes':shape.stat().st_size,'sha256':sha(shape),'authentication':'source snapshot; no shape.py hash in supplied receipts'})
protocol=r2/'results/tc_lag_profile_20261029/PROTOCOL.json'; pins.append(pin(protocol,(r2/'results/tc_lag_profile_20261029/PROTOCOL.sha256').read_text().strip()))
# Copy exact helper bytes and extract only the lag function, never module top-level.
for name,src in [('onset_runtime.py',onset),('shape_runtime.py',shape)]: (P/'generated'/name).write_bytes(src.read_bytes())
source=(r13/'results/tc_key_regime_audit_20261029/step139_audit.py').read_text(); tree=ast.parse(source); fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='lag'); adapter=ast.unparse(ast.Module(body=[fn],type_ignores=[]))+'\n'; (P/'generated/step139_lag_adapter.py').write_text(adapter)
for f in ['onset_runtime.py','shape_runtime.py','step139_lag_adapter.py']:pins.append({'path':'generated/'+f,'sha256':sha(P/'generated'/f),'bytes':(P/'generated'/f).stat().st_size})
(P/'INPUT_RUNTIME_PINS.json').write_text(json.dumps(pins,indent=2)+'\n')
o=load('oracle',P/'step145_oracle.py'); a=load('onset',P/'generated/onset_runtime.py'); sh=load('shape',P/'generated/shape_runtime.py'); lag=load('lag139',P/'generated/step139_lag_adapter.py')
fixtures=json.loads((P/'FIXTURE_EXPECTATIONS.json').read_text()); comparisons=[]
def compare(name,bodies):
    pairs=[(bodies[i],bodies[j]) for i in range(len(bodies)) for j in range(i+1,len(bodies))]; m=o.metrics(pairs); got=a.recount(bodies); c,op=lag.lag(bodies)
    assert got['lag_counts']==m['returns']==c and got['opportunities']==m['opportunities']==op and got['S2']==m['S2']
    for k in ('E8','P8'):
        expected=None if m[k] is None else float(o.Fraction(m[k])); assert got[k]==expected,(name,k,got[k],expected)
    first=[]
    for pair in got['pairs']:
        z=o.direct(bodies[pair['i']],bodies[pair['j']]); hits=[i+1 for i,v in enumerate(z[2]) if v]; onset=next((k for k in hits if k<=32),None)
        assert pair['s']==z[0] and pair['hits']==hits and pair['onset']==onset
        if onset is not None:first.append(onset)
    assert got['pairs_with_returns']==m['P8_denominator'] and got['median_onset']==(statistics.median(first) if first else None)
    assert len(got['pairs'])==m['eligible_pairs']; assert got['bins']==[sum(c[l-1:h]) for l,h in a.BINS]
    comparisons.append({'fixture':name,'bodies':len(bodies),'eligible':m['eligible_pairs'],'S2':m['S2'],'E8':m['E8'],'P8':m['P8'],'status':'PASS'})
for f in fixtures['fixtures']:
    p=[f['body_a'],f['body_b']]; compare(f['name'],p)
    if f['expected_d'] is not None:
        # Eight identical copies of A, one B: exactly eight A/B pairs, all other pairs no fork.
        nine=[p[0]]*8+[p[1]]; m=o.metrics([(p[0],p[1])]); n=o.metrics([(nine[i],nine[j]) for i in range(9) for j in range(i+1,9)])
        assert n['eligible_pairs']==8 and n['S2']==8*m['S2'] and n['returns']==[8*x for x in m['returns']] and n['opportunities']==[8*x for x in m['opportunities']]
        compare(f['name']+'_nine',nine)
compare('multi_body',fixtures['multi_body']['bodies'])
expect=json.loads((P/'SHAPE_EXPECTATIONS.json').read_text()); opp=expect['opportunities']
for name,counts in [('template',[14,31,62,124,0]),('published',[4,11,17,34,17]),('scaled',[8,22,34,68,34]),('fifth',[4,11,17,34,0]),('empty',[0,0,0,0,1])]:
    x=sh.calculate(counts,opp); y=expect[{'scaled':'common_count_scaling','fifth':'fifth_bin_only'}.get(name,name)]; assert x['inside']==y['inside'] and (x['shape']==sh.EMPTY if y['D66'] is None else abs(x['shape']-y['D66'])<1e-9)
    weights=[opp[0]*14/31,*opp[1:4]]; probs=[w/sum(weights) for w in weights]; early=counts[0]/opp[0]; mid=sum(counts[1:4])/sum(opp[1:4]); late=counts[3]/opp[3]; near=sum(counts[1:3])/sum(opp[1:3])
    assert x['counts']==counts[:4] and x['opportunities']==opp[:4] and x['primary_returns']==sum(counts[:4])
    assert all(abs(u-v)<1e-12 for u,v in zip(x['template_probabilities'],probs))
    assert x['R_early']==(early/mid if mid else None) and x['R_flat']==(late/near if near else None)
for i,k in enumerate([1,4,5,8,9,16,17,32,33,64]):
    c=[0]*64;c[k-1]=1; x=sh.from_lags(c,[1]*64); idx=[0,0,1,1,2,2,3,3,4,4][i]; assert x['counts']==[int(j==idx) for j in range(4)]
try:sh.calculate([0]*4,[0,144,288,576]);raise RuntimeError('invalid accepted')
except AssertionError:pass
out={'status':'PASS','fixtures':comparisons,'shape':'PASS','empty_translation':'independent undefined -> production EMPTY=1000000, inside false','shape_primary_only':'four bins validated; fifth ignored','restrictions':'shape needs positive opportunities in each primary bin; no value for invalid input','production_region':sh.REGION}
(P/'COMPARISONS.json').write_text(json.dumps(out,indent=2)+'\n');print('comparison PASS',len(comparisons))
