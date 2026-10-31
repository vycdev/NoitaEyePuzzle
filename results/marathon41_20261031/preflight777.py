print('777_PREFLIGHT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from control777 import *
clock('pre_stage5_final_check');rehearse()
pr=read(D/'PROTOCOL.json');pr['Omega_definition']='sum within-body equality counts at odd gaps3,5,7,9,11 / sum at gaps2..12';pr['Eye_Omega']=EYE_OMEGA;pr['gap_external_blocker_scope']='Only Stage1(d)17..32 full Eye gap anatomy unavailable, no dependent scientific stop; short-gap Omega is available.';save('PROTOCOL.json',pr)
st=state();assert st['controls_done'];st['pre_stage5_fixes']=read(D/'REPAIRS.json')['events'];seal(st)
save('PRE_STAGE5_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},ledger_hash=sha(D/'CONTROL_LEDGER.json'),checklist_hash=sha(D/'CONTROL_CHECKLIST.json'),family_hash=FAMILY_SEAL,before_first_stage5=True,compact_table_storage='tables larger than850000 bytes go to ignored generated/tables with committed hash/size locator; scientific JSON values unchanged'))
print('KILL_DEMOTIONS',canon(read(D/'KILL_CONTROLS.json')['demoted']),flush=True)
checkpoint('pre_stage5',passed=True)
