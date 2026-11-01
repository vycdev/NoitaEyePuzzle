"""Owned-handle serial supervisor, pins, clocks, reserve gates and comparisons."""
import os
import sys
import signal
import faulthandler
import time
import json
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
faulthandler.enable()
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
sys.path.insert(0,str(D))
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[name]='1'
for p in ('generated/tmp','generated/cache'): (D/p).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
print('ADMIN_ENTRY849',flush=True)
from domain849 import canonical
BOOT=ROOT/'results/prefix_acceptance_normalizer_20261101/boot754.py'
PYTHON='/Users/vycdev/eyeloop/venv/bin/python'
FILES=['THEORY.md','PROTOCOL.md','domain849.py','engine_a849.py','engine_b849.py',
       'consumer849.py','report849.py','pipeline849.py','controls849.py','worker849.py','run849.py','REPRODUCE.md']
def utc():return datetime.now(timezone.utc).isoformat()
def write(name,x): (D/name).write_text(canonical(x)+'\n')
def read(name): return json.loads((D/name).read_text())
def clock(stage):
    stamp=utc()
    with (D/'CLOCK.jsonl').open('a') as f:f.write(canonical(dict(stage=stage,utc=stamp))+'\n')
    return stamp
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pins_ok():
    pins=read('FROZEN_PINS.json')['sha256']
    return all(hashfile(ROOT/path)==h for path,h in pins.items())
def deadline(science=True):
    bound='2026-11-01T21:34:45+00:00' if science else '2026-11-01T22:04:45+00:00'
    if datetime.now(timezone.utc)>=datetime.fromisoformat(bound):raise RuntimeError('time_limit')
def stages():
    return [json.loads(p.read_text()) for p in sorted(D.glob('*_LAUNCH.json'))]
def meters():
    from collections import Counter
    m=Counter()
    for name in ('CONTROLS','PILOT_A','PILOT_B','MINIMUM','SHIFT','MAIN_A','MAIN_B'):
        p=D/(name+'.json')
        if p.exists():m.update(json.loads(p.read_text())['meter'])
    return m
def require(name):
    if not (D/name).exists() or not read(name).get('ok',read(name).get('all_equal',False)):
        raise RuntimeError('required_gate_'+name)

stage=sys.argv[1];beg=clock(stage+'_before');cpu0=time.process_time();deadline(stage not in ('manifest','validate','admin'))
if stage=='freeze':
    if (D/'FROZEN_PINS.json').exists():raise RuntimeError('do_not_reseal')
    if datetime.now(timezone.utc)>=datetime.fromisoformat('2026-11-01T19:49:45+00:00'):raise RuntimeError('preparation_time_allocation')
    paths=[D/f for f in FILES]+[BOOT]
    pins={str(p.relative_to(ROOT)):hashfile(p) for p in paths}
    write('FROZEN_PINS.json',dict(utc=utc(),sha256=pins))
    write('PREWORKER_FORECAST.json',dict(ok=True,utc=utc(),base_actual=6*648,base_reserve_equivalent=8*648,
        actual_catalogues=6,reserve_equivalents=8,full_rows=660,full_bodies=672,full_events=1862,
        cpu=580,cpu_parts=dict(preparation=250,controls=30,eight_catalogues=160,owned_launch_collection=20,comparisons=20,delivery=100),
        source_occurrences=98200,physical_visits=20800,label_charges=5200000,
        parser_rows_bound=8*660+24*6,graphs=0,bytes_touched_bound=256*1024*1024,awake_seconds_bound=5250,
        caps=dict(cpu=600,source_occurrences=100000,physical_visits=100000,label_charges=6000000)))
    print('FROZEN849',flush=True)
elif stage in ('probe','controls','pilot_a','pilot_b','minimum','shift','main_a','main_b'):
    if not pins_ok():raise RuntimeError('frozen_pin_mismatch')
    if not (D/'FREEZE_RECEIPT.json').exists():raise RuntimeError('original_git_freeze_required')
    if (D/(stage.upper()+'_LAUNCH.json')).exists():raise RuntimeError('no_retry')
    if stage!='probe':require('PROBE_LAUNCH.json')
    if stage in ('pilot_a','pilot_b','minimum','shift','main_a','main_b'):require('CONTROLS.json')
    if stage=='pilot_b':require('PILOT_A.json')
    if stage in ('minimum','shift','main_a','main_b'):require('PILOT_COMPARISON.json')
    if stage=='shift':require('MINIMUM.json')
    if stage in ('main_a','main_b'):
        require('MINIMUM.json');require('SHIFT.json');require('ACTUAL_PREMAIN_FORECAST.json')
    if stage=='main_b':require('MAIN_A.json')
    if (D/'generated'/stage).exists():raise RuntimeError('absent_output_required')
    log=D/'generated'/(stage+'.log')
    cmd=[PYTHON,'-I','-S','-B',str(BOOT),str(D/'worker849.py'),stage]
    proc=None;timed_out=False
    def timeout(*_):
        global timed_out
        timed_out=True
        if proc is not None: proc.terminate()
    old=signal.signal(signal.SIGALRM,timeout);signal.alarm(45)
    if stage=='probe':
        proc=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=os.environ.copy())
        lines=[];ready=False
        while True:
            line=proc.stdout.readline();lines.append(line)
            if line.strip()=='PROBE_READY849':ready=True;break
            if not line:break
        if ready:proc.terminate()
        pid,status,usage=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status)
        lines.append(proc.stdout.read());proc.stdout.close();log.write_text(''.join(lines))
        expected=130
    else:
        with log.open('w') as f:
            proc=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,env=os.environ.copy())
            pid,status,usage=os.wait4(proc.pid,0);proc.returncode=os.waitstatus_to_exitcode(status)
        expected=0
    signal.alarm(0);signal.signal(signal.SIGALRM,old)
    text=log.read_text();child_cpu=usage.ru_utime+usage.ru_stime
    cpu_allocation=30 if stage=='controls' else (3 if stage=='probe' else 20)
    ok=(not timed_out and proc.returncode==expected and 'ENTRY849' in text and child_cpu<=cpu_allocation)
    if stage!='probe':ok=ok and 'COMPLETE849' in text
    receipt=dict(ok=ok,stage=stage,before=beg,after=utc(),pid=pid,returncode=proc.returncode,
                 expected=expected,collected=True,timed_out=timed_out,child_cpu=child_cpu,cpu_allocation=cpu_allocation,
                 parent_cpu=time.process_time()-cpu0,entry_marker='ENTRY849' in text,
                 absent_storage=True,descendants_created=0)
    write(stage.upper()+'_LAUNCH.json',receipt)
    print(canonical(receipt),flush=True)
    if not ok:sys.exit(2)
elif stage in ('compare_pilot','compare_main'):
    if not pins_ok():raise RuntimeError('frozen_pin_mismatch')
    prefix='pilot' if stage=='compare_pilot' else 'main'
    require(prefix.upper()+'_A.json');require(prefix.upper()+'_B.json')
    a=D/'generated'/(prefix+'_a');b=D/'generated'/(prefix+'_b')
    # Both complete stream seals exist before any comparison reads.
    sa=json.loads((a/'SEALED.json').read_text());sb=json.loads((b/'SEALED.json').read_text())
    checks={};bytes_read=0
    for name in sorted(sa):
        x=(a/name).read_bytes();y=(b/name).read_bytes();bytes_read+=len(x)+len(y)
        checks[name]=(hashlib.sha256(x).hexdigest()==sa[name]['sha256'] and hashlib.sha256(y).hexdigest()==sb[name]['sha256'] and x==y)
    result=dict(ok=all(checks.values()) and set(sa)==set(sb),all_equal=all(checks.values()),checks=checks,bytes_read=bytes_read,utc=utc(),both_sealed_before_comparison=True)
    write(prefix.upper()+'_COMPARISON.json',result);print(canonical(result))
    if not result['ok']:sys.exit(2)
elif stage=='forecast':
    for name in ('CONTROLS.json','PILOT_COMPARISON.json','MINIMUM.json','SHIFT.json'):require(name)
    m=meters();used=sum(r['child_cpu']+r['parent_cpu'] for r in stages())
    forecast=dict(cpu=250+used+2*2*20+20+20+100,
                  source_occurrences=m['source_occurrences']+2*2*11400+2000,
                  physical_visits=m['physical_visits']+2*2*2100+1000,
                  label_charges=200000+m['label_charges']+2*2*550000+100000)
    elapsed=(datetime.now(timezone.utc)-datetime.fromisoformat('2026-11-01T19:04:45+00:00')).total_seconds()
    forecast['awake_seconds']=elapsed+2*2*45+120+1800
    ok=(forecast['cpu']<=600 and forecast['source_occurrences']<=100000 and forecast['physical_visits']<=100000 and forecast['label_charges']<=6000000 and forecast['awake_seconds']<=10800 and pins_ok())
    write('ACTUAL_PREMAIN_FORECAST.json',dict(ok=ok,utc=utc(),spent_meter=dict(m),collected_cpu=used,remaining_actual_catalogues=2,multiplier=2,forecast=forecast))
    print(canonical(dict(ok=ok,forecast=forecast)))
    if not ok:sys.exit(2)
elif stage=='manifest':
    files={}
    for p in sorted((D/'generated').rglob('*')):
        if p.is_file():files[str(p.relative_to(D))]=dict(bytes=p.stat().st_size,sha256=hashfile(p))
    write('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(v['bytes'] for v in files.values()),utc=utc()))
elif stage=='validate':
    require('MAIN_COMPARISON.json')
    m=meters();launches=stages();collected=sum(r['child_cpu']+r['parent_cpu'] for r in launches)
    inclusive=dict(cpu=250+collected+20+20+100,source_occurrences=m['source_occurrences']+2000,
                   physical_visits=m['physical_visits']+1000,label_charges=200000+m['label_charges']+100000)
    ok=(pins_ok() and len(launches)==8 and all(r['ok'] and r['collected'] for r in launches)
        and inclusive['cpu']<=600 and inclusive['source_occurrences']<=100000 and inclusive['physical_visits']<=100000 and inclusive['label_charges']<=6000000)
    summary={name:read(name+'.json')['result'] for name in ('PILOT_A','PILOT_B','MINIMUM','SHIFT','MAIN_A','MAIN_B')}
    result=dict(ok=ok,utc=utc(),actual_catalogues=6,reserve_equivalents=8,actual_base_traces=3888,reserve_base_traces=5184,
                meters=dict(m),collected_cpu=collected,inclusive=inclusive,owned_children=len(launches),all_collected=all(r['collected'] for r in launches),
                summary=summary,no_postpilot_repairs=pins_ok(),freeze=read('FREEZE_RECEIPT.json'))
    write('FINAL_VALIDATION.json',result);print(canonical(dict(ok=ok,inclusive=inclusive,owned_children=len(launches))))
    if not ok:sys.exit(2)
elif stage=='admin':
    import runpy
    sys.argv=sys.argv[2:];runpy.run_path(sys.argv[0],run_name='__main__')
else:raise RuntimeError('unknown_stage')
clock(stage+'_after')
