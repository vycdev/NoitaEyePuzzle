import json,tempfile,pathlib,copy
from reducers686 import graph,returns,select
from consumer686 import write,FEATURES
f={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'closure_status':'AT_LEAST'}
r={'S2':45,'early_hits':6,'early_opportunities':144,'next_hits':8,'next_opportunities':144};g={'R':363,'J':111,'M':252}
assert select(f,r,g)
for field in ('passages','extras','closures','noncommuting','triangle_agreements'):
 x=f.copy();x[field]-=1;assert not select(x,r,g)
for x in ('UNKNOWN','CONFLICT'):
 y=f.copy();y['closure_status']=x;assert not select(y,r,g)
y=f.copy();y['triangle_failures']=1;assert not select(y,r,g)
for field in ('early_hits','next_hits'):
 x=r.copy();x[field]+=1 if field=='early_hits' else -1;assert not select(f,x,g)
x=r.copy();x['early_opportunities']=288;assert select(f,x,g)
x=r.copy();x['S2']=44;assert not select(f,x,g)
x=r.copy();x['early_opportunities']=0;assert not select(f,x,g)
x=r.copy();x['next_opportunities']=0;assert not select(f,x,g)
assert graph([])=={'R':0,'J':0,'M':0}
h={'i':0,'j':1,'start':30,'other_start':30,'end':65,'other_end':65,'length':35};assert graph([h])=={'R':70,'J':35,'M':35}
a=list(range(35));b=a.copy();b[3]=-1;b[4:17]=a[4:17];b[17]=-2
z=returns([a,b]);assert z['Lmax']>=13 and any(x['length']==13 and x['start']==4 for x in z['maximal_runs']);assert z['shared_openings']==[[0,1,3]]
assert returns([[0,1],[0,2]])['E8'] is None
# Complete serialized five-arm fixture: E and non-E corners have a known shift.
rows=[]
for t in range(6):
 for arm in ('K0','R_6_3','R_8_0','R_6_2','R_4_3'):
  x={'trial':t,'arm':arm,'language':'en' if t<3 else 'fi','book':1 if t<3 else 2,'C':True,'E':t in (0,3)};x.update({k:20 if x['E'] else 10 for k in FEATURES});rows.append(x)
with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent/'generated') as d:
 z=write(json.loads(json.dumps(rows)),d,100);assert z['tables']['K0/all']['differences']['S2']['median_difference']==10 and len(z['event_ids'])==10
 same=copy.deepcopy(rows)
 for x in same:x['S2']=10
 assert write(same,d,100)['tables']['K0/all']['differences']['S2']['median_difference']==0
 zero=[x for x in rows if not(x['arm']=='R_4_3' and x['language']=='fi')];v=write(zero,d,100);assert v['tables']['R_4_3/fi']['groups']['E']['n']==0 and v['tables']['R_4_3/fi']['differences']['S2']['undefined_resamples']==100
 try:write(rows+[rows[0]],d,10);raise AssertionError('duplicate accepted')
 except AssertionError as e:assert 'duplicate' in str(e)
 bad=copy.deepcopy(rows);bad[0]['book']=999
 try:write(bad,d,10);raise AssertionError('conflict accepted')
 except AssertionError as e:assert 'conflict' in str(e)
# Every threshold component of E is independently necessary.
def event(g):return select(f,r,g) and all(g[k]>=v for k,v in (('R',363),('J',111),('M',252)) )
assert event(g)
for key in g:
 x=g.copy();x[key]-=1;assert not event(x)
assert not event({'R':362,'J':111,'M':252})
with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent/'generated') as d:
 expected={(x['trial'],x['arm']) for x in rows}
 write(rows,d,10,expected)
 for altered in (rows[1:], [dict(x,arm='R_6_3') if i==0 else x for i,x in enumerate(rows)]):
  try:write(altered,d,10,expected);raise AssertionError('bad identity accepted')
  except AssertionError as e:assert 'allocation mismatch' in str(e) or 'duplicate' in str(e)
print('PASS')
