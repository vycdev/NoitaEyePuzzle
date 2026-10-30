import json, math, pathlib
import analysis689 as a
assert a.T=={100:(363,111,252),95:(345,106,240),90:(327,100,227),80:(291,89,202),70:(255,78,177)}
for n in range(2,6):
 import itertools
 ee=list(itertools.combinations(range(n),2))
 for bits in range(1<<len(ee)):
  e=[edge for i,edge in enumerate(ee) if bits>>i&1]
  x=a.uf(e,n); assert x==a.bfs(e,n) and x[0]==x[1]+x[2]
assert a.uf([],5)==(0,0,0) and a.uf([(0,1),(2,3)],5)==(4,2,2) and a.uf([(0,1),(2,3),(1,2)],5)==(4,1,3)
r=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25,closure_status='EXACT',triangle_failures=0,lag_counts=[0]*64,opportunities=[36]*64)
r['lag_counts'][:8]=[0,0,0,6,8,0,0,0]; r['lag_counts'][8]=31
assert a.corner(r)
for key in ('passages','extras','closures','noncommuting','triangle_agreements'):
 v=dict(r);v[key]-=1;assert not a.corner(v)
for key,value in [('closure_status','UNKNOWN'),('triangle_failures',1)]:
 v=dict(r);v[key]=value;assert not a.corner(v)
assert a.ci(0,0) is None and a.ci(0,10)[0]==0 and a.ci(10,10)[1]==1
out={'status':'PARTIAL','thresholds':a.T,'exhaustive_graphs':sum(2**(n*(n-1)//2) for n in range(2,6)),'fixtures':['singleton exclusion','merge','five floors','inclusive occupancy and lower S2','unknown/conflict','zero interval'],'missing':['full boundary and wrong-denominator fixtures','paired transition, wrong-rounding, swapped-role, missing-row, duplicate-ID, extra-opening-edge mutants','full allocation paired-event rehearsal and independent report consumer']}
pathlib.Path(__file__).with_name('CONTROLS_PARTIAL.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
