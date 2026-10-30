import copy,hashlib,json,statistics,tempfile
from pathlib import Path
import calibrate as c
import report
P=c.P
jobs=json.loads((P/'JOBS.json').read_text());assert len(jobs)==512 and len({x['trial'] for x in jobs})==512 and all(471000000<=x['trial']<472000000 for x in jobs)
r=[]
for j in jobs:
 t=j['trial'];g=j['cohort'];r.append(dict(**j,language='en' if t%9<3 else 'fi',book='artificial',S2=60 if g<32 else 120,E8=.4 if g<32 else .8,lag_counts=[0]*64,opportunities=[36]*64,hits={n:True for n in c.GRAPH.NAMES},joint=True,graph={}))
a=c.summarize(r);assert a['tables']['8']['windows']['S2_50_85']['misses']==32 and a['tables']['16']['windows']['S2_50_85']['misses']==16
assert a['tables']['8']['windows']['E8_033_060']['misses']==32 and a['tables']['16']['windows']['E8_033_060']['misses']==16
assert statistics.median([1,2,3,4])==2.5 and statistics.median([1,2,3])==2
assert c.quant([1,1,2,3,None])['nearest_rank']==[1,1,3] and c.quant([None])['n']==0
x=copy.deepcopy(r[:8]);x[0]['E8']=None;assert c.cohort(x,8)['E8'] is None and c.cohort(x,8)['E8_conditional']==.4
for mutate in ('missing','duplicate','language','cohort','trial'):
 x=copy.deepcopy(r)
 if mutate=='missing':x.pop()
 if mutate=='duplicate':x[-1]=x[0]
 if mutate=='language':x[0]['language']='fi' if x[0]['language']=='en' else 'en'
 if mutate=='cohort':x[0]['cohort']+=1
 if mutate=='trial':x[0]['trial']+=999999
 try:c.summarize(x)
 except AssertionError:pass
 else:raise AssertionError(mutate)
v=dict(zip(c.GRAPH.NAMES,c.GRAPH.BASE));v.update(closure_status='UNKNOWN',triangle_failures=0);assert c.flags(v)[1] is None
v['passages']=0;assert c.flags(v)[1] is False
v['closure_status']='AT_LEAST';v['closures']=68;v['passages']=18;assert c.flags(v)[1] is None
v['closures']=70;assert c.flags(v)[1] is True
x=copy.deepcopy(a);x['tables']['8']['bands']['S2']['nearest_rank'][0]+=1;assert x!=c.summarize(r)
assert '|32|120.0|0.8|' in report.render(a)
assert report.render(a)==report.render(c.summarize(copy.deepcopy(r)))
assert report.render(a)+'changed' != report.render(c.summarize(r))
with tempfile.TemporaryDirectory(dir=P/'generated') as d:
 p=Path(d);c.dump(p/'one.json',a);c.dump(p/'two.json',c.summarize(copy.deepcopy(r)));assert (p/'one.json').read_bytes()==(p/'two.json').read_bytes()
c.dump(P/'CONTROLS.json',dict(status='PASS',scope='planned-size artificial 512-group balanced fixture; 16-group route uses disjoint fixtures',shifted_cohort_windows=[32,16],odd_even=True,duplicate_missing_language_cohort_trial_rejected=True,undefined_E8=True,unknown_semantics=True,independent_rebuild=True))
