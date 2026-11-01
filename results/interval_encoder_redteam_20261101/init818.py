print('INIT_818',flush=True)
import time,json,hashlib
from datetime import datetime,timezone
from pathlib import Path
D=Path(__file__).resolve().parent
start=datetime(2026,11,1,10,36,22,tzinfo=timezone.utc)
now=datetime.now(timezone.utc)
payload={'start_utc':start.isoformat(),'monotonic':time.monotonic()-(now-start).total_seconds(),
         'hard_awake_seconds':10800,'science_cutoff_seconds':9000,'cpu_limit_seconds':600,
         'preparation_cpu_charge':30,'delivery_cpu_reserve':60,'initial_head':'ee66742df091efa85ceda8a90c35542758441f38'}
(D/'START.json').write_text(json.dumps(payload,sort_keys=True,indent=2)+'\n')
for p in D.glob('*.py'): compile(p.read_text(),str(p),'exec')
(D/'CHECKPOINT_specification.json').write_text(json.dumps({'utc':now.isoformat(),
 'proof_sha256':hashlib.sha256((D/'PROOF.md').read_bytes()).hexdigest(),
 'status':'OWNED_PROOF_COMPLETE','historical_scientific_code_unopened':True,
 'exposure_boundary':'spec816.py literal recipes only; explanatory note outcomes known'},sort_keys=True,indent=2)+'\n')
print('SPECIFICATION_CHECKPOINT_WRITTEN',flush=True)
