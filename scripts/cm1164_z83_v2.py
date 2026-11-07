"""Prefix-verifier repair only; the exact additive model/selection is unchanged."""
from cm1164_common import *
import cm1164_z83 as base
_original_verify=base.verify
def verify(key,pt,ct,crib=None):
    # Unobserved suffix rows do not belong to a truncated prefix witness.
    clipped=None if crib is None else [row[:len(pt[b])] for b,row in enumerate(crib)]
    return _original_verify(key,pt,ct,clipped)
base.verify=verify
from cm1164_z83 import *
if __name__=='__main__':write(sys.argv[2],consume(read(sys.argv[1])))
