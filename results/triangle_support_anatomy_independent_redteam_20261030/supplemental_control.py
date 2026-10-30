"""Late abstract-map control; not a physically realizable exact triangle."""
import json
from anatomy import summarize
S=[list(range(26)) for _ in range(3)];ar=[[i,i] for i in range(26)];bad=[[i,1 if i==0 else 0 if i==1 else i] for i in range(26)]
def h(i,j,m):return dict(i=i,j=j,start=0,end=26,offset=0,arrows=m)
H=[h(0,1,ar),h(1,2,ar),h(0,2,ar),h(0,2,bad)]
z=summarize(S,H)
assert z['triangles']==2 and z['max_support']==26 and z['conflicts']==1 and not z['sixth_floor']
print(json.dumps(dict(status='PASS',timing='post-pilot; cannot satisfy the pre-pilot requirement',instrument='abstract inconsistent maps, not physically realizable exact passages',triangles=z['triangles'],support=z['max_support'],conflicts=z['conflicts'],sixth_floor=z['sixth_floor'])))
