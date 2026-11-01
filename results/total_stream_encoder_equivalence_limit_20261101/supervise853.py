"""One serial scientific child; preserved failures, checkpoints and literal forecasts."""
import sys,os,signal,faulthandler,subprocess,resource,time,json,hashlib,datetime,select
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import decl853 as D
from route853 import canonical
faulthandler.enable();signal.alarm(0)
for t in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF):signal.setitimer(t,0)
os.environ.update(TMPDIR=str(HERE/'generated/tmp'),XDG_CACHE_HOME=str(HERE/'generated/cache'))
PYTHON='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=HERE.parent/'prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime.datetime(2026,11,1,20,2,58,tzinfo=datetime.timezone.utc)
SCIENCE_END=START+datetime.timedelta(hours=2,minutes=30)
children=[];failures=[];begin=time.process_time();begin_children=resource.getrusage(resource.RUSAGE_CHILDREN)

def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(name,x):(HERE/name).write_text(canonical(x)+'\n')
def check(stage):
    assert datetime.datetime.now(datetime.timezone.utc)<SCIENCE_END,'final30minutes reserved'
    with (HERE/'CHECKPOINTS.jsonl').open('a') as f:f.write(canonical(dict(utc=now(),stage=stage))+'\n')
def child(args,limit=45):
    check('before '+args[0]);before=resource.getrusage(resource.RUSAGE_CHILDREN);start=time.monotonic()
    command=[PYTHON,'-I','-S','-B',str(BOOT),str(HERE/'worker853.py')]+args
    proc=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ.copy())
    try:out,err=proc.communicate(timeout=limit)
    except subprocess.TimeoutExpired:
        proc.terminate()
        try:out,err=proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();out,err=proc.communicate()
        failures.append(dict(stage=args,reason='owned child wall stall'))
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    record=dict(stage=args,pid=proc.pid,returncode=proc.returncode,collected=True,wall=time.monotonic()-start,cpu=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,stdout=out.decode(),stderr=err.decode())
    children.append(record);write('SUPERVISION.json',children);check('after '+args[0])
    assert proc.returncode==0,record
    return record

def probe():
    check('before owned interruption rehearsal')
    p=subprocess.Popen([PYTHON,'-I','-S','-B',str(BOOT),str(HERE/'worker853.py'),'probe'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    ready=select.select([p.stdout],[],[],5)[0]
    marker=p.stdout.readline() if ready else b''
    p.send_signal(signal.SIGTERM)
    try:out,err=p.communicate(timeout=5)
    except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();failures.append(dict(stage='probe',reason='stall'))
    children.append(dict(stage=['probe'],pid=p.pid,returncode=p.returncode,collected=True,marker=marker.decode(),stdout=out.decode(),stderr=err.decode()))
    write('SUPERVISION.json',children);check('after owned interruption rehearsal')
    assert marker==b'OWNED_READY\n' and p.returncode==23

def compare(a,b,receipt):
    check('before '+receipt)
    sa=json.loads((HERE/'generated'/a/'SEAL.json').read_text());sb=json.loads((HERE/'generated'/b/'SEAL.json').read_text())
    equality={}
    for name in sa['streams']:
        ba=(HERE/'generated'/a/name).read_bytes();bb=(HERE/'generated'/b/name).read_bytes()
        assert hashlib.sha256(ba).hexdigest()==sa['streams'][name]['sha256']
        assert hashlib.sha256(bb).hexdigest()==sb['streams'][name]['sha256']
        equality[name]=ba==bb
    write(receipt,dict(a=a,b=b,utc=now(),both_sealed_before_comparison=True,equal=equality,bytes=sum(v['bytes'] for v in sa['streams'].values())))
    assert all(equality.values());check('after '+receipt)

def forecast():
    check('before literal main forecast')
    spent={k:0 for k in D.ROUTE}
    ct=json.loads((HERE/'CONTROLS.json').read_text())['meter']
    for k,v in ct.items():spent[k]+=v
    for name in ('cold-a','cold-b','mutant-suppress','mutant-collision'):
        m=json.loads((HERE/(name.upper()+'.json')).read_text())['meter']
        for k,v in m.items():spent[k]+=v
    twice={k:spent[k]+4*D.ROUTE[k]+D.ADMIN[k] for k in spent}
    eight={k:spent[k]+10*D.ROUTE[k]+D.ADMIN[k] for k in spent}
    for estimate in (twice,eight):
        for k,v in estimate.items():assert v<=D.CAP[k],(k,v,D.CAP[k])
    cpu=resource.getrusage(resource.RUSAGE_CHILDREN);cpu_measured=cpu.ru_utime+cpu.ru_stime-begin_children.ru_utime-begin_children.ru_stime+time.process_time()-begin
    cpu_twice=320+cpu_measured+4*12
    cpu_eight=320+cpu_measured+10*12
    assert max(cpu_twice,cpu_eight)<600
    write('MAIN_AUTHORIZATION.json',dict(utc=now(),spent=spent,remaining_actual_routes=2,twice_remaining_plus_delivery=twice,actual_plus_eight_spares_plus_delivery=eight,caps=D.CAP,cpu_measured=cpu_measured,cpu_twice=cpu_twice,cpu_eight=cpu_eight,all_pass=True))
    check('after literal main forecast')

try:
    check('prelaunch inequalities')
    full={k:14*D.ROUTE[k]+D.CONTROL[k]+D.ADMIN[k] for k in D.ROUTE}
    initial={k:2*(6*D.ROUTE[k]+D.CONTROL[k])+D.ADMIN[k] for k in D.ROUTE}
    for estimate in (full,initial):
        for k,v in estimate.items():assert v<=D.CAP[k],(k,v,D.CAP[k])
    write('PRELAUNCH_BOUNDS.json',dict(utc=now(),full_six_actual_plus_eight_spare=full,initial_spent_plus_twice_remaining_plus_delivery=initial,route=D.ROUTE,controls=D.CONTROL,administrative=D.ADMIN,caps=D.CAP,cpu_full=528,cpu_initial=504))
    probe();child(['controls'])
    child(['cold-a','a','law']);child(['cold-b','b','law']);compare('cold-a','cold-b','COLD_COMPARISON.json')
    child(['mutant-suppress','a','suppress']);child(['mutant-collision','a','collision']);forecast()
    child(['main-a','a','law']);child(['main-b','b','law']);compare('main-a','main-b','MAIN_COMPARISON.json');compare('cold-a','main-a','REPEAT_COMPARISON.json')
    check('all science sealed')
except BaseException as error:
    failures.append(dict(utc=now(),reason=repr(error)));raise
finally:
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    measured=usage.ru_utime+usage.ru_stime-begin_children.ru_utime-begin_children.ru_stime+time.process_time()-begin
    write('FAILURES.json',failures);write('RUNTIME.json',dict(utc=now(),children=len(children),collected=sum(c['collected'] for c in children),stalls=sum('stall' in str(f) for f in failures),scientific_relaunches=0,measured_controller_and_child_cpu=measured,preparation_delivery_supervision_provision=320,conservative_inclusive_cpu=320+measured,cap=600,one_serial_worker=True))
    print(canonical(dict(failures=failures,children=len(children),measured_cpu=measured)),flush=True)
