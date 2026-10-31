print('EYE_STAGE763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
from io763 import EyeFence
assert not(P/'EYE_OPEN_ATTEMPT.json').exists(),'a prior Eye opening attempt forbids another'
allowed=(P/'SHORT_SEAL.json').exists()and load(P/'SHORT_SEAL.json')['gate_passed']
with EyeFence(allowed)as fence:eyestage()
actual=load(P/'EYE_SHORT.json')['open_attempts']if(P/'EYE_SHORT.json').exists()else 0
assert actual==fence.open_calls
save('STAGE5_CHECKPOINT.json',dict(clock=clock('stage5_checkpoint'),open_attempts=actual,trapped_requests=fence.requests))
