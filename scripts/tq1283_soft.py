"""Optional known-prefix proposal; never imports historical practice answers."""
from tq1283_common import *
import numpy as np
from scipy.optimize import linear_sum_assignment
defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals())
defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
def prepare(packet,stem,seconds):
    # Only explicitly supplied prefix letters enter the smoother. Unknown
    # suffixes and their observations do not enter this known-text proposal.
    p=dict(packet);p['crib']=[];p['ciphertext']=[]
    for row,ct in zip(packet['crib'],packet['ciphertext']):
        size=next((j for j,x in enumerate(row) if x is None),len(row))
        p['crib'].append(row[:size]);p['ciphertext'].append(ct[:size])
    T,Q,meta=joint_relax(p,seconds=seconds,seed=1283,max_iterations=480)
    # Preserve full unrounded tables for reproducibility, not as certificates.
    np.savez(str(stem)+'.soft.npz',T=T,Q=Q)
    write(str(stem)+'.soft.json',meta)
    z=[str(packet['n']),str(packet['a']),*map(str,packet['readers']),*map(str,Q.ravel()),*map(str,T.ravel())]
    Path(str(stem)+'.soft.txt').write_text(' '.join(z)+'\n')
    return Path(str(stem)+'.soft.txt')
