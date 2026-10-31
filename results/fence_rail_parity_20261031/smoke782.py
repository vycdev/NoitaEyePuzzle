print('782_SMOKE',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
def run():
 clock('stage0_smoke');native()
 for a in SPECS:print(a,plan782(a)['realized'],len(plan782(a)['loss']),len(plan782(a).get('fenced',[])),flush=True)
