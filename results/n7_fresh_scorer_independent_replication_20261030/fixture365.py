import hashlib, importlib.util, json, os, sys, time
from pathlib import Path
D=Path(__file__).resolve().parent
os.environ.update({k:'1' for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS')})
sys.path.insert(0,str(D))
sys.path.insert(0,str(D/'dependencies'))
import model
from scorer365 import likelihood
p=model.params(7); p['lengths']=[x*4 for x in p['lengths']]
packet,answer=model.plant(p,365000000)
t=time.monotonic(); score=likelihood(p,answer['plaintext']); duration=time.monotonic()-t
out={'tag':365000000,'source_exact':str(score),'seconds':duration,'input_sha256':model.sha([p,packet['ciphertext']]),'text_sha256':model.sha(answer['plaintext'])}
(D/'INDEPENDENT_FIXTURE_SEAL.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out))
