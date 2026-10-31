print('774_REPAIR_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
r=read('REPAIRS.json');r.append(dict(stage='pre-cohort',kind='no_value',counted=False,issue='Finite one-hole fixture drew unrelated reset roots and could put all five labels at clock0; four readers cannot read five different reset roots. Identity/action theorem is unaffected.',fix='Use the same reader card as initial label in all nine reset bodies, matching the actual source opening premise. Original traceback retained.',values_changed=False));save('REPAIRS.json',r)
