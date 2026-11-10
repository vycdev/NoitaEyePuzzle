"""One timed practice-puzzle call, with optional supplied-prefix warm proposal."""
from tq1283_common import *
import signal
def native_input(packet,path):
    out=[str(packet['n']),str(packet['a']),str(len(packet['ciphertext'])),*map(str,packet['readers'])]
    for ct,crib in zip(packet['ciphertext'],packet['crib']):out.extend([str(len(ct)),*map(str,ct),*(str(-1 if x is None else x) for x in crib)])
    Path(path).write_text(' '.join(out)+'\n')
def parse(path):
    tokens=iter(Path(path).read_text().split());assert next(tokens)=='TQ1283';assert next(tokens)=='1'
    n,a,m=[int(next(tokens)) for _ in range(3)]
    seconds,when=[float(next(tokens)) for _ in range(2)];iterations,accepted,restarts=[int(next(tokens)) for _ in range(3)]
    objective,lm=[float(next(tokens)) for _ in range(2)];valid,known=[int(next(tokens)) for _ in range(2)]
    key=dict(q=[int(next(tokens)) for _ in range(n)],T=[[int(next(tokens)) for _ in range(n)] for _ in range(a)])
    pt=[[int(next(tokens)) for _ in range(int(next(tokens)))] for _ in range(m)]
    assert next(tokens,None) is None
    return dict(key=key,plaintext=pt,native_seconds=seconds,selected_at_native_seconds=when,proposals=iterations,accepted=accepted,restarts=restarts,objective=objective,lm=lm,reader_hits=valid,crib_hits=known)
def solve(ip,op,cap=1200):
    start=float(os.environ.get('TQ1283_STARTED_MONO',time.monotonic()));p=read(ip);op=Path(op);child=None
    import ctypes
    try:os.nice(10);nice_available=True
    except PermissionError:nice_available=False
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    qos_result=qos(9,0) if qos is not None else None
    def remaining():return cap-(time.monotonic()-start)
    def interrupted(*_):raise TimeoutError('OUTER_INCLUSIVE_CAP')
    signal.signal(signal.SIGTERM,interrupted)
    stem=op.with_suffix('');nativein=Path(str(stem)+'.native_input');nativeout=Path(str(stem)+'.native_output');warm=Path(str(stem)+'.warm')
    native_input(p,nativein)
    try:
        if any(x is not None for row in p['crib'] for x in row):
            from tq1283_soft import prepare
            soft=prepare(p,stem,min(120.,remaining()-30))
            clock('solver_round_child',solver=True,tag=op.stem)
            subprocess.run([str(G/'search'),'--round',str(soft),str(warm)],check=True,timeout=max(1,remaining()-20))
            vals=list(map(int,warm.read_text().split()));n=p['n'];a=p['a']
            assert legal(dict(q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(a)]),n,a)
        clock('solver_search_child',solver=True,tag=op.stem)
        child=subprocess.Popen([str(G/'search'),str(nativein),str(G/f'lm_{p["language"]}.bin'),str(nativeout),str(max(.01,remaining()-3)),'1283',str(warm)])
        child.wait(timeout=max(1,remaining()-1));assert child.returncode==0
        out=parse(nativeout);out['legal_key']=legal(out['key'],p['n'],p['a']);assert out['legal_key']
        out['certificate']=certificate(p,out['key'],out['plaintext'])
        out.update(status='CERTIFIED' if out['certificate'] else 'CAPPED',reason=None if out['certificate'] else 'BUDGET_NO_COMPLETE_CIPHERTEXT_DECODE',seconds=time.monotonic()-start,own_background_qos_result=qos_result,own_nice_available=nice_available)
        assert out['seconds']<=cap
        write(op,out)
    finally:
        if child is not None and child.poll() is None:child.kill();child.wait()
if __name__=='__main__':solve(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 1200)
