"""Pinned1265 fitted pipeline with only the tested reader-feasible selector applied."""
from cg1268_common import *
import cg1268_solver as core
from cg1268_support import relax
def fitted_relax(p,seconds,*args,**kwargs):
 return relax(p,min(400.,p['cap']*2/3),*args,**kwargs)
core.relax=fitted_relax
if __name__=='__main__':
 p=read(sys.argv[1]);out=core.solve(p,sys.argv[2]);print(out['status'],out['seconds'],flush=True)
