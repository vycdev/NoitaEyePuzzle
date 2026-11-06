"""Serial bounded calls and sealed receipts; only own children are managed."""
from lb1097_common import *
import signal
def call(p,name,cap,kind='control'):
    if kind=='control' and os.environ.get('LB1097_CONTROL_SUFFIX'):name+='_'+os.environ['LB1097_CONTROL_SUFFIX']
    build=read(R/'BUILD1097.json');expected=build['mutant' if p.get('audit_mutant') else 'binary'];assert sha(ROOT/expected['path'])==expected['sha256']
    folder=G/kind;folder.mkdir(parents=True,exist_ok=True)
    ip=folder/(name+'.input.json');op=folder/(name+'.output.json');sp=folder/(name+'.seal.json')
    assert not sp.exists(), ('NO_REPEATED_COMPLETED_CALL',name)
    write(ip,p);tic=time.monotonic()
    with (folder/(name+'.stderr')).open('w') as log:
        child=subprocess.Popen([PY,'-B','scripts/lb1097_run.py',str(ip),str(op),'--cap',str(max(.05,cap-1))],
                               stdout=log,stderr=log,env=os.environ,start_new_session=True)
        try:
            while child.poll() is None:
                left=cap-(time.monotonic()-tic)
                if left<=0:
                    os.killpg(child.pid,signal.SIGTERM)
                    try:child.wait(timeout=3)
                    except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);child.wait()
                    # Native worker is bounded by a timer shorter than this
                    # enclosing cap; the parent normally returns first.
                    if not op.exists():write(op,dict(status='UNKNOWN',external_cap=True,seconds=time.monotonic()-tic))
                    break
                try:child.wait(timeout=min(30,left))
                except subprocess.TimeoutExpired:
                    progress=read(op.with_suffix('.build.json')) if op.with_suffix('.build.json').exists() else {}
                    clock('call_progress',name=name,seconds=time.monotonic()-tic,build=progress)
            if child.returncode and not op.exists():
                write(op,dict(status='FAILED_CONTROL',returncode=child.returncode,
                              error=(folder/(name+'.stderr')).read_text()[-3000:]))
        finally:
            if child.poll() is None:os.killpg(child.pid,signal.SIGTERM);child.wait(timeout=3)
    seal=dict(name=name,kind=kind,input=pin(ip),output=pin(op),cap_seconds=cap,
              seconds=time.monotonic()-tic,sealed_utc=dt.datetime.now(dt.timezone.utc).isoformat())
    write(sp,seal)
    with (R/'CALLS1097.jsonl').open('a') as f:f.write(canon(seal)+'\n')
    return read(op),seal
