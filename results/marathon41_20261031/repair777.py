print('777_REPAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common777 import *
r=read(D/'REPAIRS.json');r['events'].append(dict(kind='pre_stage5_no_value',utc=clock('pre_menu_fix')['utc'],description='Prime audit serializer repeated N keyword; no menu row existed. Removed duplicate keyword. Before rerun, prime-only arc support now wraps within the odd-site list rather than around an odd cycle; full83 constructor values identical (2i+1<41 for i4..9). Both changes precede any measured cipher/source block. Frozen full-size laws, text, budget and menu rule unchanged.',values_before_first_menu=0,full_size_values_unchanged=True));save('REPAIRS.json',r)
s=state();s['pre_stage5_fixes']=r['events'];seal(s)
