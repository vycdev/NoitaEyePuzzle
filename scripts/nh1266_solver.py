"""Owned timed child entry point for TCHORIZON synthetic puzzles."""
from nh1266_common import *
if __name__=='__main__':
 p=read(sys.argv[2]);output=sys.argv[3]
 if sys.argv[1]=='diag':
  from nh1266_diag import solve
 else:
  from nh1266_layered import solve
 out=solve(p,output);print(out['status'],out['seconds'],flush=True)
