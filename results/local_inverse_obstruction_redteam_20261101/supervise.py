"""Single scientific child at a time, collected handles, immutable freeze."""
import sys,os,json,hashlib,subprocess,time,resource,signal,faulthandler,datetime
from pathlib import Path
faulthandler.enable(); print('ENTRY supervisor',flush=True)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
import schema
D=Path(__file__).resolve().parent
PY='/Users/vycdev/eyeloop/venv/bin/python3.12'
START='2026-11-01T22:27:14+00:00'
DEADLINE=datetime.datetime.fromisoformat(START).timestamp()+3*3600
SCIENCE_END=DEADLINE-1800
children=[]; result=dict(status='INCOMPLETE',children=children,start_utc=START)
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def persist():
    (D/'SUPERVISION.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
def checkclock(stage):
    result.setdefault('checkpoints',[]).append(dict(stage=stage,utc=now(),remaining=DEADLINE-time.time()))
    persist()
    if time.time()>=SCIENCE_END: raise RuntimeError('final 30 minutes reserved')
def launch(name):
    checkclock(name)
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    cap=schema.LIMITS['cpu'] if name in schema.STAGES else schema.FIXED['controls' if name=='controls' else 'comparison']['cpu']
    handle=subprocess.Popen([PY,'-I','-S','-B',str(D/'boot754.py'),str(D/'driver.py'),name],cwd=D.parents[1],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=os.environ.copy())
    entry=dict(stage=name,pid=handle.pid,utc=now(),collected=False)
    children.append(entry); persist()
    try:
        output,_=handle.communicate(timeout=cap*4+10)
    except subprocess.TimeoutExpired:
        handle.terminate()
        try: output,_=handle.communicate(timeout=5)
        except subprocess.TimeoutExpired: handle.kill(); output,_=handle.communicate()
        entry['timeout']=True
    finally:
        if handle.poll() is None: handle.terminate(); output,_=handle.communicate()
        entry['collected']=True; entry['exit']=handle.returncode
        after=resource.getrusage(resource.RUSAGE_CHILDREN)
        entry['child_cpu']=(after.ru_utime+after.ru_stime)-(before.ru_utime+before.ru_stime)
        persist()
    (D/'generated'/(name+'.log')).write_bytes(output)
    if handle.returncode!=0: raise RuntimeError('required stage failure: '+name)
    receipt=json.loads((D/(name+'_RECEIPT.json')).read_text())
    if receipt['status']!='PASS': raise RuntimeError('nonpass receipt')
    checkclock(name+':checkpoint')
    return receipt
def capacity(equivalents):
    return {k:sum(v[k] for v in schema.FIXED.values())+equivalents*schema.LIMITS[k] for k in schema.GLOBAL}
try:
    freeze=json.loads((D/'FREEZE.json').read_text())
    for name,sha in freeze['source_sha256'].items():
        if hashlib.sha256((D/name).read_bytes()).hexdigest()!=sha: raise RuntimeError('frozen source mismatch '+name)
    if not all(v<=schema.GLOBAL[k] for k,v in capacity(14).items()): raise RuntimeError('initial funding')
    checkclock('owned_probe')
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    p=subprocess.Popen([PY,'-I','-S','-B',str(D/'boot754.py'),str(D/'probe.py')],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    entry=dict(stage='owned_probe',pid=p.pid,collected=False); children.append(entry); persist()
    try:
        line=p.stdout.readline()
        if line!=b'ENTRY owned probe\n': raise RuntimeError('probe entry')
        p.terminate(); tail,_=p.communicate(timeout=5)
        if p.returncode!=-signal.SIGTERM: raise RuntimeError('probe collection status')
    finally:
        if p.poll() is None: p.terminate(); p.communicate()
        entry.update(collected=True,exit=p.returncode,child_cpu=(resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime)-(before.ru_utime+before.ru_stime))
        persist()
    launch('controls')
    pilots={name:launch(name) for name in ('coldA','coldB','M1','M2')}
    launch('pilot_compare')
    checkclock('joint_authorization')
    for mode in ('M1','M2'):
        c=pilots[mode]['result']['c_result']; diag=c['diagnostics']
        if not c['ok'] or diag['epsilon_rows']!=12 or diag['unchanged_rows']<70: raise RuntimeError('mutant full gate')
        for tag,counts in diag['named'].items():
            affected=tag.endswith('/DIFF') if mode=='M1' else tag.endswith('/DIRECT')
            if affected and not all(v>0 for v in counts.values()): raise RuntimeError('named mutant lacks effect '+tag)
            if not affected and any(counts.values()): raise RuntimeError('unchanged mutant law corrupted')
    forecast=capacity(4+2*2+8) # spent four + twice two remaining + EIGHT still-unused
    authorization=dict(utc=now(),passed=all(v<=schema.GLOBAL[k] for k,v in forecast.items()),
                       spent_equivalents=4,twice_remaining=4,additional_unused=8,forecast=forecast,
                       all_fixed_allowances_charged=True,refund=False)
    # Joint component gate; compare-stage meters accumulated over BOTH invocations below.
    if not authorization['passed']: raise RuntimeError('joint forecast')
    (D/'AUTHORIZATION.json').write_text(json.dumps(authorization,sort_keys=True,indent=2)+'\n')
    launch('mainA'); launch('mainB') # no A read by mainB process before its SEAL
    launch('compare')
    combined={k:sum(json.loads((D/(s+'_RECEIPT.json')).read_text())['meters'][k] for s in ('pilot_compare','compare')) for k in ('occ','coord','scalar','bytes')}
    if any(v>schema.FIXED['comparison'][k] for k,v in combined.items()): raise RuntimeError('aggregate comparison component')
    result.update(status='NUMERICAL_SEAL_COMPLETE',numerical_seal_utc=now(),comparison_component=combined,
                  charged_inclusive=capacity(6),measured_child_cpu=sum(x['child_cpu'] for x in children),
                  measured_parent_cpu=time.process_time(),unused_equivalents=8)
except BaseException as exc:
    result['exception']=repr(exc)
finally:
    result['finish_utc']=now(); result['collected']=sum(x['collected'] for x in children)
    persist(); print(json.dumps(result,sort_keys=True),flush=True)
if result['status']!='NUMERICAL_SEAL_COMPLETE': raise SystemExit(1)
