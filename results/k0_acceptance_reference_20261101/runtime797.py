print('797_RUNTIME_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common797 import *
if len(sys.argv)>1 and sys.argv[1]=='forward_child':
    print('797_FORWARD_READY',flush=True)
    time.sleep(60)
    raise AssertionError('not interrupted')
entry('runtime')
p=subprocess.Popen(['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B','-c',"print('797_CHILD_READY',flush=True);import time;time.sleep(60)"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,preexec_fn=noalarm);CHILDREN.append(p)
assert p.stdout.readline().strip()=='797_CHILD_READY'
p.terminate();p.communicate(timeout=3);assert p.returncode==-15
out,err=node('-e',["process.stdout.write('797_NODE_READY')"]);assert out=='797_NODE_READY'
p=subprocess.Popen([str(G/'launch797'),'forward_child','30',str(D/'runtime797.py'),'forward_child'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,preexec_fn=noalarm);CHILDREN.append(p)
while True:
    line=p.stdout.readline();assert line
    if line.strip()=='797_FORWARD_READY':break
p.terminate();out,err=p.communicate(timeout=10);assert p.returncode==143,(p.returncode,out,err)
r=read(G/'forward_child.watch.json');assert r['collected'] and r['exit']==143 and not r['stalled']
collect_all();write(D/'RUNTIME.json',dict(passed=True,direct_collection=True,interruption_forwarding=True,forward_watch=r,all_own_children_collected=True,process_lookup=False,relaunches=0,bootstrap_sha256=sha(ROOT/'results/key_selected_return_20261031/boot754.py')))
checkpoint('runtime_complete',children_collected=True)
