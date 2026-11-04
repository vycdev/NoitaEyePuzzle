"""Pinned 1030/959 Eye-parent null law, with task-local compiled storage."""
from cr1036_common import *
import ctypes as C
GEN=G;LENGTHS=L
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
ctx=dict(C=C,GEN=G,ROOT=ROOT,LENGTHS=L,SHAPE=SHAPE,lcp=lcp,collections=collections,itertools=itertools,subprocess=subprocess,pin=pin)
definitions(ROOT/'scripts/cl1030_nulls.py',['Hit','arr','pattern','null'],ctx)
null=ctx['null']
