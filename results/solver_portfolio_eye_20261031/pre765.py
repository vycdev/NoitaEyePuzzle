print('765_PRE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,json,hashlib,time
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import *
from adapter749 import make_case
from oracle753 import map_units
clock('stage0_regeneration_before');replays=[]
for tag in [749200000,749200001,749200100,749200101,753100300,753100301]+list(range(753500000,753500006)):
 packet=read(f'generated/solver/packet{tag}.input.json');p=packet['params'];rep,ans,audit=make_case(p['n'],p['a'],p['m'],1,tag)
 data=(json.dumps(rep,sort_keys=True,indent=2)+'\n').encode();h=hashlib.sha256(data).hexdigest();assert h==digest(D/f'generated/solver/packet{tag}.input.json');save(f'generated/evaluator/packet{tag}.answer.json',ans);replays.append(dict(tag=tag,input_sha256=h,identical=True))
for tag in [749200000,749200001]:map_units(tag)
save('SEED_REGENERATION.json',dict(status='PASS',rows=replays));save('ORACLE_SEPARATION.json',dict(mapper='pinned oracle753.map_units, evaluator process only',production='worker765.py has six arguments and cannot accept a mapped file',oracle='oracleworker765.py requires owned generated/oracle path'))
for _ in range(3):calibration()
clock('stage0_regeneration_checkpoint')
