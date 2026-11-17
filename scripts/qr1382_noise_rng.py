"""Finite standard PRNG and normal-transform implementations for QRORB probes."""
from qr1382_common import *
import numpy as np
def uniform(kind,seed,n):
    if kind=='numpy_PCG64':return np.random.default_rng(seed).random(n)
    if kind=='MT19937':return np.random.RandomState(seed).random_sample(n)
    s=(seed or 1) if kind in ('MINSTD','xorshift32') else seed
    out=np.empty(n,float)
    for i in range(n):
        if kind=='MSVC':s=(214013*s+2531011)&0xffffffff;v=(s>>16)&32767;out[i]=(v+.5)/32768
        elif kind=='ANSI':s=(1103515245*s+12345)&0x7fffffff;out[i]=(s+.5)/2147483648
        elif kind=='NR_LCG':s=(1664525*s+1013904223)&0xffffffff;out[i]=(s+.5)/4294967296
        elif kind=='MINSTD':s=(16807*s)%2147483647;out[i]=(s+.5)/2147483647
        elif kind=='xorshift32':
            s^=(s<<13)&0xffffffff;s^=s>>17;s^=(s<<5)&0xffffffff;s&=0xffffffff;out[i]=(s+.5)/4294967296
    return out

def normal_forms(u,n):
    a=u[:2*n:2];b=u[1:2*n:2];radius=np.sqrt(-2*np.log(a));angle=2*np.pi*b
    box=np.column_stack([radius*np.cos(angle),radius*np.sin(angle)]).reshape(-1)[:n]
    # Marsaglia polar, with retained second variate; deterministic acceptance.
    ab=2*u[:2*n].reshape(-1,2)-1;s=(ab*ab).sum(1);keep=(s>0)&(s<1)
    polar=(ab[keep]*np.sqrt(-2*np.log(s[keep])/s[keep])[:,None]).reshape(-1)[:n]
    summed=(u[:12*n].reshape(n,12).sum(1)-6)
    return {'Box_Muller':box,'Marsaglia_polar':polar,'sum_12_uniforms':summed}
