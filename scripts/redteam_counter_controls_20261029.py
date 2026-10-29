import json
from redteam_run_counter_20261029 import run
from redteam_detector_20261029 import OUT,save,checkpoint
checkpoint('counter_controls_start')
def maprow(i,j,a,b):
 return dict(i=i,j=j,start=0,end=len(a),other_start=0,offset=0,arrows=sorted([x,y] for x,y in zip(a,b)))
a=[0,1,2];b=[1,2,0];c=[1,0,2]
h=[maprow(0,1,a,b),maprow(0,2,a,c),maprow(1,2,b,c)]
r3=run([a,b,c],h);r4=run([a,b,c],h+[h[0]])
assert [r3[k] for k in ['closures','relations','off_agree','off_fail']]==[1,9,0,0]
assert [r4[k] for k in ['closures','relations','off_agree','off_fail']]==[3,15,0,0]
ring=[maprow(i,i+1,[0],[0]) for i in range(8)]+[maprow(0,8,[0],[0])]
r8=run([[0]]*9,ring);r9=run([[0]]*9,ring,max_length=9)
assert r8['closures']==0 and r9['closures']==1
cap=run([a,b,c],h,nodes=0)
assert cap['status']!='ok'
save('STAGE2_CONTROLS.json',dict(three_maps=r3,four_maps=r4,nine_cycle_frozen8=r8,nine_cycle_written9=r9,explicit_node_cap=cap,all_pass=True,source_scope_discrepancy='Frozen recursion only closes cycles through length8. Written length2..9 includes one extra in nine-ring witness. Native default8 reproduces frozen statistic; max_length9 implements written scope.'))
checkpoint('counter_controls_done')
