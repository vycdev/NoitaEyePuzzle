print('773_START_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))

from common773 import *
save('START.json',dict(utc='2026-10-31T11:05:57Z',epoch=1793444757,cap_seconds=12600,delivery_reserve_seconds=1500,namespace=773000000))
clock('stage0_before')
