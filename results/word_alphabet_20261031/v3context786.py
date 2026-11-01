print('786_V2_CONTEXT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import base786 as B
B.G=B.D/'generated/v3';B.C781.G=B.G;B.S781.G=B.G
os.environ.update(TMPDIR=str(B.G/'tmp'),XDG_CACHE_HOME=str(B.G/'cache'))
from base786 import *
from cycles786 import cycles as fast_cycles
B.cycles=fast_cycles
cycles=fast_cycles
