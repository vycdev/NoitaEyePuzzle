print('774_ORACLE_SAMPLER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sampler774 import *
tag=int(sys.argv[1]);pk=packet(tag);key=json.loads((D/f'generated/oracle/{tag}.key.json').read_text());t=time.process_time();x=dl(key,pk['ciphertext'],cap=2000000,all_bindings=True);hits=[]
for comp in x['completions']:
 one={**x,'completions':[comp]};hit=accepted(pk['params'],key,pk['ciphertext'],one)
 if hit:hits.append(hit);break
save(f'generated/solver/oracle_sampler_{tag}.output.json',dict(tag=tag,classes=hits,DL=x['DL'],bindings=x['bindings'],capped=x['capped'],cpu=time.process_time(),search_cpu=time.process_time()-t,supplied='all actions/readers only; no plaintext used'))
