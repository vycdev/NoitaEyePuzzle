"""Same timed decoder and prefix smoother under source-disjoint owned paths."""
from tq1283_v2_common import *
import numpy as np,types,signal
from scipy.optimize import linear_sum_assignment
ss=dict(globals())
defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ss)
defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ss)
defs(ROOT/'scripts/tq1283_soft.py',{'prepare'},ss)
soft=types.ModuleType('tq1283_soft');soft.__dict__.update(ss);sys.modules['tq1283_soft']=soft
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse','solve'},globals())
if __name__=='__main__':solve(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 1200)
