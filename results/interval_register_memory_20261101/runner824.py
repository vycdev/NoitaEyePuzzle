print('RUNNER_ENTRY824',flush=True)
import faulthandler,signal,sys,os,time,json,subprocess,resource
faulthandler.enable();signal.alarm(0)
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import wire824 as W
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=str(HERE.parent/'prefix_acceptance_normalizer_20261101/boot754.py')
mode=sys.argv[1];path=HERE/'RUNTIME.json'
records=json.loads(path.read_text()) if path.exists() else []
prior=sum(x['child_cpu']+x['supervisor_cpu'] for x in records)+60
if prior>=480:raise RuntimeError('CPU_RESERVE_STOP')
if mode.startswith('main'):
    pilot=json.loads((HERE/'PILOT.json').read_text())
    if pilot['status']!='PASS' or prior+pilot['remaining_factor2_CPU_forecast']>=600:raise RuntimeError('PILOT_TOO_SLOW')
if mode=='pilot_A':
    controls=json.loads((HERE/'CONTROLS.json').read_text())
    if len(controls)!=19 or any(x['consumer']['status']!=x['expected'] for x in controls):raise RuntimeError('INSTRUMENT_WEAK')
start=time.monotonic();selfstart=time.process_time();before=resource.getrusage(resource.RUSAGE_CHILDREN);child=None
def forward(sig,frame):
    if child is not None and child.poll() is None:child.send_signal(sig)
signal.signal(signal.SIGTERM,forward);signal.signal(signal.SIGINT,forward)
env=dict(os.environ);env.update(TMPDIR=str(HERE/'generated/tmp'),XDG_CACHE_HOME=str(HERE/'generated/cache'),GIT_CONFIG_COUNT='2',GIT_CONFIG_KEY_0='gc.auto',GIT_CONFIG_VALUE_0='0',GIT_CONFIG_KEY_1='maintenance.auto',GIT_CONFIG_VALUE_1='false')
child=subprocess.Popen([PY,'-I','-S','-B',BOOT,str(HERE/'worker824.py'),'hold' if mode=='rehearsal' else mode],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
if mode=='rehearsal':
    first=child.stdout.readline();ready=child.stdout.readline()
    if 'ENTRY824' not in first or 'READY824' not in ready:
        child.terminate();child.communicate(timeout=10);raise RuntimeError('rehearsal_entry')
    forward(signal.SIGTERM,None);out,err=child.communicate(timeout=10);out=first+ready+out
else:
    try:out,err=child.communicate(timeout=90)
    except subprocess.TimeoutExpired:
        child.terminate()
        try:out,err=child.communicate(timeout=10)
        except subprocess.TimeoutExpired:child.kill();out,err=child.communicate()
        err+='\nTIME_GUARD: own handle collected; no replacement'
after=resource.getrusage(resource.RUSAGE_CHILDREN)
cpu=after.ru_utime-before.ru_utime+after.ru_stime-before.ru_stime
metric=HERE/(mode.upper()+'_METRICS.json');m=json.loads(metric.read_text()) if metric.exists() else {}
record=dict(mode=mode,utc=W.utc(),child_cpu=cpu,supervisor_cpu=time.process_time()-selfstart,wall=time.monotonic()-start,returncode=child.returncode,collected=True,physical_rows=m.get('physical_rows',0),stdout=out,stderr=err,startup_stall=cpu<1 and time.monotonic()-start>=90)
records.append(record);W.save(path,records);print(W.dump(record),flush=True)
if sum(x['physical_rows'] for x in records)>100000:raise RuntimeError('INCLUSIVE_ROW_CAP')
if mode=='rehearsal':
    if child.returncode!=-signal.SIGTERM:raise RuntimeError('interruption_not_collected')
elif child.returncode:raise SystemExit(child.returncode)
if mode=='pilot_compare':
    combined=sum(x['child_cpu']+x['supervisor_cpu'] for x in records if x['mode'].startswith('pilot'))
    forecast=4*combined+90
    total=sum(x['child_cpu']+x['supervisor_cpu'] for x in records)+60
    status='PASS' if total+forecast<600 else 'PILOT_TOO_SLOW'
    W.save(HERE/'PILOT.json',dict(status=status,cold_CPU=combined,remaining_factor2_CPU_forecast=forecast,inclusive_CPU_so_far=total,forecast_inclusive_CPU=total+forecast,physical_row_envelope=90000))
    if status!='PASS':raise RuntimeError(status)
