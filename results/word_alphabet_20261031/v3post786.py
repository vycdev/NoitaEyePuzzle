print('786_V3_POST_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v3context786 import *
from finalize786 import run as finalize
from supplement786 import run as supplement
from extra_counts786 import run as extra
from validate786 import run as validate
from rebuild786 import run as rebuild
from largest775_786 import run as largest
finalize();supplement();extra();largest();validate();rebuild()
