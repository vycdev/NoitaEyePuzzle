print('794_FORWARD_CHILD_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
p=subprocess.Popen(['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B','-c',
    "print('794_FORWARD_GRANDCHILD_ENTRY',flush=True);import time;time.sleep(60)"],
    stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,preexec_fn=noalarm)
CHILDREN.append(p)
assert p.stdout.readline().strip()=='794_FORWARD_GRANDCHILD_ENTRY'
print('794_FORWARD_READY',flush=True)
p.communicate(timeout=65)
raise AssertionError('interruption test did not interrupt')
