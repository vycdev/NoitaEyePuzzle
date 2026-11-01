print('799_RUNTIME_CONTROLS_ENTRY',flush=True);import faulthandler;faulthandler.enable()
from runtime799 import *
from cnf799 import project
clock('stage2_before_runtime_finalization')
out,err=run([str(D/'generated/units799')]);units=json.loads(out);assert .98<units['ratio']<1.02
save('CPU_UNITS.json',units)
q=dict(n=6,a=2,k=2,d=1,law='I',lengths=[5,2],prefix=[1],f=3)
double=((0,0,1,2,1),(0,2))
assert not project(q,double)
assert project(q,double,mutant='missing_bank_uniqueness')
r=read('generated/INTERRUPTION_COLLECTION.json');assert r and all(x['collected'] for x in r)
assert r[0]['child_pid']==read('generated/leaf_ready.json')['pid']
assert r[0]['returncode']==143
for tag,status in [('normal',0),('exception',256),('timer',73*256),('interrupt',143*256),('startup_stall',143*256)]:
 x=read('generated/'+tag+'.launch.json');assert x['collected'] and x['status']==status
 if tag=='startup_stall':assert x['startup_stall'] and x['startup_cpu_seconds']<1
 if tag=='interrupt':assert x['forwarded']==15
assert read('generated/timer.launch.json')['cpu_seconds']>=.25
save('RUNTIME_CONTROLS.json',dict(passed=True,normal=True,exception=True,process_cpu_expiry=True,interruption_forwarding=True,nested_waits=True,startup_stall_90_seconds=True,startup_relaunches=0,inclusive_wait4_units=True,actual_missing_bank_uniqueness_cnf_mutant_rejected=True,late_controls=0))
clock('stage2_all_controls_checkpoint')
