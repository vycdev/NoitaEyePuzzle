"""One bounded fixed-name prefix smoother, then unchanged exact L1249 rounding."""
from bp1324_common import *
import numpy as np

defs(ROOT/'scripts/rx1254_soft.py',
     {'sinkhorn','evidence','initialise','em_step','relax'}, globals())

def main(ip,kp,op,seconds,seed):
    background();p=read(ip);key=read(kp);n=p['n']
    # The inherited fixed-name smoother uses glyph->origin; native keys invert it.
    prefix=dict(p,fixed_q=inverse(key['q']))
    prefix['crib']=[];prefix['ciphertext']=[]
    for cr,ct in zip(p['crib'],p['ciphertext']):
        size=next((i for i,x in enumerate(cr) if x is None),len(cr))
        prefix['crib'].append(cr[:size]);prefix['ciphertext'].append(ct[:size])
    T,meta=relax(prefix,seconds=seconds,seed=seed,max_iterations=240)
    Q=np.eye(n)[inverse(key['q'])]
    soft=Path(op).with_suffix('.soft.txt')
    soft.write_text(' '.join(map(str,[n,p['a'],*p['readers'],*Q.ravel(),*T.ravel()]))+'\n')
    np.savez(Path(op).with_suffix('.npz'),T=T,Q=Q)
    warm=Path(op).with_suffix('.warm')
    call([G/'search','--round',soft,warm],Path(op).stem+'_exact',30)
    rounded=warmkey(warm);assert rounded['q']==key['q'] and legal(rounded,n,p['a'])
    write(op,dict(key=rounded,smoother=meta,method='unchanged rx1254 fixed-name prefix smoother, unchanged1283 exact enumerative L1249 rounding'))

if __name__=='__main__':main(sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]))
