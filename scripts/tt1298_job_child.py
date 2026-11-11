"""The frozen 1283 segment mathematics, under long-job owned storage."""
from tt1298_job_common import *
import numpy as np, signal
from scipy.optimize import linear_sum_assignment
defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals())
defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},globals())
if __name__=='__main__':solve(sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5] if len(sys.argv)>5 else None)
