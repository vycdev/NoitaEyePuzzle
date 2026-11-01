print('STEP835_SUPERVISOR_FIRST_STATEMENT',flush=True)
import faulthandler;faulthandler.enable()
import signal;signal.alarm(0)
import os,sys,time,json,hashlib,subprocess,resource,datetime,ast
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT='/Users/vycdev/code/NoitaEyePuzzle-lane3/results/prefix_acceptance_normalizer_20261101/boot754.py'
START=datetime.datetime(2026,11,1,14,36,41,tzinfo=datetime.timezone.utc)
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'),XDG_CACHE_HOME=str(ROOT/'generated/cache'),UV_THREADPOOL_SIZE='1')
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def entries():return [json.loads(l) for l in (ROOT/'CHECKPOINTS.jsonl').read_text().splitlines()] if (ROOT/'CHECKPOINTS.jsonl').exists() else []
def checkpoint(x):
    with (ROOT/'CHECKPOINTS.jsonl').open('a') as f:f.write(canon(x))
def used():return sum(e.get('child_cpu',0)+e.get('supervisor_cpu',0)+e.get('launch_tail_allowance',0) for e in entries())+0.5
def gate(science=True):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    if elapsed>(9000 if science else 10800):raise RuntimeError('awake science/delivery deadline')
    if 200+used()>=600:raise RuntimeError('inclusive CPU cap')
def command(args):return [PY,'-I','-S','-B',BOOT,str(ROOT/'run.py'),*map(str,args)]
def own_run(stage,args,rehearsal=False):
    gate();before=utc();s=time.process_time();r=resource.getrusage(resource.RUSAGE_CHILDREN);r0=r.ru_utime+r.ru_stime
    checkpoint(dict(stage=stage,event='before',UTC=before,inclusive_CPU_bound=200+used()))
    logs=ROOT/'generated'/('launch_'+stage);logs.mkdir(exist_ok=False)
    child=subprocess.Popen(command(args),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy())
    prior=signal.getsignal(signal.SIGINT)
    def forward(sig,frame):
        if child.poll() is None:child.send_signal(sig)
    signal.signal(signal.SIGINT,forward)
    try:
        if rehearsal:
            first=[]
            while True:
                line=child.stdout.readline();first.append(line)
                if 'OWN_CHILD_READY' in line:break
                if not line:raise RuntimeError('own child missing ready')
            # Exercise this supervisor's real handler, which forwards only its handle.
            os.kill(os.getpid(),signal.SIGINT)
            stdout,stderr=child.communicate(timeout=30);stdout=''.join(first)+stdout
        else:
            try:stdout,stderr=child.communicate(timeout=90)
            except subprocess.TimeoutExpired:
                # No process inventory. On this small frozen domain 90s is a stop;
                # collect the owned child, retain output and inspect its final CPU.
                child.send_signal(signal.SIGINT)
                try:stdout,stderr=child.communicate(timeout=15)
                except subprocess.TimeoutExpired:
                    child.terminate();stdout,stderr=child.communicate(timeout=15)
                (logs/'timeout').write_text('90wall exceeded; collected owned child; no automatic replacement\n')
        child.wait();assert child.returncode is not None
    finally:
        signal.signal(signal.SIGINT,prior)
        if child.poll() is None:
            child.terminate();child.communicate(timeout=15)
    cpu=resource.getrusage(resource.RUSAGE_CHILDREN);cpu=cpu.ru_utime+cpu.ru_stime-r0
    (logs/'stdout.txt').write_text(stdout);(logs/'stderr.txt').write_text(stderr)
    record=dict(stage=stage,event='after',UTC=utc(),before_UTC=before,child_cpu=cpu,
                supervisor_cpu=time.process_time()-s,launch_tail_allowance=2,returncode=child.returncode,
                collected=True,owned_child_only=True,startup_stall=(logs/'timeout').exists() and cpu<1)
    checkpoint(record);print(canon(record),flush=True)
    expected=130 if rehearsal else 0
    if child.returncode!=expected or (logs/'timeout').exists():raise RuntimeError('stage failed: '+stage)

def compare(a,b,name):
    # Called only after both output directories already contain full consumer seals.
    aa=ROOT/'generated'/a;bb=ROOT/'generated'/b
    for p in [aa,bb]:
        if not (p/'CONSUMER.json').exists():raise RuntimeError('unsealed consumer')
        seal=json.loads((p/'SEAL.json').read_text())
        if set(seal)!={'OBJECT.json','DECISION.json','REPORT.md','CONSUMER.json'}:raise RuntimeError('incomplete seal')
        for f,m in seal.items():
            raw=(p/f).read_bytes()
            if m!=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()):raise RuntimeError('seal mismatch')
    results={}
    for f in ['OBJECT.json','DECISION.json','REPORT.md','CONSUMER.json']:
        x=(aa/f).read_bytes();y=(bb/f).read_bytes();results[f]=dict(equal=x==y,bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
    (ROOT/(name+'.json')).write_text(canon(results))
    if not all(r['equal'] for r in results.values()):raise RuntimeError('independent byte disagreement')
    checkpoint(dict(stage=name,event='after',UTC=utc(),all_bytes_equal=True))

def main():
    cmd=sys.argv[1];gate(cmd not in ['manifest','artifact'])
    if cmd=='static':
        for name in ['precheck.py','model.py','consumer.py','run.py','supervise.py']:
            ast.parse((ROOT/name).read_text(),filename=name)
        checkpoint(dict(stage='paper_static_precheck',event='after',UTC=utc(),paper_complete=True,no_transduction=True))
        print('Syntax and complete paper routes present; no transduction executed.')
    elif cmd=='artifact':
        import runpy
        os.environ.update(GIT_CONFIG_COUNT='3',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',GIT_CONFIG_KEY_1='gc.auto',GIT_CONFIG_VALUE_1='0',GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false')
        runpy.run_path(str(ROOT.parents[1]/'scripts/check_artifact_budget.py'),run_name='__main__')
    elif cmd=='rehearse':own_run('interrupt_rehearsal',['idle'],True)
    elif cmd=='controls':own_run('controls',['controls',ROOT/'generated/controls'])
    elif cmd=='pilot':
        if not json.loads((ROOT/'generated/controls/CONTROLS.json').read_text())['pass_all']:raise RuntimeError('controls required')
        own_run('pilot_A',['A',ROOT/'generated/pilot_A'])
        own_run('pilot_B',['B',ROOT/'generated/pilot_B'])
        compare('pilot_A','pilot_B','PILOT_COMPARE')
        pp=sum(e.get('child_cpu',0)+e.get('supervisor_cpu',0) for e in entries() if e['stage'] in ['pilot_A','pilot_B'])
        forecast=2*(200+used()+2*pp+20)
        (ROOT/'FORECAST.json').write_text(canon(dict(factor=2,inclusive_CPU_forecast=forecast,pilot_AB_CPU=pp,measured_charged_CPU=used(),pass_gate=forecast<600)))
        if forecast>=600:raise RuntimeError('PILOT_TOO_SLOW / factor2 CPU forecast')
    elif cmd=='main':
        if not json.loads((ROOT/'FORECAST.json').read_text())['pass_gate']:raise RuntimeError('pilot budget required')
        own_run('main_A',['A',ROOT/'generated/main_A'])
        own_run('rebuild_B',['B',ROOT/'generated/rebuild_B'])
        compare('main_A','rebuild_B','MAIN_COMPARE')
    elif cmd=='manifest':
        records=[]
        for p in sorted((ROOT/'generated').rglob('*')):
            if p.is_file():
                data=p.read_bytes();records.append(dict(path=str(p.relative_to(ROOT)),bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
        (ROOT/'MANIFEST.json').write_text(json.dumps(records,sort_keys=True,indent=2)+'\n')
        # Four catalogues, finite controls, all failed/attempt CPU counted.
        controls=json.loads((ROOT/'generated/controls/CONTROLS.json').read_text())
        pre=json.loads((ROOT/'PRECHECK.json').read_text())
        total=dict(UTC=utc(),start_UTC=START.isoformat(),inclusive_CPU_bound=200+used(),unmetered_preparation_delivery_allowance=200,
                   supervised_charged_CPU=used(),labels_bound=pre['labels_four_bound']+controls['labels_bound'],
                   physical_rows_bound=pre['physical_rows_four_bound']+controls['physical_rows_bound'],
                   owned_children=sum(e.get('collected',False) for e in entries()),all_children_collected=all(e.get('collected',True) for e in entries()),
                   four_catalogues=True,generated_files=len(records),generated_bytes=sum(r['bytes'] for r in records))
        assert total['labels_bound']<=6000000 and total['physical_rows_bound']<=100000 and total['inclusive_CPU_bound']<600
        (ROOT/'RUNTIME.json').write_text(json.dumps(total,sort_keys=True,indent=2)+'\n');print(canon(total))
        checkpoint(dict(stage='delivery_manifest',event='after',UTC=utc()))
    else:raise ValueError(cmd)

if __name__=='__main__':main()
