import sys;sys.dont_write_bytecode=True
"""Create only task-local IO/cache directories. Committed sources need no copying."""
from hy1019_common import *
if __name__=='__main__':
 print(canon(dict(root=str(ROOT),generated=str(G),single_worker=True,python=sys.version)))
