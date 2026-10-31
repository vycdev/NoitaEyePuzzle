print('BEFORE_FRESH761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
r=load(P/'REPAIRS.json');r['preblock_no_value'].append(dict(reason='Supplemental canonical TB3 arithmetic encountered empty windows as None before emitting its table. Adopted the existing757 zero-share convention for empty maps; prior saved scientific rows unchanged. The stage checkpoint was moved after the supplement.'));save('REPAIRS.json',r)
for n in('causal_control761.py','controls_extended761.py','descriptive_controls761.py','stage1_761.py'):
 runpy.run_path(str(P/n),run_name='__main__')
