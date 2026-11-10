"""Independent unchanged physical recount on the source-disjoint restart."""
from tq1283_v2_common import *
from tq1283_v2_model import source,lm_score
import numpy as np
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection','run'},globals())
if __name__=='__main__':run(live=False)
