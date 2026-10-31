print('773_GUARD_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
from guard773 import install
install()
checks=[]
for p in [ROOT/'plant773.py',OLD/'generated/code/model518.py']:
 try:open(p)
 except PermissionError:checks.append(dict(path=str(p),denied=True))
 else:raise AssertionError('Evaluator path reachable')
save('LATE_GUARD_AUDIT.json',dict(label='LATE_DESCRIPTIVE',checks=checks,before_cohort_predicate_only=True,no_promotion=True))
