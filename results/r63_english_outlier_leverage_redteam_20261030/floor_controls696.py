import json,datetime
from floors696 import lags,corner,evaluate
h,o=lags([[0,1,2,3],[0,1,9,3],[7,8,9,0]])
assert h[:3]==[1,0,0] and o[:3]==[1,0,0]
assert lags([[1],[2]])==([0]*64,[0]*64)
f={'joint':True};h=[0]*64;o=[0]*64
h[0]=6;h[4]=8;h[8]=31;o[0]=o[4]=144
assert corner(f,h,o)
h[0]=7;assert not corner(f,h,o)
h[0]=6;h[4]=7;assert not corner(f,h,o)
assert not corner(f,[0]*64,[0]*64)
r=evaluate([[0],[1]],[],limit=0);assert not r['joint']
r=evaluate([[0],[1]],[]);assert r['closure_status']=='EXACT' and r['closures']==0 and not r['joint']
S=[[1,2,1,2]]*3
H=[dict(i=i,j=j,start=0,end=4,other_start=0,other_end=4,offset=0,length=4,arrows=[[1,1],[2,2]]) for i,j in [(0,1),(1,2),(0,2)]]
r=evaluate(S,H);assert (r['triangle_agreements'],r['triangle_failures'],r['closures'],r['closure_status'])==(2,0,1,'EXACT')
r=evaluate(S,H,limit=0);assert r['closure_status']=='UNKNOWN' and not r['hits']['closures']
open('results/r63_english_outlier_leverage_redteam_20261030/FLOOR_CONTROLS.json','w').write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','lag_no_return_and_zero_opportunity':True,'boundary':True,'empty_graph':True,'directed_triangle':2,'exact_triangle_closures':1,'unknown_never_passes':True,'limitations':'More overlapping graph and mutation fixtures remain.'},indent=2)+'\n')
print('PASS partial floor controls')
