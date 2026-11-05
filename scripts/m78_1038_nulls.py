"""Pinned1030 null law, with task-local compiled storage and no Eye import."""
from m78_1038_common import *
import ctypes as C
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
ctx=dict(C=C,GEN=G,ROOT=ROOT,LENGTHS=L,SHAPE=SHAPE,lcp=lcp,collections=collections,itertools=itertools,subprocess=subprocess,pin=pin)
definitions(ROOT/'scripts/cl1030_nulls.py',['Hit','arr','pattern','null'],ctx)
null=ctx['null']
