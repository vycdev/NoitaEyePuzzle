import audit751 as A,reduce751 as R,law751 as Law,run751 as Run
from audit751 import *
import subprocess,sys,copy
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';OLD=ROOT/'results/flat_arm_redteam_20261030'
START=datetime.datetime(2026,10,31,0,55,0,tzinfo=datetime.timezone.utc)
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);z={'stage':stage,'utc':now.isoformat(),'charged_seconds':(now-START).total_seconds()}
 with (D/'CLOCK.jsonl').open('a') as f:f.write(canon(z)+'\n')
 assert z['charged_seconds']<12600,'hard awake limit';return z
def save(name,v):
 p=D/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
for mod in (A,R,Law,Run):mod.D=D;mod.G=G;mod.clock=clock;mod.save=save
predict_total=Law.predict;legal=Law.legal
score=A.score;codec=A.codec
augment=R.augment
# Imports above are pinned and unedited; only output/clock globals are redirected.
def node(mode,jobs,name):
 p=G/(name+'.jobs.json');p.write_text(canon(jobs));out=G/(name+'.jsonl');t=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'factory754.cjs'),mode,str(p),str(out)],check=True)
 return out,time.monotonic()-t
def readrows(path):return [json.loads(l) for l in open(path)]
def ledger(**kw):
 p=D/'CONTROL_LEDGER.json';v=json.loads(p.read_text()) if p.exists() else {};v.update(kw);v['utc']=clock('ledger')['utc'];save('CONTROL_LEDGER.json',v);(D/'CONTROL_LEDGER.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'\n');return v
def state():
 p=D/'CONTROL_LEDGER.json';assert hashlib.sha256(p.read_bytes()).hexdigest()==(D/'CONTROL_LEDGER.sha256').read_text().strip();return json.loads(p.read_text())
