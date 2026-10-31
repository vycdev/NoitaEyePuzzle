from common750 import *
from geometry750 import *
from source750 import audit,getplan
# Explicit real no24 predicate control independent of the other source invariants.
def no24(pt,sites):
 for i,j,t in sites:
  for a in range(max(fork(i,j)+1,t-23),min(t,min(L[i],L[j])-24)+1):
   if all(pt[i][a+k]==pt[j][a+k] for k in range(24)):return False
 return True
save('ADDITIONAL_CONTROL_EXPECTED.json',dict(run23='PASS',run24='REJECT',base83_all_retained_all_primary=True,permuted_preclosure_bins_equal=True,closure_fork_check=True))
pt=[[10000*i+t for t in range(n)] for i,n in enumerate(L)];pt[1][30:54]=pt[0][30:54];assert not no24(pt,[(0,1,30)])
pt[1][53]=-1;assert no24(pt,[(0,1,30)])
base=set(map(tuple,load(P/'SITES.json')['surviving']));plans=load(P/'PLACEMENTS.json')['plans']
for p in plans:
 assert not conflicts(union(p['sites'])) and not equalwindows(union(p['sites']),24,True)
 if p['placement']=='SITES' and p['w']!='R0':assert base<=set(map(tuple,p['sites']))
save('ADDITIONAL_CONTROLS.json',dict(status='PASS',actual_wrong_code='Checking only first23 of the24-window accepts the23 control and misses24; real independent full24 consumer rejects it.',run23=True,run24=False,all_primary83_base_sites_retained=True,all_plans_no_fork_conflicts=True,all_plans_no_implied_sameclock24=True))
