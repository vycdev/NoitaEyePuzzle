from m66_968_common import *
import m66_968_models as M
import ctypes as C
LIB=None;TABLE={}
def arr(x,typ=C.c_int):return(typ*len(x))(*x)
def lib():
 global LIB
 if LIB is None:
  LIB=C.CDLL(str(G/'engine.dylib'))
  LIB.lazy968.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_double,C.c_void_p,C.c_void_p,C.c_void_p]
  LIB.brute968.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p]
 return LIB

def table(m):
 if m not in TABLE:TABLE[m]=arr([x for a in range(27)for w in range(27)for x in M.move(m,a,w)],C.c_ubyte)
 return TABLE[m]
def census(m,ct,dom=DOM,mode=-1,fault=0,seconds=45.,brute=False,capacity=10000):
 t=time.monotonic();xs=arr(flatten(ct));out=arr([0]*(capacity*7));stats=arr([0]*5,C.c_uint64);depth=arr([0]*9);tab=table(m)
 if brute:n=lib().brute968(xs,tab,arr(dom),capacity,out,stats,depth)
 else:n=lib().lazy968(xs,tab,arr(dom),mode,fault,capacity,seconds,out,stats,depth)
 elapsed=time.monotonic()-t;charge(('brute'if brute else'lazy')+f'_{m}_body{mode}',elapsed)
 keys=sorted([list(out[7*i:7*i+7])for i in range(min(n,capacity))]);complete=not stats[3]
 if complete:assert int(stats[1])==math.prod(dom),('DOMAIN_PARTITION',m,mode,list(stats),dom)
 return dict(machine=m,mode=mode,brute=brute,domain=math.prod(dom),nodes=int(stats[0]),covered_keys=int(stats[1]),legal=n,capped=bool(stats[3]),status='EXHAUSTIVE'if complete else'UNKNOWN',keys=keys,depths=list(depth),depths_exact=mode>=0 or brute,seconds=elapsed,nodes_per_second=int(stats[0])/max(elapsed,1e-9),fault=fault)

def candidates(m,ct,result):
 rows=[];t=time.monotonic()
 for k in result['keys']:
  p=M.decode(m,k,ct);assert p is not None and M.encode(m,k,p)==M.physical_encrypt(m,k,p)==ct
  rows.append(dict(key=k,plaintext=p,text_sha256=digest(p),independent_reencrypts=True))
 charge('candidate_verify_'+m,time.monotonic()-t);return rows
