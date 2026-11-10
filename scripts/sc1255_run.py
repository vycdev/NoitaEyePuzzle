"""Strict inclusive process budget around the single-thread SWAPCEGAR worker."""
from sc1255_common import *


def solve(p,B,seconds,tag,fixed=None,enumerate_all=False):
    start=time.monotonic();ip=G/'inputs'/(tag+'.solver.json');op=G/'outputs'/(tag+'.worker.json')
    assert not ip.exists() and not op.exists(),'Retained calls may not be overwritten'
    write(ip,dict(packet=p,B=B,fixed=fixed,seconds=max(.01,seconds-2),tag=tag,enumerate_all=enumerate_all))
    log=G/'outputs'/(tag+'.log')
    with log.open('wb') as f:
        child=subprocess.Popen([PY,'-B','scripts/sc1255_run.py','worker',str(ip),str(op)],stdout=f,stderr=subprocess.STDOUT)
        try:code=child.wait(timeout=max(.01,seconds-(time.monotonic()-start)))
        except subprocess.TimeoutExpired:
            child.kill();code=child.wait()
            progress=G/'outputs'/(tag+'.progress.json')
            r=read(progress) if progress.exists() else {}
            r.update(status='FOREGROUND_CAP',valid=False,seconds_inclusive=time.monotonic()-start,
                     pid=child.pid,reaped=True,returncode=code)
            r.pop('key',None);r.pop('keys',None);return r
    assert code==0,dict(returncode=code,log=log.read_text())
    r=read(op);r.update(seconds_inclusive=time.monotonic()-start,pid=child.pid,reaped=True,returncode=code)
    if r.get('key'):
        from sc1255_baseline import replay
        assert replay(p,r['key'])
    return r

if __name__=='__main__':
    assert sys.argv[1]=='worker'
    from sc1255_solver import solve as worker
    j=read(sys.argv[2]);r=worker(j['packet'],j['B'],j['seconds'],j['tag'],j['fixed'],j['enumerate_all'])
    write(sys.argv[3],r)
