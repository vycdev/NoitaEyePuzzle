print('ENTRY827', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):
    signal.setitimer(timer,0)
import os
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GEN=HERE/'generated'
for name in ('tmp','cache'):
    (GEN/name).mkdir(parents=True,exist_ok=True)
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
            'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[key]='1'
os.environ.update(TMPDIR=str(GEN/'tmp'),TMP=str(GEN/'tmp'),TEMP=str(GEN/'tmp'),
                  XDG_CACHE_HOME=str(GEN/'cache'),PYTHONPYCACHEPREFIX=str(GEN/'cache'))
sys.path.insert(0,str(HERE))
import datetime
import hashlib
import json
import resource
import selectors
import subprocess
import time

PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime.datetime.fromisoformat('2026-11-01T12:57:00+00:00')
SCIENCE_END=START+datetime.timedelta(hours=2,minutes=30)
FREEZE_FILES=('PROOF.md','PROTOCOL.md','arithmetic.py','observer.py','consumer.py','production.py','runtime827.py')

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def encoded(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'
def write(path,x):path.write_bytes(encoded(x))
def pin(path):
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def checkpoint(stage,state,**kw):
    row=dict(stage=stage,state=state,utc=utc(),**kw)
    with (HERE/'CHECKPOINTS.jsonl').open('ab') as out:out.write(encoded(row))
    print(json.dumps(row),flush=True)
def rows():
    path=HERE/'RUNTIME.jsonl'
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []

def worker(stage):
    checkpoint(stage,'before',cpu=time.process_time())
    assert datetime.datetime.now(datetime.timezone.utc)<SCIENCE_END
    import arithmetic as A
    import observer as B
    import production as P
    if stage not in ('freeze','rehearsal'):
        seal=json.loads((HERE/'SOURCE_SEAL.json').read_text())
        assert all(pin(HERE/name)==value for name,value in seal['files'].items()), 'FROZEN_SOURCE_CHANGED'
    if stage=='freeze':
        write(HERE/'SOURCE_SEAL.json',dict(utc=utc(),start=START.isoformat(),
              files={name:pin(HERE/name) for name in FREEZE_FILES},
              bootstrap=pin(BOOT),
              scientific_execution=False,historical_graph_opened=False))
    elif stage=='rehearsal':
        signal.signal(signal.SIGTERM,lambda signum,frame:sys.exit(23))
        print('REHEARSAL_READY',flush=True)
        signal.pause()
    elif stage=='controls':
        write(HERE/'CONTROLS.json',P.controls())
    elif stage=='pilot':
        before=time.process_time(); result=P.pilot(); cost=time.process_time()-before
        prior=sum(r['child_cpu']+r['supervisor_cpu'] for r in rows())
        # Two remaining complete-domain routes; each has <=1.1 times native work.
        # Charge fixed costs again, then double everything including allowances.
        forecast=2*(prior+cost+2*1.1*cost+90+120+20)
        result.update(worker_cpu=cost,inclusive_factor2_forecast=forecast,cpu_cap=600,
                      planned_physical_builds_total=4,complete_domain_cells=29,
                      complete_domain_pairs=6174,complete_domain_pair_states=418716)
        write(HERE/'PILOT.json',result)
        assert forecast<600, 'PILOT_TOO_SLOW: STOP BEFORE MAIN'
    elif stage in ('primary','rebuild'):
        assert json.loads((HERE/'PILOT.json').read_text())['inclusive_factor2_forecast']<600
        out=GEN/stage
        assert not out.exists(), 'storage must be previously nonexistent'
        out.mkdir()
        builder=A.build if stage=='primary' else B.build
        result=P.route([builder(p,n) for p,n in A.DOMAINS])
        names=dict(object='OBJECT.json',report='REPORT.txt',consumer='CONSUMER.json',decision='DECISION.json')
        for key,name in names.items():(out/name).write_bytes(result[key])
        write(HERE/(stage.upper()+'_SEAL.json'),dict(utc=utc(),observer=stage,
              files={name:pin(out/name) for name in names.values()},primary_outputs_opened=False))
    elif stage=='compare':
        assert (HERE/'PRIMARY_SEAL.json').exists() and (HERE/'REBUILD_SEAL.json').exists()
        matches={}
        for name in ('OBJECT.json','REPORT.txt','CONSUMER.json','DECISION.json'):
            for which in ('primary','rebuild'):
                seal=json.loads((HERE/(which.upper()+'_SEAL.json')).read_text())
                assert pin(GEN/which/name)==seal['files'][name]
            matches[name]=(GEN/'primary'/name).read_bytes()==(GEN/'rebuild'/name).read_bytes()
        write(HERE/'REBUILD_COMPARISON.json',dict(utc=utc(),exact_byte_matches=matches,
              bytes=sum((GEN/'primary'/name).stat().st_size for name in matches)))
        assert all(matches.values()), 'SCIENTIFIC_DISCREPANCY: STOP'
        obj=json.loads((GEN/'primary/OBJECT.json').read_bytes())
        compact=[]
        for summary in obj['summaries']:
            compact.append({k:v for k,v in summary.items() if k!='orbits'})
        write(HERE/'SUMMARY.json',dict(label=obj['decision']['label'],cells=compact,
              totals={k:sum(s[k] for s in compact) for k in ('map_states','pairs','pair_states','runs','edges','absent','witnesses')},
              physical_builds=4,alpha=[42,52],alpha_status='UNKNOWN',eye_access=False))
    else:raise ValueError(stage)
    checkpoint(stage,'after',cpu=time.process_time())

def supervise(stage,command=None):
    before=time.process_time(); start=time.monotonic()
    command=command or [PY,'-I','-S','-B',str(BOOT),str(HERE/'runtime827.py'),'worker',stage]
    checkpoint(stage,'launch',command=command)
    child=subprocess.Popen(command,cwd=ROOT,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT,env=os.environ.copy())
    forwarded=[]; ready=False; entry=False; timed=False; buffer=b''
    def forward(sig,frame):
        forwarded.append(int(sig)); child.send_signal(sig)
    signal.signal(signal.SIGTERM,forward); signal.signal(signal.SIGINT,forward)
    selector=selectors.DefaultSelector(); selector.register(child.stdout,selectors.EVENT_READ)
    logpath=GEN/(stage+'-'+str(time.time_ns())+'.log')
    with logpath.open('wb') as log:
        while selector.get_map():
            for key,_ in selector.select(timeout=1):
                data=os.read(key.fileobj.fileno(),65536)
                if not data:
                    selector.unregister(key.fileobj); continue
                log.write(data);log.flush(); buffer+=data
                sys.stdout.buffer.write(data);sys.stdout.buffer.flush()
                entry=entry or b'ENTRY827' in buffer
                if stage=='rehearsal' and not ready and b'REHEARSAL_READY' in buffer:
                    ready=True; signal.raise_signal(signal.SIGTERM)
            if time.monotonic()-start>90 and not timed:
                timed=True; forward(signal.SIGTERM,None)
            if time.monotonic()-start>95 and timed:child.kill()
        got,status,usage=os.wait4(child.pid,0)
        assert got==child.pid
    child.stdout.close();selector.close()
    code=os.waitstatus_to_exitcode(status);child.returncode=code
    cpu=usage.ru_utime+usage.ru_stime
    row=dict(stage=stage,utc=utc(),exit=code,collected=True,child_cpu=cpu,
             supervisor_cpu=time.process_time()-before,wall=time.monotonic()-start,
             forwarded=forwarded,entry=entry,startup_stall=bool(timed and cpu<1),
             log=logpath.name,command=command)
    with (HERE/'RUNTIME.jsonl').open('ab') as out:out.write(encoded(row))
    print(json.dumps(row),flush=True)
    assert code==(23 if stage=='rehearsal' else 0), 'retained failed attempt: STOP'
    if stage=='rehearsal':assert ready and forwarded==[int(signal.SIGTERM)]
    assert 210+sum(r['child_cpu']+r['supervisor_cpu'] for r in rows())<600, 'INCLUSIVE_CPU_STOP'
    return row

if __name__=='__main__':
    if sys.argv[1]=='worker':worker(sys.argv[2])
    elif sys.argv[1]=='run':supervise(sys.argv[2])
    elif sys.argv[1]=='command':supervise(sys.argv[2],sys.argv[3:])
    else:raise ValueError(sys.argv[1])
