print('772_REMAINING_VALIDATION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
"""Finish physical/replay/table checks without concealing the failed global source audit."""
from base772 import *
import validate772 as Q
def pinned_source_check(s):
 w,d,sh,mode=json.loads(s['source_tag']);p=plan(w,d,sh,mode)
 with map_context(d,sh):S.hard_check(s['pt'],p)
 if mode=='F4':F.separate_check(s['pt'],p,mode)
 # Independent raw-window checks of all new ties; the broad global natural-run
 # predicate remains FAILED/PENDING in GLOBAL_SOURCE_SCOPE_AUDIT, not ignored.
 for h in PASSAGES:
  if sh and h['length']!=25:continue
  for k in range(1,d+1):assert s['pt'][h['i']][h['start']-k]==s['pt'][h['j']][h['other_start']-k]
 return True
original_save=Q.save
def scoped_save(n,obj,*args,**kw):
 if n=='VALIDATION.json':
  obj=dict(obj,scope='pinned759 hard checks, extra BACK ties, physical/codecs/nulls, replays and tables only',global_source_condition='FAILED in the first validator; separate census pending; this is NOT overall validation approval')
  n='PINNED_SCOPE_VALIDATION.json'
 return original_save(n,obj,*args,**kw)
Q.separate_source=pinned_source_check;Q.save=scoped_save
save('VALIDATION.json',dict(passed=False,status='GLOBAL_SOURCE_CHECK_FAILED',remaining_checks_in_progress=True,source_scope='GLOBAL_SOURCE_SCOPE_AUDIT.json will retain every offending source; no case removed or redrawn',raw_data_unchanged=True))
Q.run()
print(canon(dict(event='772_REMAINING_VALIDATION_DONE',overall_global_check_passed=False,own_cpu_seconds=time.process_time())),flush=True)
