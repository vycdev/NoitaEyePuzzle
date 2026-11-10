"""Owned fitted-support entry point; pinned conversion and exact replay."""
import sp1265_solver as core
from sp1265_common import *
from sp1265_support import relax


def fitted_relax(p,seconds,*args,**kwargs):
 return relax(p,min(400.,p['cap']*2/3),*args,**kwargs)


core.relax=fitted_relax

if __name__=='__main__':
 p=read(sys.argv[2]);out=core.solve(p,sys.argv[3]);print(out['status'],round(out['seconds'],3),flush=True)
