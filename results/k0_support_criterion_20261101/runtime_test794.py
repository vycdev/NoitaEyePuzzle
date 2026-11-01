print('794_RUNTIME_TEST_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
checkpoint('runtime_collection_before')
cmd=['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B','-c',
     "print('794_OWN_SLEEP_CHILD_ENTRY',flush=True);import time;time.sleep(60)"]
p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,text=True,preexec_fn=noalarm)
CHILDREN.append(p)
assert p.stdout.readline().strip()=='794_OWN_SLEEP_CHILD_ENTRY'
p.terminate()
p.communicate(timeout=3)
assert p.returncode==-signal.SIGTERM
out,err=run_child(['node','--single-threaded','--v8-pool-size=1','-e',
                  "process.stdout.write('794_OWN_NODE_ENTRY')"])
assert out=='794_OWN_NODE_ENTRY'
collect_all()
write(D/'CHILD_COLLECTION_CONTROL.json',dict(direct_children=2,
     sleep_child_exit=p.returncode,node_exit=0,collected=True,
     no_process_inventory=True,only_new_owned_children=True,
     inherited_node_alarm_disabled=True))
checkpoint('runtime_collection_complete',children=2,collected=True)
