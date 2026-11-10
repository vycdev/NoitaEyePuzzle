"""Unchanged predeclared fresh supplied-prefix selection under v2 paths."""
from tq1283_v2_common import *
from tq1283_v2_run import launch_batch,grade
from tq1283_v2_model import make
defs(ROOT/'scripts/tq1283_known_fresh.py',{'plan','run'},globals())
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='plan':plan()
    else:run()
