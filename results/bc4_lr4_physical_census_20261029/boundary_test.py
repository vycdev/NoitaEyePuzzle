"""Exercise the production scorer at six threshold boundaries and integer predicates."""
import copy,json
from census import *
clock('measurement boundary rehearsal before')
card=card();card.scalars=lambda S,H:({'doubles':0},{})
state={'closures':69,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'closure_status':'EXACT'}
card.noncommuting=lambda H:(state['noncommuting'],0)
card.triangles=lambda S,H:(state['triangle_agreements'],state['triangle_failures'],None,None)
card.closures=lambda S,H,*args:(state['closures'],state['closure_status'],0)
ae=list(card.AE);base=[]
for i,j,a,b,l in ae:base.append(dict(i=i,j=j,start=a,end=a+l,other_start=b,other_end=b+l,offset=b-a,length=l,arrows=[]))
for t in range(13):base.append(dict(i=0,j=1,start=t,end=t+24,other_start=t+t%4,other_end=t+t%4+24,offset=t%4,length=24,arrows=[]))
def score(h):return card.score({'S':[],'H':h})[0]['hits']
assert all(score(base).values())
for field in ['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']:
 h=copy.deepcopy(base);state.update(closures=69,noncommuting=119,triangle_agreements=25,triangle_failures=0,closure_status='EXACT')
 if field=='passages':h.pop()
 elif field=='extras':h[-1]=copy.deepcopy(h[0])
 elif field=='max_offsets':
  for x in h[5:]:x['offset']%=3
 elif field=='closures':state['closures']=68
 elif field=='noncommuting':state['noncommuting']=118
 else:state['triangle_agreements']=24
 assert score(h)[field] is False,field
state.update(closures=68,closure_status='UNKNOWN',triangle_agreements=25,triangle_failures=0);assert score(base)['closures'] is None
state.update(closures=69,closure_status='EXACT',triangle_failures=1);assert score(base)['triangle_agreements'] is False
from exact249 import predicates
assert predicates(110904,1000,325091324,10000000,66,14)['triple']
assert not predicates(110903,1000,325091324,10000000,66,14)['corner']
assert not predicates(110904,1000,325091323,10000000,66,14)['triple']
assert predicates(110904,1000,325091324,10000000,1000,227)['onset_corner'] is False # S2 exceeds corner limit
assert predicates(110904,1000,325091324,10000000,44,9)['onset_corner']
assert not predicates(110904,1000,325091324,10000000,44,10)['onset_corner']
assert stats249.recount([[1,2],[1,2]])['E8'] is None
assert dist([None,None])['n']==0 and dist([1,None])['missing']==1
save('BOUNDARY_TEST.json',dict(status='PASS',six_real_score_boundaries=True,unknown_closure_and_triangle_failure=True,exact_corner_triple_onset=True,missing_and_zero_S2=True))
clock('measurement boundary rehearsal checkpoint PASS')
