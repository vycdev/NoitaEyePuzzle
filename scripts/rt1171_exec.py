"""Replace this direct monitored child with the owned single-thread native."""
from rt1171_common import *
method=sys.argv[1]
assert method in ('X','Y','YFIX','CENSUS')
os.execv(str(G/f'rt1171_{method.lower()}'),[str(G/f'rt1171_{method.lower()}'),*sys.argv[2:]])
