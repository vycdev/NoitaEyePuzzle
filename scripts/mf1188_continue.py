"""Sequential stage controller; only one owned numerical child at a time."""
from mf1188_common import *
if __name__=='__main__':
 from mf1188_stage2 import main as stage2
 from mf1188_stage3 import main as stage3
 from mf1188_stage4 import main as stage4
 from mf1188_ternary import main as ternary
 from mf1188_hybrid_controls import main as hybrid_controls
 from mf1188_probe_controls import main as probe_controls
 hybrid_controls();probe_controls();stage2();stage3();stage4();ternary()
