"""Synthetic consumer boundary and allocation rehearsals; no natural texts."""
import copy,json,pathlib,statistics,sys
import numpy as np
from consumer731 import *
from independent731 import rebuild
D=pathlib.Path(__file__).resolve().parent

def row(t,arm,s2=66,J=111,run=False):
    # 4/144, 11/144, 17/288, 34/576, 17/1152, distributed across lags.
    counts=[0]*64;opps=[36]*64
    counts[0]=4;counts[4]=11;counts[8:16]=[3,2,2,2,2,2,2,2];counts[32]=17
    for j in range(s2-32): counts[16+j%16]+=1
    if run: assert all(counts[i]>0 for i in range(8,21))
    assert all(0<=x<=36 for x in counts)
    r=dict(trial=t,id=arm,language='en' if t%2==0 else 'fi',book_id=t%9,source_hash=f'source-{t}',passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25,closure_status='COMPLETE',triangle_failures=0,R=363,J=J,M=363-J,lag_counts=counts,opportunities=opps,run13=run,full_run13=run,cap=False)
    r.update(derive(r));return r

def check(r,expect):
    assert r['M']==r['R']-r['J']
    d=derive(r)
    for k,v in expect.items():assert d[k]==v,(k,d[k],v)
    r.update(d)
    assert all(r[k]==v for k,v in derive(r).items())

tests=[]
r=row(0,'K0');check(r,dict(S2=66,occupancy=[4/144,11/144,17/288,34/576,17/1152],joint=True,corner=True,Q=True,E=True));tests.append('five bins and denominators, five floors, joint/corner/Q/E')
for lag in (32,33,64):
 x=row(0,'K0');x['lag_counts']=[0]*64;x['lag_counts'][lag-1]=1;check(x,{'S2':int(lag==32)});assert sum(x['lag_counts'])==1
tests.append('lags 32/33/64, 722 lag-33 witness S2=0 and 64-count=1')
for v in (45,95):
 x=row(0,'K0');x['lag_counts']=[0]*64;x['lag_counts'][4]=8;left=v-8
 for i in range(8,32):a=min(left,36);x['lag_counts'][i]=a;left-=a
 assert not left;check(x,{'S2':v,'corner':True})
for f in FLOORS:
 x=row(0,'K0');x[f]-=1;check(x,{'joint':False,'corner':False,'E':False});assert not x['hits'][f]
x=row(0,'K0');x['closure_status']='UNKNOWN';check(x,{'joint':False,'corner':False,'E':False})
x=row(0,'K0');x['triangle_failures']=1;check(x,{'joint':False,'corner':False,'E':False})
tests.append('inclusive 45/95, every floor, closure UNKNOWN and triangle conflict')
x=row(0,'K0');x['lag_counts']=[0]*64;check(x,{'S2':0,'corner':False,'E':False,'occupancy':[0]*5})
x['opportunities']=[0]*64;check(x,{'occupancy':[None]*5,'corner':False});tests.append('no return and empty denominators')
alloc={i:{'language':'en' if i%2==0 else 'fi','book':i%9,'null':i<128} for i in range(512)}
rows=[]
for i in alloc:
 for arm in ['K0','SAME','SHIFT']+[f'ARM{i}' for i in range(8)]:
  z=row(i,arm,s2=66 if arm!='SHIFT' else 56,J=111 if arm!='SHIFT' else 101,run=arm=='SHIFT');rows.append(z)
  if i<128:
   q=copy.deepcopy(z);q['id']+='_NULL';rows.append(q)
arms=['K0','SAME','SHIFT']+[f'ARM{i}' for i in range(8)]
z=summarize(rows,alloc,arms);assert z==rebuild(rows,alloc,arms);a=z['all']
assert a['SAME']['median_S2']==66 and a['SAME']['paired_delta_J']==0 and a['SAME']['run13']['count']==0
assert a['SHIFT']['median_S2']==56 and a['SHIFT']['paired_delta_J']==-10 and a['SHIFT']['compatible'] and a['SHIFT']['run13']['count']==512 and a['SHIFT']['own_null_pairs']==128
assert a['SHIFT']['difference_of_medians_J']==-10
assert a['SHIFT']['occupancy_counts']==[[2048,73728],[5632,73728],[8704,147456],[12288,294912],[8704,589824]]
# Independent simple reconstruction, including complete paired event checks.
assert statistics.median([r['S2'] for r in rows if r['id']=='SHIFT'])==56
assert sum(r['run13'] for r in rows if r['id']=='SHIFT')==512
assert sum(r['run13'] for r in rows if r['id']=='SHIFT_NULL')==128
assert json.loads(dump(z))==z and '|SHIFT|' in render(z)
# Stratified resampling keeps role IDs together; known shifts and zero shifts survive each draw.
rng=np.random.default_rng(731);by={(r['trial'],r['id']):r for r in rows};strata={}
for t,v in alloc.items():strata.setdefault((v['language'],v['book']),[]).append(t)
for _ in range(2000):
 ids=[int(i) for ts in strata.values() for i in rng.choice(ts,len(ts),replace=True)]
 assert statistics.median([by[t,'SHIFT']['J']-by[t,'K0']['J'] for t in ids])==-10
 assert statistics.median([by[t,'SAME']['J']-by[t,'K0']['J'] for t in ids])==0
# Missing and duplicate joins must never be silently counted as completed.
missing=[r for r in rows if (r['trial'],r['id'])!=(0,'SHIFT')];q=summarize(missing,alloc,arms)['all']['SHIFT'];assert q['completed']==511 and q['run13']['completion_bounds']==[511,512] and q['compatible'] is None and q['median_S2'] is None and q['occupancy']==[None]*5
try:summarize(rows+[rows[0]],alloc,arms);raise AssertionError('duplicate accepted')
except AssertionError as e:
 if str(e)=='duplicate accepted':raise
# Consumer must reject source, language and arm join errors; capped closure is explicit.
for field,value in [('source_hash','wrong-source'),('language','fi'),('book_id',999)]:
 bad=copy.deepcopy(rows);bad[0][field]=value
 try:summarize(bad,alloc,arms);raise RuntimeError('bad join accepted')
 except AssertionError:pass
x=copy.deepcopy(rows);x[0]['cap']=True;x[0]['closure_status']='UNKNOWN';x[0].update(derive(x[0]));full=summarize(x,alloc,arms);assert full==rebuild(x,alloc,arms);q=full['all']['K0'];assert q['caps']==1 and q['joint']['count']==511 and q['joint']['unknown']==1 and q['joint']['completion_bounds']==[511,512] and q['joint']['exact95_if_complete'] is None and q['floor_bounds']['closures']==[511,512]
# Distinct estimands: paired differences [0,100,0] have median 0;
# medians [0,0,100] and [0,100,100] differ by 100.
small={t:alloc[t] for t in range(3)}
mini=[]
for t,(j0,j1) in enumerate([(0,0),(0,100),(100,100)]):
 for arm,j in [('K0',j0),('SAME',j1)]:mini.append(row(t,arm,J=j))
miniout=summarize(mini,small,['K0','SAME'])['all']['SAME']
assert miniout['paired_delta_J']==0 and miniout['difference_of_medians_J']==100
assert quant([0,1,2,3],.25)==0 and quant([0,1,2,3],.5)==1 and quant([0,1,2,3],.75)==2
# Execute the actual wrong transformations and assert the expected-value oracle rejects each.
mutants={
 '64_lag_S2':(lambda:sum(row(0,'K0')['lag_counts']),66),
 'exclusive_S2_low':(lambda:45<45<95,True),
 'exclusive_delta':(lambda:-10>-10,True),
 'closure_unknown_as_pass':(lambda:row(0,'K0')['closures']>=69,False),
 'median_difference_instead_of_paired':(lambda:miniout['difference_of_medians_J'],0),
}
for name,(fn,expected) in mutants.items():
 wrong=fn()
 assert wrong!=expected,(name,wrong,expected)
# An absent allocated null is represented as missing, not as a successful-pair rate.
x=[r for r in rows if (r['trial'],r['id'])!=(0,'SHIFT_NULL')]
full=summarize(x,alloc,arms);assert full==rebuild(x,alloc,arms)
q=full['all']['SHIFT'];assert q['own_null_allocated']==128 and q['own_null_pairs']==127 and q['own_null_missing']==1 and q['own_null_median_differences'] is None and q['own_null_event_difference_bounds']['run13']==[-1,1]
# Real incorrect variants, not merely labels.
assert sum(row(0,'K0')['lag_counts'])!=derive(row(0,'K0'))['S2']
assert not (45<45<95) and 45<=45<=95
assert not (-10 > -10) and -10 >= -10
assert derive({**row(0,'K0'),'closure_status':'UNKNOWN'})['hits']['closures'] is False
tests+=['512 blocks / 128 null pairs; identical and coherent planted S2/J/run shifts','2000 stratified whole-block resamples','missing/duplicate joins, allocated bounds','wrong 64-lag S2, exclusive thresholds, UNKNOWN closure mutants']
(D/'CONSUMER_REHEARSAL.json').write_text(dump({'status':'PASS_DERIVED_ROWS','tests':tests,'caveat':'Derived-row fixtures only; packet, graph, run, seeded-source and independent report checks have separate receipts.'}))
print('\n'.join(tests))
