from counters import direct,scan,packet,summary
from itertools import product
from fractions import Fraction
import json
n=0
for length in range(1,13):
 for bits in product(range(2),repeat=length):
  a=[0]+[0]*length;b=[0]+[1-x for x in bits]
  d,x=direct(a,b);dd,y,r=scan(a,b);assert (d,x)==(dd,y)
  for l,h in r: assert all(x[k-1]==1 for k in range(l,h+1)) and (l==1 or x[l-2]!=1) and (h==64 or x[h]!=1)
  n+=1
for length in (13,17):
 a=[0,0]+[0]*64;b=[0,1]+[0]*length+[1]*(64-length)
 d,x,r=scan(a,b);assert r==[[1,length]]
 b[2+length//2]=1; assert max(h-l+1 for l,h in scan(a,b)[2])<length
# Includes trailing lag64 run and no-prefix / no-mismatch / empty opportunities.
a=[0,0]+[1]*63+[0];b=[0,1]+[0]*64
assert scan(a,b)[2]==[[64,64]]
assert all(v is None for v in direct([0],[1])[1])
assert all(v is None for v in direct([0],[0])[1])
q=packet([[0,0],[0,1]]);z=summary(q);assert z['S2'] is None and z['E8'] is None and z['RF'] is None
assert summary(packet([[0,0,1],[0,1,2]]))['S2']==0
print(json.dumps({'binary_masks':n,'lag64':True,'planted13_17':True,'zero_undefined':True}))
# Exercise production record, validation, table and intervals on 336 full-shaped rows.
import random,copy
from pipeline import record,validate,tables,interval
rng=random.Random(296000000)
inputs=[]
for stage,groups,arms in [('development',8,['TB3','K1W4','K1W8','K1W12','K2W4','K2W8','K2W12','K4W4','K4W8','K4W12','TB8','SP0']),('screen',16,['TB3','K1W8','K2W8']),('calibration',32,['TB3','K1W8','K2W8']),('pilot',32,['TB3','K1W8','K2W8'])]:
 for g in range(groups):
  for arm in arms:
   lengths=[98,102,117,101,136,123,118,119,113]
   messages=[[0]+[rng.randrange(4) for _ in range(n-1)] for n in lengths]
   inputs.append(({'stage':stage,'trial':g,'arm':arm,'language':['en','fi'][g%2]},messages))
records=[record(*x) for x in inputs];assert len(records)==336 and validate(records,inputs)==336
T=tables(records);assert len(T)==63 and interval(0,4)[0]==0 and interval(4,4)[1]==1
for mode in ('missing','duplicate','truncated','lag','denominator','run','stage','semantic_rehash'):
 broken=copy.deepcopy(records)
 if mode=='missing':broken.pop()
 elif mode=='duplicate':broken[0]=copy.deepcopy(broken[1])
 elif mode=='truncated':broken[0]['sufficient']['counts'].pop()
 elif mode in ('lag','semantic_rehash'):broken[0]['sufficient']['counts'][0]+=1
 elif mode=='denominator':broken[0]['sufficient']['opportunities'][0]+=1
 elif mode=='run':broken[0]['sufficient']['runs']['13']=1
 elif mode=='stage':broken[0]['identity']['stage']='pilot'
 try:validate(broken,inputs)
 except (AssertionError,IndexError,KeyError):pass
 else:raise AssertionError(mode)
print(json.dumps({'full_shaped_rows':len(records),'tables':len(T),'corruptions_rejected':8,'event_interval_boundaries':True}))
# Exercise actual serialized exporter and clean table implementation, including intervention routes.
from pathlib import Path
from pipeline import export,load,paired
from clean_rebuild import rebuild,compare
from counters import run_bits
from scipy.stats import beta
P=Path('results/sparse_chart_saved_lag_census_20261029/generated');P.mkdir(exist_ok=True)
assert run_bits([1,1,None,1,0,1])==[[1,2],[4,4],[6,6]]
export(records,P/'fixture_records.jsonl');disk=load(P/'fixture_records.jsonl');assert validate(disk,inputs)==336
compare(tables(disk),rebuild(disk));assert len(paired(disk))==176
for n in (4,8,16):
 for k in range(n+1):
  lo,hi=interval(k,n)
  if k:assert abs(beta.cdf(lo,k,n-k+1)-.025)<1e-12
  if k<n:assert abs(beta.cdf(hi,k+1,n-k)-.975)<1e-12
# The actual finalizer detects 13 and 17 runs and changed lag occupancy.
base=[[0,1]+[1]*64,[0,0]+[2]*64]+[[i+5]*66 for i in range(7)]
m={'stage':'plant','trial':0,'arm':'TB3','language':'en'}
b=record(m,base);T0=tables([b]);assert next(x for x in T0 if x['language']=='en')['event13']==0
for n in (13,17):
 p=copy.deepcopy(base);p[1][2:2+n]=p[0][2:2+n];r=record(m,p);T1=tables([r]);x=next(x for x in T1 if x['language']=='en');assert x['event13']==1 and x['marginals']['Lmax']['max']==n and x['lag_counts'][:n]!=T0[0]['lag_counts'][:n];compare(T1,rebuild([r]))
print(json.dumps({'export_reload':336,'clean_table_comparison':63,'interrupted_opportunity':True,'actual_finalizer_13_17_and_lag_plant':True,'clopper_pearson_equations':True}))
from clean_rebuild import independent_pairs
from report_tables import render
import hashlib,csv
compare(paired(disk),independent_pairs(disk))
render(tables(disk),P/'fixture_tables.csv')
with (P/'fixture_tables.csv').open() as f: assert len(list(csv.DictReader(f)))==63
altered=copy.deepcopy(disk);altered[0]['sufficient']['counts'][0]+=1;export(altered,P/'rehash_corruption.jsonl');pin=hashlib.sha256((P/'rehash_corruption.jsonl').read_bytes()).hexdigest();assert len(pin)==64
try:validate(load(P/'rehash_corruption.jsonl'),inputs)
except AssertionError:pass
else:raise AssertionError('rehashed semantic corruption accepted')
print(json.dumps({'actual_report_rows':63,'paired_rebuild_rows':176,'rehash_semantic_corruption_rejected':True}))
from historical_compare import compare_scalars
r=records[0];v=r['derived']['S2'];good,bad,paths=compare_scalars({'S2':v,'E8':0.0},r['derived']);assert 'S2' in good and 'S2' in paths
_,bad,_=compare_scalars({'S2':v+1},r['derived']);assert bad==[('S2',v+1,float(v))]
_,bad,_=compare_scalars({},r['derived']);assert not bad
print(json.dumps({'actual_comparator_fixture':True,'mismatch_and_missing_routes':True}))
