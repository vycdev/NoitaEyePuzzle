"""Conditional donor-supply kernel nulls; never receives a null answer crib."""
from jlr962_run import *
clock('conditional_nulls_before');arms=read(D/'ARMS.json')['rows'];rows=[];donor=read(G/'answers/plant0.json');dk=donor['key']
for arm in ['K','L','A','KL']:
 pair=[x for x in arms if x['tag'].startswith(arm+'_')]
 if len(pair)!=2 or not all(x['status']=='SAT'for x in pair):continue
 p=read(G/'inputs/null.json');p['fixed']={}
 if arm in ['K','KL']:p['crib']=donor['source']['pt']
 if arm=='L':p['fixed']['D']=dk['D']
 if arm=='A':p['fixed']['actions_partial']={str(a):maps(dk)[a*83:(a+1)*83]for a in range(27)}
 if arm=='KL':p['affine_prior']=True
 cap=read(D/'JOINT_PROTOCOL.json')['direct_caps_seconds'][arm]
 assert used()+cap+120<9000,'aggregate machine budget is genuine cap'
 r=call('null_'+arm,p,cap);charge(r['tag'],r['seconds']);rows.append(r)
write(D/'NULL_ARMS.json',dict(rows=rows,not_run_reason='No pair of plants solved; generic calibration prohibits FITS'if not rows else None,outputs_sealed=[r['output']for r in rows],utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));clock('conditional_nulls_complete',calls=len(rows))
