import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import analysis as A, numpy as np, math,json,datetime
from scipy.stats import beta
from pathlib import Path
O=Path(__file__).resolve().parent;design=json.loads((O/'CAPABILITY_DESIGN.json').read_text());signs=A.fixed_signs();r=np.random.default_rng(205000003);vectors=r.integers(0,2,(4096,32),dtype=np.int16);hits=[0,0];so=[0,0]
for v in vectors:
 for j,d in enumerate((10*v,5*(2*v-1))):
  p=A.sign_test(d,signs); s=A.holm([p]*3)[0]<.01;so[j]+=s;hits[j]+=s and abs(float(d.mean()))>=3
ci=lambda k:[float(beta.ppf(.025,k,4097-k)) if k else 0.,float(beta.ppf(.975,k+1,4096-k)) if k<4096 else 1.]
exact_power_upper=sum(math.comb(32,k) for k in range(10,33))/2**32
null_bound=2*sum(math.comb(32,k) for k in range(7))/2**32
out=dict(design=design,power_successes=hits[0],power=hits[0]/4096,power_95_exact_binomial_interval=ci(hits[0]),null_advances=hits[1],null_rate=hits[1]/4096,null_95_exact_binomial_interval=ci(hits[1]),sign_only_successes=so,effect_only_exact_power_ceiling=exact_power_upper,exact_null_upper_bound_from_effect_filter=null_bound,zero_p=A.sign_test([0]*32,signs),constant_p=A.sign_test([5]*32,signs),interpretation='Common-arm perfect-structure sensitivity only. Exact null bound uses |mean|>=3 and applies regardless of fixed sign vectors; null is the declared +/-5 symmetric law.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
out['pass']=out['power']>=.8 and null_bound<=.01
(O/'CAPABILITY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
