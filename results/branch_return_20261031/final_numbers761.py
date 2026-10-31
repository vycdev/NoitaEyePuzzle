print('FINAL_NUMBERS761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
rows=list(stream(G/'fresh/rows.jsonl'))+list(stream(G/'frame_rows.jsonl'));tables=load(P/'FRESH_TABLES.json');placement=load(P/'EYE_PLACEMENT.json');blind=load(P/'MACHINE_BLIND.json');pooled=load(P/'MACHINE_BLIND_POOLED_LATE_DESCRIPTIVE.json');depth=load(P/'FORK_DEPTH_PROFILE.json');out={}
for arm in ARMS+['FRAME_PRODUCT_c32']:
 v=[r for r in rows if r['arm']==arm];z=tables[arm+'/all'];tie=sum(r['tie_X']for r in v);unequal=sum(r['unequal_X']for r in v);out[arm]=dict(n=len(v),X=z['scalars']['X']['median'],Z=z['scalars']['Z']['median'],V=[x['median']for x in z['vectors']['V']],tie_events=tie,unequal_events=unequal,tie_percent=100*tie/(tie+unequal),q995=z['scalars']['X']['q995'])
sv={a:[depth['arms'][a]['profile'][str(f)]['rate83']['median']for f in(24,20,9,5,2)]for a in('K0','K0_LOW','R_6_3')}
summary=dict(status='LATE_DESCRIPTIVE_DUPLICATE_OF_FINAL_TABLES',verdict=load(P/'VERDICT.json')['label'],indicator=placement['indicator'],arms=out,power=load(P/'POWER.json'),likelihoods={a:z['log2_LR']for a,z in placement['likelihoods'].items()},eye_midrank={a:z['midrank']for a,z in placement['arm_placements'].items()},machine_blind={a:dict(median_gap=blind['arms'][a]['by_length']['all']['same_minus_cross']['median'],gap95=blind['arms'][a]['by_length']['all']['same_minus_cross']['median95'],pooled_gap=pooled['arms'][a]['all']['pooled_same_minus_cross'])for a in('K0','K0_LOW','R_6_3')},saved_depth_profiles=sv,saved_profiles_with_deep_to_shallow_decline=[a for a,v in sv.items()if v[0]>v[-1]],saved_monotonically_decreasing_profiles=[a for a,v in sv.items()if all(x>=y for x,y in zip(v,v[1:]))],STARTUP_STALL=len(list(stream(P/'STARTUP_STALL.jsonl')))if(P/'STARTUP_STALL.jsonl').exists()else 0)
save('FINAL_NUMBERS.json',summary);print(json.dumps(summary),flush=True)
