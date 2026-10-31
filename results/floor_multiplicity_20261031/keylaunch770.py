print('770_KEYLAUNCH_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,shutil
os.execv(shutil.which('node'),['node','--single-threaded','--v8-pool-size=1','--report-on-fatalerror','--report-directory=results/floor_multiplicity_20261031/generated/tmp','results/map_corner_redteam_20261031/keys759.cjs',*sys.argv[1:]])
