"""Additional nontrivial L rung: one whole letter action is unknown."""
from jl964_pilot import *
clock('strong_L_before');p=read(G/'inputs/L_plant0.json');t=read(G/'answers/plant0.json');k=t['key'];p['pilot_native']=True;p['fixed'].update(read=k['read'],actions_partial={str(a):maps(k)[a*83:(a+1)*83]for a in range(26)})
arm=armrow('PILOT_L_partial_action',p,G/'answers/plant0.json');z,cmd=harness('pilot_strong_L',[arm],cap=120,seconds=125)
write(D/'STRONG_L_PILOT.json',dict(passed=z['arms'][arm['id']]['status']=='SOLVED',supplied=dict(D=83,read=27,actions=26),unknown='one full delayed-letter action',progress=z,not_gate_credit=True));clock('strong_L_complete',status=z['arms'][arm['id']]['status'])
