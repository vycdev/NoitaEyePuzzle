"""Owned unchanged copy-preserving parent-null constructor; no Eye reads."""
from m101_1175_common import *
from m101_1175_measure import independent_detect
import copy

defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp'},globals())
defs(ROOT/'scripts/cm1164_inputs.py',{'pattern','parent_null'},globals())
if __name__=='__main__':
 x=read(sys.argv[1]);a=parent_null(x['parent'],x['seed']);b=parent_null(x['parent'],x['seed']);assert a==b;write(sys.argv[2],a|dict(seed_replayed=True))
