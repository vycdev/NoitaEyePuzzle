"""Task-local copies of explicit, predeclared puzzle control kernels."""
from kb1185_source import *
import copy,ctypes,numpy as np
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
# Definitions only, with all paths rebound to this task; no foreign import side effects.
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
defs(ROOT/'scripts/cm1164_inputs.py',{'pattern','random_packet','parent_null'},globals())
