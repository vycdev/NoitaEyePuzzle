print('794_FORWARD_TEST_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
checkpoint('interruption_control_before')
p=subprocess.Popen([str(G/'launch794'),'forward_child','30',str(D/'forward_child794.py')],
                   stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,preexec_fn=noalarm)
CHILDREN.append(p)
seen=[]
while True:
    line=p.stdout.readline()
    assert line,'own launcher ended before readiness'
    seen.append(line.strip())
    if line.strip()=='794_FORWARD_READY':break
p.terminate()
out,err=p.communicate(timeout=10)
assert p.returncode==143,(p.returncode,out,err)
r=read(G/'forward_child.watch.json')
assert r['collected'] and r['exit']==143 and not r['stalled']
write(D/'INTERRUPTION_CONTROL.json',dict(status='PASS',launcher_signal='SIGTERM',
     forwarded_to_new_owned_group=True,watch_receipt=r,all_owned_children_collected=True,
     startup_stalls=0,process_inventory_used=False))
checkpoint('interruption_control_complete',collected=True)
