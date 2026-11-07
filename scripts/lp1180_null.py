"""Unchanged strict4-cell parent shuffles; own native detector and storage."""
from lp1180_common import *
import copy,ctypes,numpy as np
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp'},globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/cm1164_inputs.py',{'pattern','parent_null'},globals())
if __name__=='__main__':
 if sys.argv[1]=='build':os.execv('/usr/bin/clang++',['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')])
 x=read(sys.argv[1]);a=parent_null(x['parent'],x['seed']);b=parent_null(x['parent'],x['seed']);assert a==b;write(sys.argv[2],a|dict(seed_replayed=True))
