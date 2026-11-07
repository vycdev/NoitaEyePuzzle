"""Unchanged strict copy-preserving parent-null builder; input supplied only."""
from m102_1181_common import *
from m102_1181_measure import independent_detect
import copy
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp'},globals())
defs(ROOT/'scripts/cm1164_inputs.py',{'pattern','parent_null'},globals())
if __name__=='__main__':
 x=read(sys.argv[1]);a=parent_null(x['parent'],x['seed']);b=parent_null(x['parent'],x['seed']);assert a==b;write(sys.argv[2],a|dict(seed_replayed=True))
