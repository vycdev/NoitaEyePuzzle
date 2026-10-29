import math,json
from rebuild import lag,scalars,structure
from oracle import check
from verify import near
s0=[0,1]+[3]*64;s1=[0,2]+[3 if i in (0,4) else 4 for i in range(64)];s=[s0,s1]+[[i+10] for i in range(7)];z=lag(s);assert math.isinf(z['R_early_over_R_flat']);assert lag([[0]]*9)['E8'] is None
# A manually placed repeat intersects and extends the opening mask.
S=[[i%83 for i in range(30)] for _ in range(9)];h=[dict(i=0,j=1,start=20,end=27,other_start=22,other_end=29)];a=scalars(S,h);b=check(S,h)
for k,v in b.items():
 if k not in ('lag_counts','lag_opportunities'):assert near(a[k],v)
assert a['mask_b_positions']==sum((24,24,24,5,9,5,20,20,20))
assert a['mask_bc_positions']==a['mask_b_positions']+3+5
assert structure([[] for i in range(9)],[])['closure_status']=='EXACT'
print(json.dumps({'status':'PASS','mask_opening_overlap':'PASS','lag_missing':'PASS','marginal_infinity':'PASS','closure_empty_exact':'PASS'}))
