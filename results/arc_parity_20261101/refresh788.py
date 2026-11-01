print('788_REFRESH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import importlib,common788
importlib.reload(common788)
import adapter788
importlib.reload(adapter788)
import decision788
importlib.reload(decision788)
from common788 import *
built={a:not a.startswith('K0A')for a in adapter788.PRIMARY+adapter788.REPORT}
write(D/'BUILD_STATUS.json',dict(built=built,reason='K0A and K0A21 reached100000 RA12 rejections on the first two rehearsal keys; forbidden to condition the key law by discarding these keys.',failing_cases=['generated/precheck_rehearsal_attempt2/part0/keys1/keys.jsonl','generated/precheck_rehearsal_attempt2/part1/keys1/keys.jsonl'],rehearsal_exception='8 packets for every built cell; NOT_BUILT has no packet and never a zero.'))
checkpoint('precheck_refresh')
