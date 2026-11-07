"""Unchanged 1153 Eye-parent null law, with owned IO and native library."""
from rd1155_common import *
import ctypes
import numpy as np
flatten=lambda rows:[x for r in rows for x in r]
digits=lambda g:[g//25,g//5%5,g%5]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def prepare():
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rd1155_metrics.cpp'),'-o',str(G/'metrics125.dylib')],check=True,timeout=45)
defs(ROOT/'scripts/fd3b_1153_nulls.py',{'detect','metrics125','make'},globals())
if __name__=='__main__':prepare()
