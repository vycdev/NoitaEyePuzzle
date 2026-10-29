import json,copy,math
from fractions import Fraction as F
from aggregate import aggregate,interval,SPECS,FLOORS
r=json.loads(open('results/cohort_v5_stability_20261029/generated/rows.jsonl').readline());r['hits']={k:True for k in FLOORS};r.update(doubles=0,closure_status='EXACT',S2=66,EW_b=SPECS['EW_b']);r['marginals']=[0,0,SPECS['slope'],0]
for k,v in SPECS.items():
 if k not in ('S2','EW_b','slope'):r['rational'][k]=[v.numerator,v.denominator]
r['rational']['C6']=[33,1]
rows=[copy.deepcopy(r) for _ in range(128)]
a=aggregate(rows);assert a['v3'] and a['v5']
for k in FLOORS:
 b=copy.deepcopy(rows)
 for x in b:x['hits'][k]=False
 for x in b[:13]:x['hits'][k]=True
 assert aggregate(b)['flags'][k]
 b[12]['hits'][k]=False;assert not aggregate(b)['flags'][k]
assert interval([None,math.inf,F(1)],F(1))['contains']
assert not interval([None],F(1))['contains']
assert interval([F(227,1000)],F(227,1000))['contains'] and not interval([F(227,1000)],F(15,66))['contains']
assert interval([F(8096,73)],F(8096,73))['contains'] and not interval([F(8096,73)],F('110.9041095890411'))['contains']
flips=0
for i in range(32):
 b=copy.deepcopy(rows)
 for x in b:x['rational']['ratio']=[1,1]
 before=aggregate(rows);after=aggregate(b)
 assert before['v3'] and before['v5'] and after['v3'] and not after['v5'] and [k for k in before['flags'] if before['flags'][k]!=after['flags'][k]]==['ratio'];flips+=1
try:aggregate([{}]);raise AssertionError('corruption accepted')
except (AssertionError,KeyError):pass
json.dump({'all_pass':True,'floor_boundaries':6,'ratio_only_flips':flips,'missing_infinity':True,'e8_boundary':True,'rational_literal_boundary':True},open('results/cohort_v5_stability_20261029/FIXTURES.json','w'),indent=2)
print('fixture pass',flips)
from finalizer import finalize
from pathlib import Path
p=Path('results/cohort_v5_stability_20261029/generated/fixture_export.jsonl')
x={'mode':'stratified_bootstrap','cohort':'x','rep':0,'indices':[0]*128,'result':aggregate(rows)}
valid=[dict(x,mode=m) for m in ('stratified_bootstrap','stratified_subset','unstratified_bootstrap')]
def save(v):p.write_text(''.join(json.dumps(q)+'\n' for q in v))
def rejected():
 try:finalize(p,{'x'},1)
 except (AssertionError,ValueError,KeyError):return True
 return False
save(valid);assert finalize(p,{'x'},1)['status']=='PASS'
save(valid+[valid[0]]);assert rejected()
save(valid[:-1]);assert rejected()
save(valid);p.write_text(p.read_text()[:-8]);assert rejected()
save(valid);v=copy.deepcopy(valid);del v[0]['result']['v3'];save(v);assert rejected()
print('export/finalizer duplicate, missing, truncation and corruption rejected')
z=copy.deepcopy(rows)
for x in z:
 x['S2']=0;x['rational']['E8']=None;x['rational']['F_early']=None;x['rational']['F_late']=None;x['rational']['ratio']=None;x['marginals'][2]=None
assert not aggregate(z)['v3'] and aggregate(z)['intervals']['E8']['missing']==128
z=copy.deepcopy(rows);z[0]['doubles']=1;assert not aggregate(z)['flags']['zero_doubles']
z=copy.deepcopy(rows)
for x in z:x['closure_status']='UNKNOWN'
assert not aggregate(z)['flags']['closures']
print('zero returns, double and UNKNOWN closure fixtures pass')
