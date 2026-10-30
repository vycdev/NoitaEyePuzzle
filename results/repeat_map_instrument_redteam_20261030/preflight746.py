from instrument746 import *
from controls746 import write_ledger
import random
clock('stage1_additional_controls_before')
rng=random.Random(746002000);S=[[rng.randrange(83) for _ in range(n)] for n in L]
for i in range(3):S[i][:24]=[(j%12+20*i)%83 for j in range(24)]
H=[]
for i,j in itertools.combinations(range(3),2):
 f=sorted(set(zip(S[i][:24],S[j][:24])));H.append({'i':i,'j':j,'start':0,'end':24,'other_start':0,'other_end':24,'offset':0,'length':24,'strength':12,'distinct':12,'literal_equalities':0,'arrows':[list(p) for p in f]})
z=floors(S,H);assert [z[k] for k in ('passages','extras','closures','noncommuting','triangle_agreements','triangle_failures','closure_status')]==[3,3,1,0,12,0,'EXACT'],z
assert union(passages(S,H))['M']==48
for minimum in (22,23,24,25,26):assert discover(S,minimum)==slow_discover(S,minimum)
# Pure progressive physical law has a hand-known closed form.
k={'id':'CONTROL','deck':list(range(83)),'read':[0,2,4],'d':0,'kind':'K0','guard':False,'S':[(x+1)%83 for x in range(83)],'actions':[[(x+1)%83 for x in range(83)] for _ in range(3)]}
pt=[[j%3 for j in range(n)] for n in L];cipher=[[(2*a+j)%83 for j,a in enumerate(p)] for p in pt];chars=physical({'key':k,'pt':pt,'S':cipher});assert chars==1027
# Closed lag oracle: all bodies start identically until1, then disagree, then
# have one shared label at every later coordinate. Divergence1,64 hits/pair.
S=[[0,10+i]+[82]*(n-2) for i,n in enumerate(L)];r=lag(S);assert r['S2']==1152 and r['E8']==.25 and r['lag_counts']==[36]*64 and r['opportunities']==[36]*64
save('ADDITIONAL_CONTROLS.json',{'status':'PASS','native_triangle_cycle_fixture':z,'detector_minimums':[22,23,24,25,26],'physical_known_closed_form_characters':chars,'lag_closed_oracle':{'S2':1152,'E8':.25}})
st=state(D/'CONTROL_CHECKLIST.json');st['entries'].append({'name':'native_cycles_triangles_physical_closed_form_all_L_lag_oracle','role':'VERDICT','status':'DONE','receipt':'ADDITIONAL_CONTROLS.json'});write_ledger(D/'CONTROL_CHECKLIST.json',st['entries'],before_first_full_scan=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat());clock('stage1_additional_controls_checkpoint')
