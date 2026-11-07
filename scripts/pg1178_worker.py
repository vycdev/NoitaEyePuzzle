"""Run the unmodified 1174 puzzle decoder in this campaign's output area."""
from pg1178_common import *
if __name__=='__main__':
    solver.solve(read(sys.argv[1]),sys.argv[2])
