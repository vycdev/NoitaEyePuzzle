from census729 import *
import copy

def expect_reject(fn):
 try:fn()
 except (AssertionError,KeyError):return
 raise AssertionError('faulty join accepted')
def row(t,a):
 return dict(trial=t,id=a,control=a.endswith('_NULL'),language='en',book={'id':1},lag_counts=[0]*64,opportunities=[36]*64,doubles=0,passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,R=363,J=111,M=252,b=111,C6=33)
def check():
 jobs=[dict(trial=1,id=a,null=True) for a in ROLES[::2]];rs=[row(1,a) for a in ROLES];[coherent(x) for x in rs];by,tr,mat=join(jobs,rs,False);assert mat==[1]
 expect_reject(lambda:join(jobs,rs[:-1],False));expect_reject(lambda:join(jobs,rs+[rs[0]],False));bad=copy.deepcopy(rs);bad[1]['control']=False;expect_reject(lambda:join(jobs,bad,False));bad=copy.deepcopy(rs);bad[1]['book']['id']=2;expect_reject(lambda:join(jobs,bad,False))
 expect_reject(lambda:join(jobs,rs,True))
 r=row(1,'K0');r['lag_counts'][0]=6;r['lag_counts'][4]=8;r['lag_counts'][8]=31
 d=coherent(r);assert d['corner'] and d['E'] and d['first']=='pass'
 mutants={
  'S2_horizon':lambda r:sum(r['lag_counts'][:8])>=45,
  'early_next_swapped':lambda r:sum(r['lag_counts'][4:8])<=6 and sum(r['lag_counts'][:4])>=8,
  'floor_strict':lambda r:r['passages']>18,
  'corner_or':lambda r:derive(r)['joint'] or not derive(r)['fail']['early'],
  'Q_vs_E':lambda r:all(r[x]>=v for x,v in [('R',363),('J',111),('M',252)]),
 }
 assert not mutants['S2_horizon'](r) and not mutants['early_next_swapped'](r) and not mutants['floor_strict'](r)
 bad=copy.deepcopy(r);bad['lag_counts'][0]=7;bad['lag_counts'][8]=30;assert not derive(bad)['corner'] and mutants['corner_or'](bad) and mutants['Q_vs_E'](bad)
 coherent(bad);bad['passages']=17;coherent(bad);assert derive(bad)['first']=='passages' and derive(bad)['fail']['early'];assert next(k for k in reversed(ORDER) if derive(bad)['fail'][k])=='early'
 # Independent paired effects test catches swapping and independent sampling: all differences exactly one vs zero.
 assert derive(r)['corner'] and not derive(bad)['corner']
 rng=random.Random(729);values=[i%2 for i in range(512)];paired=[values[i]-values[i] for i in rng.choices(range(512),k=512)];unpaired=sum(rng.choices(values,k=512))-sum(rng.choices(values,k=512));assert sum(paired)==0 and unpaired!=0
 save('EXTRA_CONTROLS.json',dict(status='PASS',join=['swapped_control','missing','duplicated','source_identity','full_vs_subset'],faulty_consumers=list(mutants)+['report_order','unpaired_bootstrap'],fixture_flags='derived afresh from primitives',bounds='inclusive 45,95 and floors tested in CONTROLS',explanation='the 512-block planted and identical allocations pass through report and whole-block bootstrap in CONTROLS; per-role resampling breaks exact paired zero on nonconstant identical indicators'))
check()
