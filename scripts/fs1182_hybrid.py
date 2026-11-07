"""One exact engine: native Hall/MRV propagation then complete CDCL search."""
import fs1182_solver as base
from fs1182_sat import sat_native
from fs1182_common import *
old_native=base.native

def hybrid(sp,seconds,tag):
 start=time.monotonic();r=old_native(sp,min(.05,seconds),tag+'_hall')
 if r['status']!='CAPPED':return r|dict(backend='native_Hall_MRV')
 left=seconds-(time.monotonic()-start)
 if left<=.005:return r
 rr=sat_native(sp,left,tag+'_cdcl');rr['native_prefix']={k:v for k,v in r.items() if k not in ('q','segments')};rr['seconds']=time.monotonic()-start
 return rr
base.native=hybrid
if __name__=='__main__':
 spec=read(sys.argv[1]);out=sys.argv[2]
 if (G/'withdraw_hybrid_v1_pilot').exists() and spec.get('tag','').startswith('hpilot_'):
  write(out,dict(status='SKIPPED_BACKEND_REVISION',seconds=0.0,trace=[dict(reason='Hand CNF pilot retained; native automaton backend fresh pilot follows.')]))
  sys.exit(0)
 if 'native_spec' in spec:r=hybrid(spec['native_spec'],spec['seconds'],spec['tag'])
 else:r=base.solve(**spec)
 write(out,r)
