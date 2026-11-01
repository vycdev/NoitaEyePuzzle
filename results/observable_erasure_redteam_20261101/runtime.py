import sys
print('SUPERVISOR815',flush=True)
import os,signal,subprocess,time,resource,json
from pathlib import Path
D=Path(__file__).resolve().parent
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),UV_THREADPOOL_SIZE='1')
signal.alarm(0)
stage=sys.argv[1];stamp=time.time();start=time.monotonic()
p=subprocess.Popen(['/Users/vycdev/eyeloop/venv/bin/python','-I','-S','-B',str(D.parents[1]/'results/marathon43_20261101/boot754.py'),str(D/'entry.py'),stage],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0)
forwarded=[]
def forward(signum,frame):
    forwarded.append(signum)
    if p.poll() is None:p.send_signal(signum)
signal.signal(signal.SIGTERM,forward);signal.signal(signal.SIGINT,forward)
log=[];entry=False
import selectors
sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ)
interrupted=False;expired=False;pending=b''
while sel.get_map():
    for key,mask in sel.select(timeout=.25):
        chunk=os.read(key.fileobj.fileno(),65536)
        if not chunk:sel.unregister(key.fileobj);continue
        pending+=chunk
        while b'\n' in pending:
            raw,pending=pending.split(b'\n',1);line=raw.decode()+'\n'
            log.append(line);print(line,end='',flush=True)
            if 'ENTRY815' in line:entry=True
            if stage=='interrupt' and 'INTERRUPT_READY815' in line and not interrupted:
                interrupted=True;os.kill(os.getpid(),signal.SIGTERM)
    elapsed=time.monotonic()-start
    if elapsed>90 and not entry and not expired:
        expired=True;p.terminate()
    if elapsed>120 and expired and p.poll() is None:p.kill()
    if elapsed>150 and p.poll() is None:p.kill()
rc=p.wait();p.stdout.close();sel.close()
own=resource.getrusage(resource.RUSAGE_SELF);child=resource.getrusage(resource.RUSAGE_CHILDREN)
cpu=own.ru_utime+own.ru_stime+child.ru_utime+child.ru_stime
receipt=dict(stage=stage,start_epoch=stamp,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),returncode=rc,entry=entry,wall=time.monotonic()-start,inclusive_cpu=cpu,child_cpu=child.ru_utime+child.ru_stime,forwarded=forwarded,collected=True,descendants=0,startup_stall=expired and child.ru_utime+child.ru_stime<1,log=''.join(log))
path=D/'generated'/('runtime_'+stage+'.json')
assert not path.exists(), 'never overwrite an attempt receipt'
path.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
print(json.dumps(receipt,sort_keys=True),flush=True)
if stage=='interrupt':assert interrupted and forwarded==[signal.SIGTERM] and rc==-signal.SIGTERM
else:assert rc==0
