"""One inclusive 1200s puzzle call; only the initialization move prior changes."""
from ip1319_prior import *
import numpy as np, signal
from scipy.optimize import linear_sum_assignment
defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals())
defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
defs(ROOT/'scripts/tt1315_child.py',{'prepare'},globals())
def solve(ip,op,cap,seed,k):
    start=float(os.environ.get('IP1319_STARTED_MONO',time.monotonic()));p=read(ip);op=Path(op)
    import ctypes
    try:os.nice(10)
    except PermissionError:pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos is not None:qos(9,0)
    def remaining():return cap-(time.monotonic()-start)
    def interrupted(*_):raise TimeoutError('OUTER_INCLUSIVE_CAP')
    signal.signal(signal.SIGTERM,interrupted)
    stem=op.with_suffix('');ni=Path(str(stem)+'.native_input');no=Path(str(stem)+'.native_output');warm=Path(str(stem)+'.warm');native_input(p,ni)
    soft=prepare(p,stem,min(120.,remaining()-40),seed)
    meta=round_cap(soft,warm,k,seconds=min(90.,remaining()-20))
    write(str(stem)+'.prior.json',meta)
    # Penalty is confined to --round; the native objective/annealer is unchanged.
    with Path(str(stem)+'.native.log').open('w') as log:
        run_child([str(G/'search'),str(ni),str(G/f'lm_{p["language"]}.bin'),str(no),str(max(.01,remaining()-3)),str(seed),str(warm)],max(1,remaining()-1),'anneal_'+op.stem,stdout=log)
    out=parse(no);assert legal(out['key'],p['n'],p['a']);out['certificate']=certificate(p,out['key'],out['plaintext']);out.update(seconds=time.monotonic()-start,seed=seed,k=k,prior=meta)
    assert out['seconds']<=cap;write(op,out)
if __name__=='__main__':solve(sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]))
