import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
import ctypes as C,collections
def lcp(a,b):
 for i,(x,y)in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
# Exact1031wrapper definitions, with only the task-local GEN and IO supplied.
ns=load_pure(ROOT/'scripts/cl1031_nulls.py',{'Hit','arr','pattern','null'},dict(C=C,GEN=G,ROOT=ROOT,subprocess=subprocess,LENGTHS=LENGTHS,SHAPE=SHAPE,lcp=lcp,collections=collections,itertools=itertools,pin=pin))
null=ns['null']
