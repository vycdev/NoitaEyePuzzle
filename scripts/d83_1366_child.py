"""Unchanged1298 preparation and search, using only DECK83-owned files."""
from d83_1366_common import *
import numpy as np, signal
from scipy.optimize import linear_sum_assignment
defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals())
defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
defs(ROOT/'scripts/tt1298_child.py',{'prepare'},globals())
def solve(ip,op,cap,seed):
    background();start=time.monotonic();p=read(ip);op=Path(op);child=None
    def remaining():return cap-(time.monotonic()-start)
    def interrupted(*_):raise TimeoutError('OUTER_INCLUSIVE_CAP')
    signal.signal(signal.SIGTERM,interrupted)
    stem=op.with_suffix('');ni=Path(str(stem)+'.native_input');no=Path(str(stem)+'.native_output');warm=Path(str(stem)+'.warm');native_input(p,ni)
    try:
        if any(x is not None for row in p['crib'] for x in row):
            soft=prepare(p,stem,min(120.,remaining()-30),seed)
            call([G/'search','--round',soft,warm],op.stem+'_round',max(1,remaining()-20))
            vals=list(map(int,warm.read_text().split()));n=p['n'];assert legal(dict(q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(p['a'])]),n,p['a'])
        clock('search_'+op.stem,True);env=os.environ.copy();env['TT1298_OFFSET']=str(time.monotonic()-start)
        beg=time.monotonic();child=subprocess.Popen([str(G/'search'),str(ni),str(G/f'lm_{p["language"]}.bin'),str(no),str(max(.01,remaining()-3)),str(seed),str(warm)],env=env)
        event('CHILDREN',dict(event='launch',tag=op.stem+'_native',pid=child.pid,cap=max(1,remaining()-1)))
        try:child.wait(timeout=max(1,remaining()-1))
        finally:
            if child.poll() is None:child.kill();child.wait()
            event('CHILDREN',dict(event='reap',tag=op.stem+'_native',pid=child.pid,returncode=child.returncode,seconds=time.monotonic()-beg))
        assert child.returncode==0
        out=parse(no);assert legal(out['key'],p['n'],p['a']);out.update(seconds=time.monotonic()-start,seed=seed)
        assert out['seconds']<=cap;write(op,out)
    finally:
        if child is not None and child.poll() is None:child.kill();child.wait()
if __name__=='__main__':solve(sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]))
