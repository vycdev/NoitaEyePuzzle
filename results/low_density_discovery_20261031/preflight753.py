print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import ast,itertools
from runtime749 import *
from consumers753 import *
from admission753 import admit
from cubes753 import controls

def rejects(fn):
 try:fn()
 except (AssertionError,KeyError,ValueError,IndexError):return True
 return False

def main():
 clock('method_preflight_before');rows=[]
 for p in ROOT.glob('*.py'):compile(p.read_text(),str(p),'exec')
 rows.append(dict(name='all_owned_python_compiles',status='PASS'))
 assert rejects(lambda:admit('M2','catalogue',dict(M2='FAIL')));assert admit('M2','catalogue',dict(M2='PASS'));assert admit('M2','bench',{})
 rows.append(dict(name='real_implied_admission_guard',status='PASS'))
 for n in ['child753.py','cubechild753.py','anneal753.py','methods753.py','admission753.py']:
  tree=ast.parse((ROOT/n).read_text());assert not any(isinstance(x,ast.Constant) and isinstance(x.value,str) and any(v in x.value for v in ['generated/evaluator/','generated/oracle/','generated/references/']) for x in ast.walk(tree)),n
  assert not any(isinstance(x,ast.Name) and x.id in ['answer','oracle','plant'] for x in ast.walk(tree)),n
 rows.append(dict(name='real_production_static_separation',status='PASS'))
 controls()
 rows.append(dict(name='actual_cube_domain_complete_partition',status='PASS'))
 assert ratio(dict(first_conflicts=None,conflicts=10),dict(first_conflicts=2,conflicts=2))==dict(kind='lower',lo=5,hi=None)
 assert ratio(dict(first_conflicts=2,conflicts=2),dict(method='M5',first_conflicts=None,conflicts=None))['kind']=='not_comparable'
 rows.append(dict(name='actual_ratio_censor_and_no_sat_counter',status='PASS'))
 save('METHOD_PREFLIGHT.json',dict(status='PASS',rows=rows,checkpoint=clock('method_preflight_checkpoint')))
if __name__=='__main__':main()
