"""Initialize receipts in a fresh replay directory; never overwrite delivery."""
from pathlib import Path
import datetime as dt,time,json,hashlib,shutil

def run():
 O=Path(__file__).resolve().parent;P=O.with_name('discriminator_ceiling_v2_20261029')
 assert not (O/'START.json').exists(),'Use a fresh results directory for replay.'
 def pin(p):
  b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
 def save(n,z):
  with (O/n).open('x') as f:json.dump(z,f,indent=2);f.write('\n')
 now=dt.datetime.now(dt.timezone.utc)
 save('START.json',dict(start_utc=now.isoformat(),start_monotonic_estimate=time.monotonic(),cap_seconds=12600,step=346,worker_limit=1))
 for d in ['generated/tmp','generated/cache']:(O/d).mkdir(parents=True,exist_ok=True)
 names=['common.py','features.py','legacy_counters.py','learn.py','physical.py','card_reference.py','study.py','worker.cjs','worker_factors.cjs','v2.py','main_v2.py','FEATURE_SEAL.json','INPUTS.json','INPUT_CLOSURE.json']
 for n in names:
  if (O/n).exists():assert (O/n).read_bytes()==(P/n).read_bytes(),n
  else:shutil.copyfile(P/n,O/n)
 access=json.loads((P/'ACCESS.json').read_text());access.update(own_directory=str(O),forbidden_running_steps=[332,344,343,316,330,339,335,341]);save('ACCESS.json',access)
 files=['features.py','legacy_counters.py','learn.py','physical.py','card_reference.py','study.py','worker.cjs','worker_factors.cjs','PROTOCOL_V2.json','FEATURE_SEAL.json','INPUTS.json','INPUT_CLOSURE.json','TRAINING_FAILURES.json','TRAINING_INVENTORY.json']
 files+=['generated/'+n for n in ['train_jobs.json','train_packets.jsonl','train_features.pkl','train_with_omissions.pkl','test_jobs.json','test_packets.jsonl','test_features.pkl','partial_training_models_NOT_FOR_EYE.pkl']]
 pins=[pin(P/n) for n in files]
 for n in ['INPUTS.json','INPUT_CLOSURE.json','FEATURE_SEAL.json']:
  for q in json.loads((P/n).read_text())['files']:assert pin(Path(q['path']))==q
 save('INPUT_PIN.json',dict(utc=now.isoformat(),files=pins,eye_reads=0,scope='Exact step326 synthetic inputs and declared public closure only.'))

if __name__=='__main__':run()
