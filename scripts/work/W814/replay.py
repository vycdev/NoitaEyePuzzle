"""Verify the paired affine-index decisions using a separate implementation."""
from time import process_time as cpu
from setup814 import TMP,eyes,packets,save,load
from affine import checks,ct,P,I
from math import comb

lib=ct.CDLL(str(TMP/'independent.dylib'))
lib.recheck.argtypes=[I]*3+[P]*4+[ct.POINTER(ct.c_longlong),I,I]
lib.recheck.restype=I

def run(name,models,obs,end):
    st=cpu()
    cells=[]
    for m,(b,s,q) in enumerate(models):
        for f in (1,3):
            w=b''.join(r[f:f+16] for r in obs)
            z=(ct.c_longlong*8)()
            assert lib.recheck(83,9,16,b,s,q,w,z,-1,-1)
            assert sum(z[:5])==comb(6889,2)+1
            cells.append([m,f,*z])
            if cpu()>end: return None
    return dict(cpu=cpu()-st,cells=cells)

if __name__=='__main__':
    st=cpu()
    summary=dict(tiny=checks(lib.recheck),practice=48,checks_cpu=cpu()-st)
    print(summary,flush=True)
    stats=summary['packets']={}
    earlier=load('affine')['packets']
    rows,_=eyes()
    for name,laws,obs in packets(rows):
        result=run(name,laws,obs,st+450 if name!='eye' else cpu()+500)
        if result is None: break
        stats[name]=result
        print(name,result['cpu'],list(map(sum,zip(*result['cells'])))[2:],flush=True)
        for a,b in zip(result['cells'],earlier[name]['cells']):
            assert a[:3]==b[:3]
        save('replay',summary)
        if name=='label0' and result['cpu']*18+summary['checks_cpu']>450: break
