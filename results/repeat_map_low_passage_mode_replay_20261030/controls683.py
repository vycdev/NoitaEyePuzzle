import json,pathlib,copy,collections,time
from graph683 import recount
from consumer683 import consume,validate,markdown,stats
D=pathlib.Path(__file__).parent
def h(i,j,a,b,n):return dict(i=i,j=j,start=a,end=a+n,other_start=b,other_end=b+n,length=n)
a=h(0,1,0,0,3);b=h(0,1,4,4,3);c=h(1,2,0,0,3)
assert recount([])==(0,0,0,0) and recount([a])==(1,6,3,3)
w=[h(i,j,30,30,30) for i,j in ((0,1),(2,3),(4,5))];assert recount(w[:1])==(1,60,30,30) and recount(w)==(3,180,90,90)
assert recount([a,a])==(2,6,3,3) and recount([a,b])==(2,12,6,6) and recount([a,c])==(2,9,3,6) and recount([a,b,c])==(3,15,6,9)
# Full-size allocation synthetic cohort, all downstream consumer branches and actual mutations.
books=[('en',1400),('fi',7000),('en',1342),('fi',11940),('en',5186),('fi',13691),('fi',13920),('fi',36190),('fi',45046)]
arms=['K0','R_6_3','R_8_0','R_6_2','R_4_3'];rows=[]
for t in range(16384):
 lang,book=books[t%9]; aa=arms if t<4096 else arms[:2]
 for arm in aa:
  k=arms.index(arm); low=(t%4 < (1 if k==0 else 2)); j=0 if low and t%2==0 else (30 if low else 90);p=(0 if j==0 else 1) if low else 3
  rows.append(dict(trial=t,id=arm,language=lang,book=book,source=str(t),P=p,J=j,R=j*2,M=j))
start=time.monotonic();o=consume(rows,4);assert len(rows)==45056
expected={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}
validate(rows,expected)
try:validate(rows[:-1],expected)
except AssertionError:pass
else:raise AssertionError('missing allocated arm row not rejected')
for arm in arms:
 s=o['strata'][arm+'/all']; sub=[r for r in rows if r['id']==arm];assert s['n']==len(sub) and s['L']==sum(r['P']<=2 for r in sub) and s['Z']==sum(r['J']==0 for r in sub)
for arm in arms[1:]:
 p=o['paired'][arm];assert abs(sum(c['contribution'] for c in p['cells'].values())-p['J_mean_loss'])<1e-12
 assert sum(p['mixture']['K0']['weights_counts'])==p['n']
assert o['strata']['K0/all']['J_given_L']['1']['cdf_counts']=={'0':4096}
assert o['strata']['R_6_3/all']['J_given_L']['1']['cdf_counts']=={'0':4096,'30':8192}
assert o['strata']['R_6_3/all']['J_given_L']['0']['cdf_counts']=={'90':8192}
assert o['paired']['R_6_3']['mixture']['K0']['overall_cdf_counts']=={'0':4096,'90':16384}
assert o['paired']['R_6_3']['mixture']['R_6_3']['overall_cdf_counts']=={'0':4096,'30':8192,'90':16384}
assert '|K0/all|' in markdown(o)
# Fixed conditional distributions, different weights switch median. Median differences are nonadditive.
def fixture(vals):return [dict(P=(0 if j==0 else 1) if l else 3,J=j,R=2*j,M=j) for l,j in vals]
x=stats(fixture([(1,0)]*3+[(0,90)]*2));y=stats(fixture([(1,0)]*2+[(0,90)]*3));assert x['J_quantiles']['0.5']==0 and y['J_quantiles']['0.5']==90
assert x['J_given_L']['1']['quantiles']['0.5']==y['J_given_L']['1']['quantiles']['0.5']==0 and x['J_given_L']['0']['quantiles']['0.5']==y['J_given_L']['0']['quantiles']['0.5']==90
# Actual mutants in consumer: alter L or J and compare rendered tables, swap K0/arm roles.
small=rows[:100];base=consume(small,0); mutations={}
for label in ('L','J','role'):
 m=copy.deepcopy(small)
 if label=='L':m[0]['P']=3 if m[0]['P']<=2 else 1
 if label=='J':m[0]['J']+=7;m[0]['R']=2*m[0]['J'];m[0]['M']=m[0]['J']
 if label=='role':m[5]['id'],m[6]['id']=m[6]['id'],m[5]['id']
 mutations[label]=consume(m,0)!=base;assert mutations[label]
for label,mut in [('duplicate',lambda z:z.append(copy.deepcopy(z[0]))),('missing_baseline',lambda z:z.pop(0)),('bad_language',lambda z:z[0].update(language='xx')),('bad_book',lambda z:z[0].update(book=7000)),('broken_identity',lambda z:z[0].update(M=999))]:
 z=copy.deepcopy(small);mut(z)
 try:validate(z)
 except AssertionError:continue
 raise AssertionError(label)
empty=consume([],0);assert all(s['n']==0 and s['J_quantiles']['0.5'] is None for s in empty['strata'].values())
# Non-additive medians: med(A-B)=0 versus med(A)-med(B)=10.
from consumer683 import quant
A=[0,10,10];B=[0,0,10];assert quant(A,.5)-quant(B,.5)==10 and quant([a-b for a,b in zip(A,B)],.5)==0
(D/'CONTROLS.json').write_text(json.dumps({'status':'PASS','full_allocation_rows':len(rows),'full_allocation_4_resamples_seconds':time.monotonic()-start,'graph':'P=0,1,2,3; repeated/disjoint/merge; singleton exclusion; R-J=M','actual_consumer_mutants':mutations,'validation_failures':['duplicate','missing baseline','missing allocated arm row','language','book','rank identity'],'empty_strata':True,'fixed_conditional_medians_moving_mixture':True,'median_difference_nonadditivity':True},indent=2,sort_keys=True)+'\n')
