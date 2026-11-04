"""R4 addition and dispatch; original frozen pilot code/binary stay unchanged."""
from m73_1007_common import *
import m73_1007_models as Original
import m73_1007_reference as Wheel
from m73_1007_native import Native as OriginalNative
from types import SimpleNamespace
R4DOMAIN=82*30*83**2
def r4params(key):return 27+key//(82*83**2),1+key//83**2%82,key//83%83,key%83
def r4encode(key,text):
    c,m,q,b=r4params(key);out=[]
    for row in text:
        # Independent closed form, not the production recurrence.
        trail=[26]*4;body=[]
        for t,a in enumerate(row):
            trail=trail[1:]+[a];z=(q+m*(c*(t+1)+sum(trail)-104))%83
            body.append((z**3+b)%83)
        out.append(body)
    return out
def r4decode(key,cipher):
    c,m,q,b=r4params(key);out=[];im=pow(m,-1,83)
    wheel=[(x**3+b)%83 for x in range(83)]
    for row in cipher:
        state=q;trail=[26]*4;body=[]
        for y in row:
            z=wheel.index(y);a=((z-state)*im-c+trail[0])%83
            if a>=27:return None
            body.append(a);trail=trail[1:]+[a];state=z
        out.append(body)
    return out
def encode(j,k,p):return r4encode(k,p)if j==12 else Original.encode(j,k,p)
def refencode(j,k,p):return r4encode(k,p)if j==12 else Wheel.encode(j,k,p)
def refdecode(j,k,p):return r4decode(k,p)if j==12 else Wheel.decode(j,k,p)
M=SimpleNamespace(IDS=Original.IDS+['R4'],DOMAIN=Original.DOMAIN,DOMAINS=[Original.DOMAIN]*12+[R4DOMAIN],encode=encode,facts=Original.facts)
V=SimpleNamespace(encode=refencode,decode=refdecode,score=Wheel.score,source_replay=Wheel.source_replay)
class R4Native(OriginalNative):
    def __init__(self):
        self.lib=C.CDLL(str(G/'r4.dylib'))
        self.lib.codec1007.argtypes=[C.c_int,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int]
        self.lib.brute1007.argtypes=[C.c_int,C.c_uint64,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int];self.lib.brute1007.restype=C.c_uint64
        self.lib.census1007.argtypes=[C.c_int]*7+[C.c_void_p]*4+[C.c_int,C.c_void_p,C.c_double];self.lib.census1007.restype=C.c_int
        import struct
        self.lm=(C.c_int32*19683)(*struct.unpack('<19683i',(G/'language.bin').read_bytes()))
    def run(self,name,j,ct,seconds=1200,domain=(0,30,1,83,0,83),keep=8):return super().run(name,j,ct,seconds,domain,keep)
class Native:
    def __init__(self):self.old=OriginalNative();self.r4=R4Native()
    def run(self,name,j,ct,seconds=1200,**kw):return (self.r4 if j==12 else self.old).run(name,j,ct,seconds,**kw)
    def codec(self,j,key,ct,decode=False):return(self.r4 if j==12 else self.old).codec(j,key,ct,decode)
