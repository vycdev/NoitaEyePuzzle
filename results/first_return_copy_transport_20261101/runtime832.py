print('ENTRY832',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(timer,0)
import os
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GEN=HERE/'generated'
for name in ('tmp','cache'):(GEN/name).mkdir(parents=True,exist_ok=True)
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[key]='1'
os.environ.update(TMPDIR=str(GEN/'tmp'),TMP=str(GEN/'tmp'),TEMP=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONPYCACHEPREFIX=str(GEN/'cache'))
sys.path.insert(0,str(HERE))
import datetime
import hashlib
import json
import selectors
import subprocess
import time

PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime.datetime.fromisoformat('2026-11-01T13:49:36+00:00')
SCIENCE_END=START+datetime.timedelta(hours=2,minutes=30)
SOURCES=('PROOF.md','PROTOCOL.md','algebra.py','physical.py','consumer.py','production.py','runtime832.py')
ALLOWANCE=180

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def encoded(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'
def write(path,x):path.write_bytes(encoded(x))
def pin(path):
    raw=path.read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def checkpoint(stage,state,**kw):
    record=dict(utc=utc(),stage=stage,state=state,**kw)
    with (HERE/'CHECKPOINTS.jsonl').open('ab') as out:out.write(encoded(record))
    print(json.dumps(record),flush=True)
def rows():
    path=HERE/'RUNTIME.jsonl'
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []

def worker(stage):
    checkpoint(stage,'before',cpu=time.process_time())
    assert datetime.datetime.now(datetime.timezone.utc)<SCIENCE_END
    import algebra as A
    import physical as B
    import production as P
    if stage not in ('freeze','rehearsal'):
        seal=json.loads((HERE/'SOURCE_SEAL.json').read_bytes())
        assert all(pin(HERE/name)==value for name,value in seal['files'].items()),'SOURCE_CHANGED'
        assert pin(BOOT)==seal['bootstrap'],'BOOTSTRAP_CHANGED'
    if stage=='freeze':
        write(HERE/'SOURCE_SEAL.json',dict(utc=utc(),start=START.isoformat(),
              files={name:pin(HERE/name) for name in SOURCES},bootstrap=pin(BOOT),scientific_execution=False))
    elif stage=='rehearsal':
        signal.signal(signal.SIGTERM,lambda signum,frame:sys.exit(23))
        print('REHEARSAL_READY',flush=True);signal.pause()
    elif stage=='controls':write(HERE/'CONTROLS.json',P.controls())
    elif stage=='pilot':
        assert json.loads((HERE/'CONTROLS.json').read_bytes())['accepted']
        start=time.process_time();result=P.pilot();cost=time.process_time()-start
        prior=sum(r['child_cpu']+r['supervisor_cpu'] for r in rows())
        forecast1=2*(ALLOWANCE+prior+cost+160*cost)
        base=max(r['base_cpu'] for r in result['observers'])
        witness=max(r['witness_cpu'] for r in result['observers'])
        overhead=max(r['total_cpu']-r['base_cpu']-r['witness_cpu'] for r in result['observers'])
        # Consumer/report cost scales with pairs too: explicit conservative ratio600.
        forecast2=2*(ALLOWANCE+prior+cost+2*(2*base+600*(witness+overhead)))
        result.update(worker_cpu=cost,inclusive_factor2_forecast=max(forecast1,forecast2),
                      forecast_components=[forecast1,forecast2],cpu_cap=600)
        write(HERE/'PILOT.json',result)
        assert result['inclusive_factor2_forecast']<600,'PILOT_TOO_SLOW: STOP MAIN'
    elif stage in ('primary','rebuild'):
        assert json.loads((HERE/'PILOT.json').read_bytes())['inclusive_factor2_forecast']<600
        out=GEN/stage;assert not out.exists(),'EMPTY_STORAGE_REQUIRED';out.mkdir()
        obj,cost=(A.build() if stage=='primary' else B.build())
        result=P.route(obj)
        names=dict(object='OBJECT.json',report='REPORT.txt',decision='DECISION.json',consumer='CONSUMER.json')
        for key,name in names.items():(out/name).write_bytes(result[key])
        write(HERE/(stage.upper()+'_SEAL.json'),dict(utc=utc(),files={name:pin(out/name) for name in names.values()},
              timings=cost,primary_outputs_opened=False,empty_storage=True))
    elif stage=='compare':
        assert (HERE/'PRIMARY_SEAL.json').exists() and (HERE/'REBUILD_SEAL.json').exists()
        matches={}
        for name in ('OBJECT.json','REPORT.txt','DECISION.json','CONSUMER.json'):
            for which in ('primary','rebuild'):
                seal=json.loads((HERE/(which.upper()+'_SEAL.json')).read_bytes())
                assert pin(GEN/which/name)==seal['files'][name]
            matches[name]=(GEN/'primary'/name).read_bytes()==(GEN/'rebuild'/name).read_bytes()
        write(HERE/'REBUILD_COMPARISON.json',dict(utc=utc(),matches=matches,bytes=sum((GEN/'primary'/x).stat().st_size for x in matches)))
        assert all(matches.values()),'SCIENTIFIC_DISAGREEMENT_STOP'
        obj=json.loads((GEN/'primary/OBJECT.json').read_bytes());summaries=[]
        for c in obj['cells']:
            summaries.append(dict(id=c['id'],pairs=len(c['rows']),witnesses=sum(not r['transport'] for r in c['rows']),
                 transport=sum(r['transport'] for r in c['rows']),max_length=max(r['length'] for r in c['rows']),
                 labels=sum(2*r['length'] for r in c['rows']),collisions=len(c['collisions']),
                 centralizers=[[r[0] for r in rs if r[1]] for rs in c['rotations']] ))
        write(HERE/'SUMMARY.json',dict(label='CENTRALIZER_AND_COPY_WITNESS_COMPLETE',cells=summaries,
              totals=json.loads((GEN/'primary/DECISION.json').read_bytes())['totals'],
              inclusive_labels_bound=4750000,inclusive_rows_bound=66000,
              complete_catalogues=4,eye_access=False))
    else:raise ValueError(stage)
    checkpoint(stage,'after',cpu=time.process_time())

def supervise(stage,command=None):
    start=time.monotonic();before=time.process_time()
    command=command or [PY,'-I','-S','-B',str(BOOT),str(HERE/'runtime832.py'),'worker',stage]
    checkpoint(stage,'launch',command=command)
    child=subprocess.Popen(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=os.environ.copy())
    forwarded=[];ready=False;entry=False;timed=False;buffer=b''
    def forward(sig,frame):
        forwarded.append(int(sig));child.send_signal(sig)
    signal.signal(signal.SIGTERM,forward);signal.signal(signal.SIGINT,forward)
    selector=selectors.DefaultSelector();selector.register(child.stdout,selectors.EVENT_READ)
    logpath=GEN/(stage+'-'+str(time.time_ns())+'.log')
    with logpath.open('wb') as log:
        while selector.get_map():
            for key,_ in selector.select(timeout=1):
                data=os.read(key.fileobj.fileno(),65536)
                if not data:selector.unregister(key.fileobj);continue
                log.write(data);log.flush();buffer+=data
                sys.stdout.buffer.write(data);sys.stdout.buffer.flush()
                entry=entry or b'ENTRY832' in buffer
                if stage=='rehearsal' and not ready and b'REHEARSAL_READY' in buffer:
                    ready=True;signal.raise_signal(signal.SIGTERM)
            limit=300 if entry else 90
            if time.monotonic()-start>limit and not timed:timed=True;forward(signal.SIGTERM,None)
            if time.monotonic()-start>limit+5 and timed:child.kill()
        pid,status,usage=os.wait4(child.pid,0);assert pid==child.pid
    child.stdout.close();selector.close();code=os.waitstatus_to_exitcode(status);child.returncode=code
    cpu=usage.ru_utime+usage.ru_stime
    row=dict(stage=stage,utc=utc(),exit=code,collected=True,child_cpu=cpu,supervisor_cpu=time.process_time()-before,
             wall=time.monotonic()-start,forwarded=forwarded,entry=entry,startup_stall=bool(timed and cpu<1),log=logpath.name)
    with (HERE/'RUNTIME.jsonl').open('ab') as out:out.write(encoded(row))
    print(json.dumps(row),flush=True)
    assert code==(23 if stage=='rehearsal' else 0),'RETAINED_FAILED_ATTEMPT_STOP'
    if stage=='rehearsal':assert ready and forwarded==[int(signal.SIGTERM)]
    assert ALLOWANCE+sum(r['child_cpu']+r['supervisor_cpu'] for r in rows())<600,'INCLUSIVE_CPU_STOP'

if __name__=='__main__':
    if sys.argv[1]=='worker':worker(sys.argv[2])
    elif sys.argv[1]=='run':supervise(sys.argv[2])
    elif sys.argv[1]=='command':supervise(sys.argv[2],sys.argv[3:])
    else:raise ValueError(sys.argv[1])
