"""Strict1084 null law extracted into the owned namespace; no Eye input reads."""
from mc1109_checker import *
import copy
ns=dict(globals())
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns)
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
make_null=ns['make_null']
def build_detector():
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
