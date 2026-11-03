from jlr962_run import *
clock('stage2_before_overlap_independent_calibration')
r=call('K_plant0',supplied('plant0','K'),600);charge(r['tag'],r['seconds']);write(D/'EARLY_ARM_CHECKPOINT.json',r);clock('early_arm_complete',status=r['status'])
