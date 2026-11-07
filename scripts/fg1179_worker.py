"""One numerical action per supervised child; no original Eye reads."""
from fg1179_common import *
import numpy as np,struct
if __name__=='__main__':
 action,ip,op=sys.argv[1:];x=read(ip);tick=time.monotonic()
 if action=='toff_filter':
  from fg1179_tfilter import Prefilter
  pf=Prefilter(x['ct']);out=dict(rows=[pf.run(e['crib'])for e in x['entries']])
 elif action=='pole_prepare':
  from fg1179_psolver import prepare
  out=dict(initial=prepare(dict(name='POLEFIX17',ct=x['ct']),x['binary']))
  if not(G/'menu/forward.bin').exists():
   from fg1179_pmodels import chart
   fw=np.load((G/'catalog_POLEFIX17').with_suffix('.forward.npy'));K=len(fw)
   with(G/'menu/forward.bin').open('wb')as f:
    f.write(struct.pack('<i',K))
    for ctx in range(-1,9):f.write((fw if ctx==-1 else np.array(chart(ctx),dtype=np.uint8)[fw]).tobytes())
 elif action=='menu':
  from fg1179_menu import main
  main();out=dict(status='PASS')
 else:raise ValueError(action)
 out['seconds']=time.monotonic()-tick;write(op,out)
