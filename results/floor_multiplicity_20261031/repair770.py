print('770_REPAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
clock('validation_no_value_repair_start')
r=read(D/'REPAIRS.json');assert r['no_value_repairs']==0
r['no_value_repairs']=1;r['events'].append(dict(kind='NO_VALUE_FIX',stage='supplementary64_field_validation',reason='The optional full-field recount invoked run759.score before initializing its native library. NameError occurred before that recount returned any value. Added init; replay all decisions in fresh empty storage.',values_unchanged=True,main_tables_sha256=sha(D/'CENSUS_MAIN_TABLES.json'),pilot_tables_sha256=sha(D/'OVERHANG_PILOT_TABLES.json'),failed_watch=read(G/'validation_decisions.watch.json')))
save('REPAIRS.json',r);st=state();st['no_value_repairs']=1;seal(st);clock('validation_no_value_repair_complete')
