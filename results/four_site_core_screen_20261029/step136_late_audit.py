from step136_run import *
clock('late saved score audit start');a=rows(L4/'generated/pilot_packets.jsonl')[:16];b=rows(L4/'generated/pilot_scores.jsonl')[:16]
for q,s in zip(a,b):
 o=O.recount(q['S']);assert o['P8']==s['P8'];v=score(q);assert v['corner']==s['corner'] and v['triple']==s['triple'] and v['onset']==s['onset_corner']
save('LATE_AUDIT.json',dict(status='PASS',packets=16,checked=['P8','corner','triple','onset_corner'],timing='after main; does not cure pre-pilot omission',limitation='Step124 stored packet values other than S2 and C6 were not independently fully audited before pilot.'))
clock('late saved score audit checkpoint')
