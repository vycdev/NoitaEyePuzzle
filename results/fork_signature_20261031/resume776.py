print('776_RESUME_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
r=load(P/'REPAIRS.json');r.setdefault('late_descriptive_logic',[]).append(dict(stage=4,message='Packing reservation replacement targeted a771 tile branch absent from767. Pre-source upper-bound assertion caught the unreserved geometry. The uncredited capacity218 and helper sources are preserved; use the exact767 DP anchor with a single-match assertion and re-enumerate. No source/cipher/null draw began and no primary/report census value changes.',receipt='generated/near_capacity_uncredited_unreserved.json',zero_primary_weight=True));save('REPAIRS.json',r)
for script in ['buildnear776.py','nullres776.py','proposed776.py','adaptercheck776.py','fullsaved776.py','samekeytable776.py','validate776.py','finish776.py']:
 runpy.run_path(str(P/script),run_name='__main__')
