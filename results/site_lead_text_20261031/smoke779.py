print('779_SMOKE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce779 as V
clock('stage0_start');native()
save('START.json',dict(start_utc=START.isoformat(),hard_deadline=(START+datetime.timedelta(hours=4)).isoformat(),delivery_reserve_seconds=1500,namespace_min=779000000,one_serial_numerical_worker=True))
for a in SPECS:
 p=plan779(a);print(a,p['wanted'],p['realized'],max(map(len,p['groups'])),F.bins_from_ids(p['ids']),flush=True)
beat()
