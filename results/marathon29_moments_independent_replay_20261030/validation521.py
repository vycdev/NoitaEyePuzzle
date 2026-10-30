"""Post-seal verification of frozen code pins, provenance, numeric bounds and controls."""
import json,hashlib,subprocess,sys,os,datetime,math
from fractions import Fraction
from pathlib import Path
import numpy as np
from run521 import ROOT,GEN,pin,clock
from engine521 import operators

def main():
 clock('validation_start');freeze=json.loads((ROOT/'PREPILOT_FREEZE.json').read_text())
 for f,h in freeze['files'].items():assert hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==h
 k=Path('results/rising_hazard_theory_20261030/NATURAL_K.json');ks=json.loads(Path('results/rising_hazard_theory_20261030/PILOT_SEAL.json').read_text())['source_laws'];assert pin(k)=={x:ks[x] for x in ('bytes','sha256')}
 env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
 tests={}
 for script in ('control521.py','supplement521.py','register_controls521.py'):
  tests[script]=subprocess.check_output([sys.executable,str(ROOT/script)],env=env,text=True).strip()
 # Explicitly reject the common-weight diagonal in the unequal operator.
 u=np.array([[1,2,3,4,5,6,0],[1,2,3,5,4,6,0],[2,1,3,4,5,6,0]]);cnt=[1,2,3];h=np.eye(7)
 C,B,w,T,d=operators(u,cnt);actual=B(h);tmp=np.zeros((7,7))
 for x,v in zip(w,u):tmp+=x*h[v,:]
 out=np.zeros((7,7))
 for x,v in zip(w,u):out+=x*tmp[:,v]
 for x,v in zip(w,u):out-=x*h[np.ix_(v,v)]
 wrong=out/d;assert np.max(np.abs(wrong-actual))>0.01
 snap=json.loads((GEN/'snapshot.json').read_text());curves=json.loads((GEN/'curves.json').read_text());exact=json.loads((GEN/'exact.json').read_text());err=max(abs(x-float(Fraction(y))) for k,v in curves.items() for x,y in zip(v,exact[k]));assert err<1e-11
 bounds=[]
 for b in snap['books']:
  p=[x/sum(b['counts']) for x in b['counts']];s=sum(x*x for x in p);rho=(1+s)/(1-s);eps=2**-53;bound=10000*eps/(1-s)*64*sum(rho**i for i in range(65));bounds.append({'book':b['book'],'squared_mass':s,'rho':rho,'lag_error_bound':bound})
 assert max(x['lag_error_bound'] for x in bounds)<2e-5
 result={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prepilot_pins':'PASS','natural_k_authenticated':pin(k),'tests':tests,'wrong_pi_diagonal_mutant':'REJECTED','max_float_vs_exact_first8':err,'float_bounds':bounds}
 (ROOT/'VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n');clock('validation_checkpoint',status='PASS')
if __name__=='__main__':main()
