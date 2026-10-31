print('773_VALIDATION_DIRECTORY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
r=read('REPAIRS.json');r.append(dict(kind='no_value',number=4,values_unchanged=True,description='Independent validation passed decoder,8000 seed-regenerated values,all returned class replays and9 beam controls, then the empty-directory summary writer lacked generated/tmp and raised FileNotFoundError. Preserve attempted rebuild, create its task-local temporary directory and repeat validation; original measured files unchanged. Overall FAILED_CONTROL already applies.'));save('REPAIRS.json',r);clock('validation_directory_checkpoint')
