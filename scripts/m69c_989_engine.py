"""Existing986 census plus narrowly scoped string-seed adapters."""
from m69c_989_common import *
from m69c_989_native import Native
from m69c_989_prepare import java_hash
class MenuSeed(C.Structure):_fields_=[('n',C.c_uint32),('limbs',C.c_uint32*64),('java',C.c_int64)]
MENU=(G/'NSM989.txt').read_text().splitlines()
JAVA=read(G/'JAVA_NEGATIVE989.json')['entries']
CACHE={}
def effective(mode,index):return MENU[index]if mode=='python'else JAVA[index]['hashCode']
def load(mode):
 if mode in CACHE:return CACHE[mode]
 entries=MENU if mode=='python'else JAVA;a=(MenuSeed*len(entries))()
 for i,s in enumerate(entries):
  if mode=='python':
   b=s.encode();v=int.from_bytes(b+hashlib.sha512(b).digest(),'big');limbs=[]
   while v:limbs.append(v&0xffffffff);v>>=32
   assert 0<len(limbs)<=64;a[i].n=len(limbs)
   for k,x in enumerate(limbs):a[i].limbs[k]=x
  else:a[i].java=s['hashCode']
 CACHE[mode]=a;return a
class Engine(Native):
 def __init__(self,mode=None):
  self.mode=mode
  if not mode:super().__init__();return
  self.lib=C.CDLL(str(G/'menu.dylib'));self.a=load(mode);self.lib.setmenu989.argtypes=[C.c_void_p];self.lib.setmenu989(self.a)
  self.lib.codec986=self.lib.codecmenu989;self.lib.tables986=self.lib.tablesmenu989;self.lib.sweep986=self.lib.sweepmenu989
  self.lib.codec986.argtypes=[C.c_int,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int];self.lib.tables986.argtypes=[C.c_int,C.c_uint64,C.c_void_p,C.c_void_p];self.lib.sweep986.argtypes=[C.c_int,C.c_uint64,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double];self.lib.sweep986.restype=C.c_uint64
 def rng(self,k,index,n=1000):
  a=(C.c_uint32*n)();self.lib.rngmenu989.argtypes=[C.c_int,C.c_uint64,C.c_int,C.c_void_p];self.lib.rngmenu989(k,index,n,a);return list(a)
 def shuffle(self,k,index):
  a=(C.c_int*83)();self.lib.shufflemenu989.argtypes=[C.c_int,C.c_uint64,C.c_void_p];self.lib.shufflemenu989(k,index,a);return list(a)
def ranges(q,seed,n,offset):
 lo,hi=q['domain'];start=lo+(seed-lo-offset)%(hi-lo);end=start+n
 return [[start,min(hi,end)]]+([[lo,lo+end-hi]]if end>hi else[])
def key(q,index):return effective(q['mode'],index)if q['mode']else index
