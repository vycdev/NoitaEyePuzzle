print('765_SETUP_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,os,time,json,hashlib,shutil,datetime
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));B=D.parent/'low_density_discovery_20261031'
for n in ['code','solver','evaluator','references','oracle','tmp','cache','rebuild']:(D/'generated'/n).mkdir(exist_ok=True)
def save(n,x):(D/n).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
pins=[]
def cp(src,dst):
 p=D/dst;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p);pins.append(dict(source=str(src.relative_to(D.parents[1])),copy=dst,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
for n in ['adapter749.py','direct749.py','runtime749.py','consumers749.py','methods753.py','count753.py']:cp(B/n,n)
for n in ['sat555.py','encoder517.py','encoder476.py','source_probability.py','source_bounds.py','common555.py','core738.py','model518.py']:cp(B/'generated/code'/n,'generated/code/'+n)
bench=json.loads((B/'BENCH.json').read_text())['rows'];selected=[x for x in bench if x['tag']<463000012]+[x for x in bench if x['tag'] in [753100000,753100001,753100300,753100301]]
for r in selected:
 tag=r['tag'];cp(B/f'generated/solver/packet{tag}.input.json',f'generated/solver/packet{tag}.input.json');cp(B/r['reference'],r['reference']);cp(B/f'generated/references/witness{tag}.json',f'generated/references/witness{tag}.json')
for tag in [749200000,749200001,749200100,749200101]+list(range(753500000,753500006)):
 cp(B/f'generated/solver/packet{tag}.input.json',f'generated/solver/packet{tag}.input.json')
for n in ['FRESH_INPUT_SEAL.json','STAGE1_ROWS.json','ORACLE_ROWS.json','SCREEN_N9_SELECTION.json','M3_COUNTS.json']:cp(B/n,'generated/references/'+n)
save('BENCH_INPUTS.json',selected);save('COPY_PINS.json',pins)
if not (D/'START.json').exists():save('START.json',dict(utc='2026-10-31T06:45:07+00:00',monotonic=time.monotonic()-(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime(2026,10,31,6,45,7,tzinfo=datetime.timezone.utc)).total_seconds(),cap_seconds=14400,delivery_reserve=1500))
save('REPAIRS.json',[]);save('CONTROL_LEDGER.json',dict(status='PENDING',sealed=False,repairs={'logic':0,'no_value':0,'formatting':0},excluded={}))
from runtime749 import calibration,clock
for _ in range(3):calibration()
clock('stage0_setup_checkpoint')
print('765_SETUP_DONE',flush=True)
