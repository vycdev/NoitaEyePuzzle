"""Clamped-component1292 controls; input packets contain only authorized clues."""
from tw1299_common import *
import numpy as np, types, signal
from scipy.optimize import linear_sum_assignment
ss=dict(globals())
defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise','em_step','relax'},ss)
defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ss)
defs(ROOT/'scripts/tq1283_soft.py',{'prepare'},ss)
soft=types.ModuleType('tq1283_soft');soft.__dict__.update(ss);sys.modules['tq1283_soft']=soft
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse','solve'},globals())
original_solve=solve
def conditional(ip,op,cap):
    start=float(os.environ.get('TQ1283_STARTED_MONO',time.monotonic()));p=read(ip);op=Path(op);stem=op.with_suffix('');background()
    child=None
    def remaining():return cap-(time.monotonic()-start)
    def interrupted(*_):raise TimeoutError('INCLUSIVE_CAP')
    signal.signal(signal.SIGTERM,interrupted)
    ni=Path(str(stem)+'.native_input');no=Path(str(stem)+'.native_output');warm=Path(str(stem)+'.warm');native_input(p,ni)
    try:
        n=p['n'];a=p['a'];arm=p['arm']
        if arm=='B':
            #1254 stores glyph->reset position;1292 stores position->glyph.
            softpacket=dict(p,fixed_q=inverse(p['fixed_q']))
            T,meta=ss['relax'](softpacket,min(120.,remaining()-30),seed=1254,max_iterations=240)
            Q=np.full((n,n),1e-250)
            for r,g in enumerate(p['fixed_q']):Q[g,r]=1
            np.savez(str(stem)+'.soft.npz',T=T,Q=Q);write(str(stem)+'.soft.json',meta)
            softpath=Path(str(stem)+'.soft.txt');softpath.write_text(' '.join(map(str,[n,a,*p['readers'],*Q.ravel(),*T.ravel()]))+'\n')
            clock('round_B',solver=True,tag=op.stem)
            subprocess.run([str(G/'search_A'),'--round',str(softpath),str(warm)],check=True,timeout=max(1,remaining()-20))
        else:
            key=dict(q=list(range(n)),T=p['fixed_T'])
            warm.write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
        env=os.environ.copy();env['TW1299_MODE']=arm
        clock('native_'+arm,solver=True,tag=op.stem)
        child=subprocess.Popen([str(G/'search_BC'),str(ni),str(G/f'lm_{p["language"]}.bin'),str(no),str(max(.01,remaining()-3)),'1283',str(warm)],env=env)
        event('CHILDREN',dict(event='native_launch',tag=op.stem,pid=child.pid))
        child.wait(timeout=max(1,remaining()-1));assert child.returncode==0
        out=parse(no);assert legal(out['key'],n,a)
        assert arm!='B' or out['key']['q']==p['fixed_q']
        assert arm!='C' or out['key']['T']==p['fixed_T']
        out.update(legal_key=True,certificate=certificate(p,out['key'],out['plaintext']),seconds=time.monotonic()-start,arm=arm)
        out['status']='CERTIFIED' if out['certificate'] else 'CAPPED'
        assert out['seconds']<=cap;write(op,out)
    finally:
        if child is not None:
            if child.poll() is None:child.kill();child.wait()
            event('CHILDREN',dict(event='native_reap',tag=op.stem,pid=child.pid,returncode=child.returncode))
if __name__=='__main__':
    p=read(sys.argv[1]);cap=float(sys.argv[3])
    if p['arm']=='A':
        # The original solve function, smoother and native program are unchanged.
        # Its owned-storage binary is byte-equivalent to the1292 rebuild.
        original_solve(sys.argv[1],sys.argv[2],cap)
    else:conditional(sys.argv[1],sys.argv[2],cap)
