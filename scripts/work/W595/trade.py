from target import accept
from verify import load
from common import *

def trial(q,m,seed,seconds):
    d=load('pareto')['data'][str(q)]
    raw=' '.join(map(str,[q,m,d['scale'],d['tax'],d['capacity'],seconds,seed,*d['weights']]))
    t=time.monotonic()
    v=subprocess.check_output([BULK/'pareto',BULK/'ranks2'],input=raw.encode())
    status,columns,nodes,budget,*sol=map(int,v.split())
    res=dict(q=q,m=m,seed=seed,cap=seconds,seconds=time.monotonic()-t,status=status,columns=columns,nodes=nodes,budget=budget)
    print(res,flush=True)
    if status==1:
        w=[sorted(labels(c)) for c in sol]
        result=accept(w,'cells',m)
        assert result['scores']['pools']<=q
        res.update(result)
    save(f'trade_{q}_{m}_{seed}',res)

if __name__=='__main__':
    for s in sys.argv[1:]:trial(*map(int,s.split(',')))
