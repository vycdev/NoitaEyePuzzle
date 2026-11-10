from cr1257_sat import *
from cr1257_exact import canonical,brute_commute
clock('fixed_background_controls_before');rows=[]
base=[[[0,1+k],[b,1+k]]for b in (1,2)for k in range(4)]
ct=[[0,0,1,2,3],[1,1,0,2,3],[2,0,2,1,3]]
ws=[dict(id=0,i=0,s=1,j=1,t=1,n=1)]
for windows in ([],ws):
 inst=Instance(ct,windows,base,lens=[5]*3,n=4);raw=inst.oracle(only=set(),mode=2);assert raw['close']and raw['cores']and not brute_commute(canonical(raw['maps']),4)
 for drops in (True,False):
  a=inst.solve('close',drops,cap=3);b=inst.solve('comm',drops,cap=3);assert a['status']=='EXACT'and a['cost']==0;assert b['status']=='INFEASIBLE_FIXED_BACKGROUND'and b['infinite']
  rows.append(dict(windows=len(windows),drops_allowed=drops,c_close=0,c_comm='INFINITY',independent_permutation_enumeration=True))
# Same source ties with identity maps have a zero-price finite solution.
inst=Instance([[0,0,1,2,3]]*3,ws,base,lens=[5]*3,n=4)
for drops in (True,False):
 a=inst.solve('comm',drops,cap=3);assert a['status']=='EXACT'and a['cost']==0;rows.append(dict(windows=1,drops_allowed=drops,c_comm=0))
dump('FIXED_BACKGROUND_CONTROLS',dict(rows=rows,all_passed=True));clock('fixed_background_controls_complete',cases=len(rows))
