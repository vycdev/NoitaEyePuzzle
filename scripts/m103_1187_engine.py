"""Final exact engine adapter: Hall/MRV bitsets and native CP-SAT automata."""
import m103_1187_solver as base
from m103_1187_cp import cp_native
from m103_1187_models import *
original_native=base.native

def engine(sp,seconds,tag):
 start=time.monotonic()
 if sp.get('forbid_q') is None:
  r=original_native(sp,min(.05,seconds),tag+'_hall')
  if r['status']!='CAPPED':return r|dict(backend='native_Hall_MRV')
  rem=seconds-(time.monotonic()-start)
  if rem<=.01:return r
 else:rem=seconds;r={}
 rr=cp_native(sp,rem,tag+'_cp');rr['native_prefix']={k:v for k,v in r.items() if k not in ('q','segments')};rr['seconds']=time.monotonic()-start
 return rr
base.native=engine
if __name__=='__main__':
 spec=read(sys.argv[1]);out=sys.argv[2]
 if 'native_spec' in spec:r=engine(spec['native_spec'],spec['seconds'],spec['tag'])
 else:r=base.solve(**spec)
 write(out,r)
