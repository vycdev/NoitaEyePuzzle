import pathlib,sys
from run_pipeline import stage,same,GEN
stage(GEN/'driver_dev',[400000000,400000001]);stage(GEN/'driver_dev_rebuild',[400000000,400000001]);same(GEN/'driver_dev',GEN/'driver_dev_rebuild')
print('two-group export/score/table/prose empty-directory replay PASS')
