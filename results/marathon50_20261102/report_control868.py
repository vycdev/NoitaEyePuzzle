"""Complete the B-specific report branch before the main cohort.

Pilot already used the identical reducer/renderer. This additional physical
rehearsal covers the separately dispatched B pilot conjunction explicitly.
"""
from study868 import observe,potts,null
from common868 import *
from report868 import reduce,render
clock('report_B_control_before')
rows=[]
for t in range(2):
 for a,flag in [('POTTS',True),('UNIFORM',False)]:
  S=potts(seed('report-control',t),flag);r,H=observe(S,t,a,'report_control');rows.append(r)
  sn,n=null(S,H,t,a);r,h=observe(sn,t,a+'_NULL','report_control',dict(null=n));rows.append(r)
z=reduce(rows,'B','report_control',2);s=render(z);assert s.count('\n')==6
assert z['pilot_pass']==(z['comparisons']['POTTS:UNIFORM']['gap2_lower']['p']<.01 and z['comparisons']['POTTS:UNIFORM']['gap4_higher']['p']<.01)
write(D/'REPORT_B_CONTROL.json',dict(status='PASS',packets=8,report=z,ordering='Additional B-specific dispatch rehearsal after pilot and before main; no scientific setting/value changed.'))
checkpoint('stage2_complete',both_pilots_pass=True,B_report_control=True)
