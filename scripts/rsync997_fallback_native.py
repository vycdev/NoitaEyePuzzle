from rsync997_common import *
class Native:
 def __init__(self):
  self.lib=C.CDLL(str(G/'fallback_sweep.dylib'));self.lib.codec997f.argtypes=[C.c_int,C.c_uint32,C.c_void_p,C.c_void_p,C.c_int];self.lib.sweep997f.argtypes=[C.c_int,C.c_uint64,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double];self.lib.sweep997f.restype=C.c_uint64
 def codec(self,j,key,inp,decode=False):
  a=(C.c_int*1027)(*flatten(inp));o=(C.c_int*1027)();n=self.lib.codec997f(j,key,a,o,decode);return split(list(o))if n==1027 else None
 def sweep(self,j,ct,begin,end,seconds=40):
  a=(C.c_int*1027)(*flatten(ct));hs=(C.c_uint32*1000)();stats=(C.c_uint64*1033)();stats[1031]=0x997997997;stats[1032]=0x779779779;t=time.monotonic();n=self.lib.sweep997f(j,begin,end,a,hs,1000,stats,seconds);elapsed=time.monotonic()-t
  assert stats[1031]==0x997997997 and stats[1032]==0x779779779;assert n<=1000,'LEGALITY_LOOSE_CAP'
  return dict(begin=begin,end=int(stats[0]),requested_end=end,seed_count=int(stats[1]),hits=list(hs[:n]),seconds=elapsed,depth_histogram={str(k):int(v)for k,v in enumerate(stats[3:1031])if v},complete=stats[0]==end)
 def run(self,j,ct,path,seconds=1200):
  import rsync997_fallback_models as M
  assert not path.exists(),'NO_REPEATED_CALL';rows=[];hits=[];lo=0;t=time.monotonic()
  while lo<M.DOMAIN:
   budget=min(40,seconds-(time.monotonic()-t))
   if budget<=0:break
   z=self.sweep(j,ct,lo,M.DOMAIN,budget);rows.append(z);hits+=z['hits'];lo=z['end'];write(path,dict(rows=rows,hits=hits,complete=False))
  selected=min(hits)if hits else None
  z=dict(rows=rows,hits=hits,complete=lo==M.DOMAIN,seconds=time.monotonic()-t,input_sha256=digest(ct),proposal=j,selected_key=selected,selected_plaintext=self.codec(j,selected,ct,True)if selected is not None else None)
  write(path,z);return z
