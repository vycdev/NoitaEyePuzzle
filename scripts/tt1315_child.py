"""One unchanged 1283 puzzle call with observational trajectory snapshots."""
from tt1315_common import *
import numpy as np, signal
from scipy.optimize import linear_sum_assignment
defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals())
defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
def prepare(packet,stem,seconds,seed):
    p=dict(packet);p['crib']=[];p['ciphertext']=[]
    for row,ct in zip(packet['crib'],packet['ciphertext']):
        size=next((j for j,x in enumerate(row) if x is None),len(row));p['crib'].append(row[:size]);p['ciphertext'].append(ct[:size])
    T,Q,meta=joint_relax(p,seconds=seconds,seed=seed,max_iterations=480)
    np.savez(str(stem)+'.soft.npz',T=T,Q=Q);write(str(stem)+'.soft.json',meta)
    Path(str(stem)+'.soft.txt').write_text(' '.join(map(str,[packet['n'],packet['a'],*packet['readers'],*Q.ravel(),*T.ravel()]))+'\n')
    return Path(str(stem)+'.soft.txt')
def solve(ip,op,cap,seed,warm_from=None):
    start=float(os.environ.get('TT1298_STARTED_MONO',time.monotonic()));p=read(ip);op=Path(op);child=None
    import ctypes
    try:os.nice(10)
    except PermissionError:pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos is not None:qos(9,0)
    def remaining():return cap-(time.monotonic()-start)
    def interrupted(*_):raise TimeoutError('OUTER_INCLUSIVE_CAP')
    signal.signal(signal.SIGTERM,interrupted)
    stem=op.with_suffix('');ni=Path(str(stem)+'.native_input');no=Path(str(stem)+'.native_output');warm=Path(str(stem)+'.warm');native_input(p,ni)
    try:
        if warm_from:
            out=read(warm_from);warm.write_text(' '.join(map(str,out['key']['q']+sum(out['key']['T'],[])))+'\n')
        elif any(x is not None for rr in p['crib'] for x in rr):
            soft=prepare(p,stem,min(120.,remaining()-30),seed)
            clock('round_child',solver=True,tag=op.stem)
            subprocess.run([str(G/'search'),'--round',str(soft),str(warm)],check=True,timeout=max(1,remaining()-20))
            vals=list(map(int,warm.read_text().split()));n=p['n'];assert legal(dict(q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(p['a'])]),n,p['a'])
        clock('search_child',solver=True,tag=op.stem)
        env=os.environ.copy();env['TT1298_OFFSET']=str(time.monotonic()-start)
        child=subprocess.Popen([str(G/'search'),str(ni),str(G/f'lm_{p["language"]}.bin'),str(no),str(max(.01,remaining()-3)),str(seed),str(warm)],env=env)
        child.wait(timeout=max(1,remaining()-1));assert child.returncode==0
        out=parse(no);assert legal(out['key'],p['n'],p['a']);out['certificate']=certificate(p,out['key'],out['plaintext']);out.update(seconds=time.monotonic()-start,seed=seed)
        assert out['seconds']<=cap;write(op,out)
    finally:
        if child is not None and child.poll() is None:child.kill();child.wait()
if __name__=='__main__':solve(sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5] if len(sys.argv)>5 else None)
