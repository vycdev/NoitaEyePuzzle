"""Serial continuation, respecting the predeclared pilot decision."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
def run(script,*args):
 subprocess.run([PY,'-I','-S','-B',str(ROOT/'results/key_selected_return_20261031/boot754.py'),str(D/script),*args],check=True)
run('trace880.py')
run('tiny880.py') # final counter-only statistics correction; key/tree values unchanged
if read(D/'PILOT_DECISION.json')['passed']:
 run('campaign880.py','curve');run('campaign880.py','rung')
run('finish880.py')
