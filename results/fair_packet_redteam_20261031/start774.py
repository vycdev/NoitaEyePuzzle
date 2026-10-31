print('774_START_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
start=datetime.datetime(2026,10,31,11,50,5,tzinfo=datetime.timezone.utc)
save('START.json',dict(utc=start.isoformat(),epoch=start.timestamp(),limit=14400,delivery_reserve=1500,clock='conservative UTC-as-awake on owner-described nonsleeping Mac',namespace=774000000,owner_restart='continue same window'))
save('REPAIRS.json',[])
save('PROTOCOL.json',dict(cells=['OPEN_A4','CLOSED_A4','OPEN_A3','CLOSED_A3'],packets_per_cell=8,cap_cpu=240,node_cap=20000,census_draws=10000,all_bindings_draws=64,all_bindings_cap=20000,methods=['kissat404','sampler'],source='unchanged753 probability >0',conditioning='OPEN sampler rejects keys without any S or recipe crossing; CLOSED unconditioned',selection='unchanged model518 consecutive plant tags; first come by ciphertext shape only',stage_seconds=[1200,2100,900,7500,900,1500],post_hoc=['OPEN/CLOSED from exposed packets','cell sizes','conditioning on a crossing'],weight=0))
clock('stage0_start')
