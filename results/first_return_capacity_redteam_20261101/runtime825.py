print('ENTRY825', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
signal.setitimer(signal.ITIMER_VIRTUAL,0)
signal.setitimer(signal.ITIMER_PROF,0)
import os
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GEN=HERE/'generated'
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
START=datetime.datetime.fromisoformat('2026-11-01T12:10:35+00:00')
FREEZE_FILES=('PROOF.md','PROTOCOL.md','observer_a.py','observer_b.py','production.py','runtime825.py')

def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def encoded(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()+b'\n'
def write(path,x):path.write_bytes(encoded(x))
def pin(path):
    raw=path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def checkpoint(stage,state,**kw):
    row=dict(stage=stage,state=state,utc=utc(),**kw)
    with (HERE/'CHECKPOINTS.jsonl').open('ab') as f:f.write(encoded(row))
    print(json.dumps(row),flush=True)

def worker(stage):
    checkpoint(stage,'before',self_cpu=time.process_time())
    assert datetime.datetime.now(datetime.timezone.utc)<START+datetime.timedelta(hours=2,minutes=30)
    import observer_a as A
    import observer_b as B
    import production as P
    if stage=='freeze':
        write(HERE/'SOURCE_SEAL.json',dict(utc=utc(),start=START.isoformat(),
              files={name:pin(HERE/name) for name in FREEZE_FILES},
              scientific_execution=False,prior_access=('explanatory notes, literals, untrusted compact candidate and retained pre-pilot controls' if (HERE/'CANDIDATE_INPUT.json').exists() else 'explanatory notes and literal domains only')))
    elif stage=='rehearsal':
        signal.signal(signal.SIGTERM,lambda signum,frame:sys.exit(23))
        print('REHEARSAL_READY',flush=True)
        signal.pause()
    elif stage=='candidate':
        historical=ROOT/'results/first_return_alphabet_capacity_20261101/CERTIFICATE.json'
        raw=historical.read_bytes()
        cert=A.parse_candidate(raw.decode())
        assert cert==B.parse_candidate(raw.decode())
        (GEN/'candidate.json').write_bytes(raw)
        write(HERE/'CANDIDATE_INPUT.json',dict(source=str(historical.relative_to(ROOT)),
              **pin(historical),certificate=cert,independent_parsers_agree=True,
              trust='explicit untrusted supplied witness only'))
    elif stage in ('controls','pilot','primary','rebuild'):
        cert=json.loads((HERE/'CANDIDATE_INPUT.json').read_text())['certificate']
        if stage=='controls':write(HERE/'CONTROLS.json',P.controls(cert))
        elif stage=='pilot':
            before=time.process_time();result=P.pilot(cert);cost=time.process_time()-before
            # Timing an entire complete route plus inverse slice gives a conservative
            # per-word upper forecast. Fixed overhead is charged again, never removed.
            # Four full catalogues vs pilot's two slices, plus history/delivery.
            word_scale=2*96742/118
            measured=sum(r.get('child_cpu',0)+r.get('supervisor_cpu',0) for r in runtime_rows())
            # Separately time a supplied-key length<=2 inverse to avoid graph-fixed
            # overhead multiplied by catalogue word count. This is a pilot, not main.
            c=A.build(101,83)
            t=time.process_time()
            a=A.catalogue(c,cert,2);b=B.catalogue(c,cert,2)
            inverse_cpu=time.process_time()-t
            assert a==b and a['words']==3376 and a['symbols']==6630
            forecast_inverse=2*inverse_cpu*96742/a['words']
            forecast=2*(measured+cost+inverse_cpu+forecast_inverse+200)
            result.update(worker_cpu=cost,inverse_timing_cpu=inverse_cpu,
                          inverse_timing_words=a['words'],inverse_timing_symbols=a['symbols'],
                          inverse_catalogues_remaining=4,forecast_inverse_cpu=forecast_inverse,
                          inclusive_factor2_forecast=forecast,cpu_cap=600)
            write(HERE/'PILOT.json',result)
            assert forecast<600, 'BUDGET_STOP: factor2 forecast'
        else:
            out=GEN/stage
            assert not out.exists(), 'output storage must be previously nonexistent'
            out.mkdir()
            value=P.full_route(cert,observer='A' if stage=='primary' else 'B',depth=3)
            assert value['consumer']['accepted']
            assert value['object']['inverse']['words']==96742
            assert value['object']['inverse']['symbols']==286728
            for key in ('object','decision','consumer'):
                write(out/(key.upper()+'.json'),value[key])
            (out/'REPORT.txt').write_text(value['report'])
            seal=dict(utc=utc(),files={f.name:pin(f) for f in sorted(out.iterdir())},
                      comparison_opened=False,observer=stage)
            write(HERE/(stage.upper()+'_SEAL.json'),seal)
    elif stage=='compare':
        # The rebuild seal must already exist before any primary semantic read.
        assert (HERE/'REBUILD_SEAL.json').exists()
        matches={}
        for name in ('OBJECT.json','DECISION.json','CONSUMER.json','REPORT.txt'):
            for which in ('primary','rebuild'):
                seal=json.loads((HERE/(which.upper()+'_SEAL.json')).read_text())
                assert pin(GEN/which/name)==seal['files'][name]
            matches[name]=(GEN/'primary'/name).read_bytes()==(GEN/'rebuild'/name).read_bytes()
        write(HERE/'REBUILD_COMPARISON.json',dict(utc=utc(),exact_byte_matches=matches,
              compared_bytes=sum((GEN/'primary'/name).stat().st_size for name in matches)))
        assert all(matches.values()), 'SCIENTIFIC_DISCREPANCY_STOP'
    else:raise ValueError(stage)
    checkpoint(stage,'after',self_cpu=time.process_time())

def runtime_rows():
    path=HERE/'RUNTIME.jsonl'
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

def supervise(stage,command=None):
    before=time.process_time();start=time.monotonic()
    command=command or [PY,'-I','-S','-B',str(BOOT),str(HERE/'runtime825.py'),'worker',stage]
    stamp=str(time.time_ns());logpath=GEN/(stage+'-'+stamp+'.log')
    checkpoint(stage,'launch',command=command)
    child=subprocess.Popen(command,cwd=ROOT,stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=os.environ.copy())
    forwarded=[];ready=False;timed=False;buffer=b'';collected=None
    def forward(sig,frame):
        forwarded.append(sig)
        child.send_signal(sig)
    signal.signal(signal.SIGTERM,forward)
    signal.signal(signal.SIGINT,forward)
    sel=selectors.DefaultSelector();sel.register(child.stdout,selectors.EVENT_READ)
    with logpath.open('wb') as log:
        while True:
            for key,_ in sel.select(timeout=.25):
                data=os.read(key.fileobj.fileno(),65536)
                if data:
                    log.write(data);log.flush();buffer+=data
                    sys.stdout.buffer.write(data);sys.stdout.buffer.flush()
                    if stage=='rehearsal' and not ready and b'REHEARSAL_READY' in buffer:
                        ready=True;forwarded.append(int(signal.SIGTERM));child.send_signal(signal.SIGTERM)
                else:sel.unregister(key.fileobj)
            got,status,usage=os.wait4(child.pid,os.WNOHANG)
            if got:
                collected=(status,usage);break
            if time.monotonic()-start>90 and not timed:
                timed=True;forwarded.append(int(signal.SIGTERM));child.send_signal(signal.SIGTERM)
            if time.monotonic()-start>95 and timed:child.kill()
        # Drain only this collected child's pipe, no other process is inspected.
        tail=child.stdout.read()
        if tail:log.write(tail);sys.stdout.buffer.write(tail);sys.stdout.buffer.flush()
    child.stdout.close();sel.close()
    status,usage=collected;code=os.waitstatus_to_exitcode(status);child.returncode=code
    cpu=usage.ru_utime+usage.ru_stime
    row=dict(stage=stage,utc=utc(),exit=code,collected=True,child_cpu=cpu,
             supervisor_cpu=time.process_time()-before,wall=time.monotonic()-start,
             forwarded=forwarded,startup_stall=bool(timed and cpu<1),log=logpath.name,
             command=command)
    with (HERE/'RUNTIME.jsonl').open('ab') as f:f.write(encoded(row))
    print(json.dumps(row),flush=True)
    expected=23 if stage=='rehearsal' else 0
    assert code==expected, 'retained failed/missing attempt; STOP'
    if stage=='rehearsal':assert ready and forwarded==[int(signal.SIGTERM)]
    return row

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='worker':worker(sys.argv[2])
    elif mode=='run':supervise(sys.argv[2])
    elif mode=='command':supervise(sys.argv[2],sys.argv[3:])
    else:raise ValueError(mode)
