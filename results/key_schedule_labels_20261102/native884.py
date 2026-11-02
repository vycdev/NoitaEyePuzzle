from common884 import *
from machine884 import maps
LIB=C.CDLL(str(G/'native884.dylib'));LIB.encode884.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
def ints(v):return(C.c_int*len(v))(*v)
def encode(k,pt,rotating=True):
 D0=ints(k['D']);bank=ints(k['read']);T=ints(sum(maps(k),[]));ans=[]
 for text in pt:
  out=(C.c_int*len(text))();assert LIB.encode884(ints(text),len(text),k['A'],D0,bank,T,int(rotating),out)==0;ans.append(list(out))
 return ans
