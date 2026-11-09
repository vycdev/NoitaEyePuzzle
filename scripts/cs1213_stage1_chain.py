"""Stage1 follow-on runs, serial with the existing counted wave."""
from cs1213_common import *
if __name__=='__main__':
 import cs1213_projection_checks as checks
 checks.main()
 import cs1213_separation as sep
 sep.nonalias(sep.designs()[0])
 import cs1213_stage1_sweeps as sweeps
 sweeps.main()
