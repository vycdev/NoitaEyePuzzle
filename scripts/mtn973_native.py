from mtn973_common import *
from mtn973_ties import roots
CB=C.CFUNCTYPE(None,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int)
class Engine:
 def __init__(self):
  self.lib=C.CDLL(str(G/'engine.dylib'));P=C.c_void_p
  self.lib.search973.argtypes=[C.c_int,C.c_int,C.c_int,C.c_int,P,P,P,P,P,C.c_int,C.c_int,C.c_double,C.c_uint64,C.c_int,CB,P,P]
 def run(self,ct,rule,A,crib,cap=10,maxnodes=100000000,maxhits=8,N=83,domain=None,allowed=None,canonical=True,ties=()):
  lengths=list(map(len,ct));known=[]
  for row,pr in zip(ct,crib):known+=pr+[-1]*(len(row)-len(pr))
  assert len(known)==sum(lengths);hits=[];errors=[]
  def emit(w,q,p,n):
   try:
    ww=list(C.cast(w,C.POINTER(C.c_int))[:6]);qq=list(C.cast(q,C.POINTER(C.c_int))[:N]);flat=list(C.cast(p,C.POINTER(C.c_int))[:n]);at=0;pt=[]
    for length in lengths:pt.append(flat[at:at+length]);at+=length
    hits.append(dict(word=ww,q=qq,plaintext=pt))
   except BaseException as e:errors.append(repr(e))
  cb=CB(emit);st=(C.c_uint64*10)();depth=(C.c_int*len(ct))();t=time.monotonic()
  self.lib.search973(N,A,RULES.index(rule),len(ct),integers(lengths),integers(sum(ct,[])),integers(known),integers(sum(allowed,[]))if allowed else None,integers(roots(ct,ties))if ties else None,domain or A,int(canonical),cap,maxnodes,maxhits,cb,st,depth)
  assert not errors,errors
  stats=dict(zip(['nodes','phaseA','phaseB','leaves','bindings','prefix_rejects','capped','solution_limit','prefix_events','motion_cache'],map(int,st)))
  status='UNKNOWN'if stats['capped']else'WITNESS_LIMIT'if stats['solution_limit']else'LEGAL'if hits else'EMPTY'
  return dict(status=status,seconds=time.monotonic()-t,stats=stats,hits=hits,depth=list(depth),exhaustive=not(stats['capped']or stats['solution_limit']))
if __name__=='__main__':
 stage('stage1_compile',lambda:subprocess.run(['clang++','-std=c++17','-O3','-dynamiclib',str(ROOT/'scripts/mtn973_engine.cpp'),'-o',str(G/'engine.dylib')],check=True))
