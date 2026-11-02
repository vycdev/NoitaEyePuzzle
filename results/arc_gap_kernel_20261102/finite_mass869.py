print('869_EXACT_MASS_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from codec869 import make_key
from kernel869 import probability,expected_counts
import numpy as np
from scipy.stats import beta
lib=C.CDLL(str(G/'native869_finite.dylib'));PI=C.POINTER(C.c_int);PD=C.POINTER(C.c_double)
lib.finite234869.argtypes=[PI,C.c_int,PI,PD];lib.finite_mass869.argtypes=[C.c_int,C.c_int,C.c_uint64,PI,PD,PD]
clock('stage2_finite_mass_before');tests=[]
for i in range(32):
 A=27 if i%2==0 else 30;k=make_key(seed('finite-mass-validation-v2',i),A);z=(C.c_double*3)();lib.finite234869((C.c_int*A)(*k['read']),A,(C.c_int*(83*A))(*sum(k['actions'],[])),z);p=expected_counts(k,4)[1:];error=float(np.max(np.abs(np.array(z)-p)));assert error<1e-13;tests.append(error)
write(D/'FINITE_MASS_KERNEL_CHECK.json',dict(n=32,max_error=max(tests),status='PASS'))
results=[]
for A in [27,30]:
 c=(C.c_int*4)();lo=(C.c_double*3)();hi=(C.c_double*3)();n=1000000;t=time.monotonic();lib.finite_mass869(A,n,seed('finite-prior-mass-v2',A),c,lo,hi);k=c[0];low=float(beta.ppf(.025,k,n-k+1))if k else 0.;high=float(beta.ppf(.975,k+1,n-k))if k<n else 1.
 z=dict(A=A,n=n,hits=k,p=k/n,bits=-math.log2(k/n)if k else None,exact95=[low,high],bits95=[-math.log2(high),-math.log2(low)if low else None],gate_counts=list(c),minimum=list(lo),maximum=list(hi),seconds=time.monotonic()-t,scope='Exact FIFO3 finite empty-FIFO iid fixed-key count expectations at gaps2,3,4. One unconditional I_ARC action draw for each of a million independent banks; integrated joint bank/action prior mass, not mass of banks whose action-averaged expectation is inside. Every reset startup clock is included; not a natural-source or finite-packet in-region event claim.');results.append(z);write(D/'PRIOR_MASS_FINITE.json',dict(results=results));checkpoint('stage2_finite_mass_A'+str(A),n=n,hits=k,seconds=z['seconds'])
checkpoint('stage2_finite_mass_complete')
