from m69c_989_common import *
class Native:
 def __init__(self):
  self.lib=C.CDLL(str(G/'sweep.dylib'));self.lib.codec986.argtypes=[C.c_int,C.c_uint32,C.c_void_p,C.c_void_p,C.c_int];self.lib.tables986.argtypes=[C.c_int,C.c_uint32,C.c_void_p,C.c_void_p];self.lib.sweep986.argtypes=[C.c_int,C.c_uint64,C.c_uint64,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double];self.lib.sweep986.restype=C.c_uint64
 def codec(self,j,s,inp,decode=False):
  a=(C.c_int*1027)(*flatten(inp));o=(C.c_int*1027)();n=self.lib.codec986(j,s,a,o,decode);return split(list(o))if n==1027 else None
 def tables(self,j,s):
  d=(C.c_int*83)();p=(C.c_int*(83*27))();self.lib.tables986(j,s,d,p);return list(d),[list(p)[a*83:(a+1)*83]for a in range(27)]
 def sweep(self,j,ct,begin,end,seconds=40):
  a=(C.c_int*1027)(*flatten(ct));hs=(C.c_uint32*1000)();stats=(C.c_uint64*1033)();stats[1031]=0x986986986;stats[1032]=0x669669669;t=time.monotonic();n=self.lib.sweep986(j,begin,end,a,hs,1000,stats,seconds);elapsed=time.monotonic()-t
  assert stats[1031]==0x986986986 and stats[1032]==0x669669669,'NATIVE_BUFFER_GUARD';assert n<=1000,'LOOSE_CAP';return dict(begin=begin,end=int(stats[0]),requested_end=end,seed_count=int(stats[1]),hits=list(hs[:n]),seconds=elapsed,depth_histogram={str(k):int(v)for k,v in enumerate(stats[3:1031])if v},complete=stats[0]==end)
 def run(self,j,ct,ranges,path,seconds=1800):
  rows=[];hits=[];t=time.monotonic()
  for lo,hi in ranges:
   while lo<hi:
    budget=min(40,seconds-(time.monotonic()-t));
    if budget<=0:break
    z=self.sweep(j,ct,lo,min(hi,lo+2**24),max(.001,budget));rows.append(z);hits+=z['hits'];lo=z['end'];write(path,dict(rows=rows,hits=hits,complete=False,seconds=time.monotonic()-t));clock('sweep_chunk',proposal=j+1,end=lo,hits=len(hits))
   if lo<hi:break
  result=dict(rows=rows,hits=hits,complete=sum(z['seed_count']for z in rows)==sum(b-a for a,b in ranges),seconds=time.monotonic()-t,ranges=ranges,input_sha256=digest(ct),proposal=j+1);write(path,result);return result
