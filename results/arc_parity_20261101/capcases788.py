print('788_CAPCASES_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
for slot,A in [(0,27),(1,30)]:
 t=788010000+slot;folder=G/'precheck_rehearsal_attempt2'/f'part{slot}'/'keys1';assert not(folder/'keys.jsonl').exists(),'fresh reproduction only; preserve original failing cases'
 q=keys([dict(trial=t,index=slot,A=A,mapfree=True)],folder)[t]
 for a in ['K0A','K0A21']:assert q['keys'][a]['not_built']and q['keys'][a]['attempt']==100001
checkpoint('reproduced_cap_cases')
