print('764_DELIVERY_REPAIR',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from consumers764 import *
r=load(P/'REPAIRS.json');r['postblock_no_value'].append(dict(stage='delivery transport',event='Outer wrapper returned1 after the complete outputs checkpoint; log contains no scientific exception',cause='UNKNOWN; delivery-only wrapper now disarms its alarm in finally and waits for stdio close, with explicit exit/signal receipts',scientific_values_changed=False,fix='Use watch_delivery764.cjs; frozen study launcher/model/counters/cohorts remain byte-identical'))
save('REPAIRS.json',r);seal(load(P/'CONTROL_LEDGER.json'));save('DELIVERY_TRANSPORT_REPAIR.json',dict(status='NO_VALUE_TRANSPORT_FIX',before={'MENU_TABLES':sha(P/'MENU_TABLES.json'),'PILOT_TABLES':sha(P/'PILOT_TABLES.json'),'STAGE1_TABLES':sha(P/'STAGE1_TABLES.json')},repairs_sha256=sha(P/'REPAIRS.json'),watch_scope='delivery only; original frozen watch764 retained unchanged',STARTUP_STALL=False))
