print('SUPERVISOR_ENTRY841',flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
import time
import json
import hashlib
import subprocess
import resource
from pathlib import Path
from datetime import datetime,timezone

D=Path(__file__).resolve().parent
G=D/'generated'
PY='/Users/vycdev/eyeloop/venv/bin/python'
BOOT=D.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
WORK=D/'study841.py'
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
SCIENCE_CUTOFF=datetime(2026,11,1,18,55,25,tzinfo=timezone.utc).timestamp()
OWN=None
LAUNCHES=[]
BASECPU=resource.getrusage(resource.RUSAGE_CHILDREN)
SELFCPU=time.process_time()
CAPS={'rows':100000,'labels':6000000,'pairs':200000,'graph':2000000,'transitions':5000000,'parser':2000000}
FAULTS=[('wrong_neighbor','neighbor_volume'),('omit_invalid','observation_coverage'),
        ('false_d3','pair_relation'),('drop_reset','reset_domain'),
        ('drop_empty','reset_domain'),('drop_nochange','observation_coverage'),
        ('accept_ambiguous','ambiguous_decode'),('changed_symbol','changed_symbol'),
        ('false_correction','false_correction'),('boundary_cost','boundary_cost'),
        ('upper_as_achievable','upper_not_achievable'),('altered_headline','headline'),
        ('altered_report','neighbor_volume'),('cap_as_exact','cap_decision')]
STREAMS=['wires.json','errors.json','incidence.json','certificates.json','decision.json','FULL_REPORT.md','consumer.json']

def utc(): return datetime.now(timezone.utc).isoformat()
def write(p,obj): p.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime-BASECPU.ru_utime-BASECPU.ru_stime+time.process_time()-SELFCPU
def forward(sig,frame):
    if OWN is not None and OWN.poll() is None:
        OWN.send_signal(sig)

signal.signal(signal.SIGINT,forward)
signal.signal(signal.SIGTERM,forward)

def launch(tag,args,probe=False):
    global OWN
    if time.time()>=SCIENCE_CUTOFF: raise RuntimeError('SCIENCE_CUTOFF')
    print('STAGE '+tag+' '+utc(),flush=True)
    log=G/(tag+'.log')
    receipt={'tag':tag,'start_utc':utc(),'args':args,'attempts':[]}
    for attempt in range(3):
        a={'attempt':attempt,'start_utc':utc()}
        before=cpu()
        with log.open('a') as f:
            OWN=subprocess.Popen([PY,'-I','-S','-B',str(BOOT),str(WORK)]+args,
                                 stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,
                                 env=os.environ.copy())
            a['pid']=OWN.pid
            if probe:
                # Only this freshly owned child is signalled. Readiness is bounded.
                for _ in range(100):
                    if 'PROBE_READY' in log.read_text(): break
                    time.sleep(.02)
                else: raise RuntimeError('probe failed readiness')
                forward(signal.SIGINT,None)
                a['forwarded_interrupt']=True
            try:
                rc=OWN.wait(timeout=90)
            except subprocess.TimeoutExpired:
                # Own PID only; no unrelated process inventory. Mac TIME measures CPU.
                raw=subprocess.check_output(['/bin/ps','-p',str(OWN.pid),'-o','time='],text=True).strip()
                parts=raw.split(':'); used=float(parts[-1])+60*float(parts[-2])
                if len(parts)>2: used+=3600*float(parts[-3])
                a['cpu_at_90_wall']=used
                if used<1:
                    a['startup_stall']=True
                    OWN.send_signal(signal.SIGINT)
                    try: rc=OWN.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        OWN.kill(); rc=OWN.wait()
                else:
                    try: rc=OWN.wait(timeout=min(180,max(1,SCIENCE_CUTOFF-time.time())))
                    except subprocess.TimeoutExpired:
                        OWN.send_signal(signal.SIGINT)
                        try: rc=OWN.wait(timeout=5)
                        except subprocess.TimeoutExpired: OWN.kill(); rc=OWN.wait()
            a.update(exit=rc,collected=True,end_utc=utc(),cpu=cpu()-before)
        OWN=None
        receipt['attempts'].append(a)
        write(G/(tag+'.runtime.json'),receipt)
        if a.get('startup_stall') and attempt<2: continue
        LAUNCHES.append(receipt)
        if rc!=(130 if probe else 0): raise RuntimeError('worker exit '+str(rc)+' '+tag)
        break
    print('COLLECTED '+tag+' '+utc(),flush=True)

def compare(a,b):
    # Each seal must exist before the first cross-route read/comparison.
    assert (a/'SEALED.json').exists() and (b/'SEALED.json').exists()
    records=[]
    for f in STREAMS:
        aa=(a/f).read_bytes(); bb=(b/f).read_bytes()
        records.append({'file':f,'equal':aa==bb,'bytes':len(aa),'sha256':hashlib.sha256(aa).hexdigest()})
    return records

def aggregate():
    counts={k:0 for k in CAPS}
    for p in sorted(G.glob('*/meters.json')):
        meter=json.loads(p.read_text())
        for k,v in meter['counts'].items(): counts[k]+=v
    return counts

def checkpoint(stage,extra=None):
    result={'stage':stage,'utc':utc(),'counts':aggregate(),'supervised_cpu':cpu(),
            'conservative_cpu':200+cpu()+len(LAUNCHES),'owned_handles':len(LAUNCHES),
            'all_collected':all(a['collected'] for r in LAUNCHES for a in r['attempts']),
            'launches':LAUNCHES,'extra':extra}
    write(D/('CHECKPOINT_'+stage+'.json'),result)
    for k,v in result['counts'].items():
        if v>CAPS[k]: raise RuntimeError('inclusive cap '+k)
    if result['conservative_cpu']>600: raise RuntimeError('inclusive CPU cap')
    return result

def meters(path): return json.loads((path/'meters.json').read_text())
def consumer(path): return json.loads((path/'consumer.json').read_text())

def main():
    if len(sys.argv)>1 and sys.argv[1]=='probe':
        launch('interrupt_probe',['probe'],True)
        checkpoint('PROBE')
        return
    controls=[]
    for fault,tag in FAULTS:
        out=G/('control_'+fault)
        launch('control_'+fault,['run',str(out),'A','native_control' if fault in ('false_correction','boundary_cost') else 'control','id',fault])
        got=consumer(out)
        ok=not got['accepted'] and tag in got['errors']
        controls.append({'fault':fault,'expected':tag,'detected':ok,'errors':got['errors']})
        if not ok:
            checkpoint('FAILED_CONTROLS',controls); raise RuntimeError('control '+fault)
    for name in ('id','reverse'):
        out=G/('legal_'+name)
        launch('legal_'+name,['run',str(out),'A','control',name,'none'])
        got=consumer(out)
        controls.append({'legal':name,'passed':got['accepted'],'errors':got['errors']})
        if not got['accepted']:
            checkpoint('FAILED_CONTROLS',controls); raise RuntimeError('legal '+name)
    checkpoint('CONTROLS',controls)
    for route in ('A','B'):
        out=G/('pilot_'+route)
        launch('pilot_'+route,['run',str(out),route,'full','id','none'])
    comparison=compare(G/'pilot_A',G/'pilot_B')
    ca=consumer(G/'pilot_A'); cb=consumer(G/'pilot_B')
    checks={'both_accepted':ca['accepted'] and cb['accepted'],
            'all_streams_equal':all(x['equal'] for x in comparison),
            'constrained_distance2_counterexample':any(x['N']==3 and x['n']==2 and x['distance2_K_nonconfusable']>0 for x in ca['tiny']),
            'positive_native_distance3_witness':all(x['all_corrected'] for x in ca['native']) and len(ca['native'])==2}
    pilot=checkpoint('PILOT',{'comparison':comparison,'checks':checks})
    if not all(checks.values()): raise RuntimeError('FAILED_REQUIRED_PILOT')
    ma=meters(G/'pilot_A'); mb=meters(G/'pilot_B')
    forecast={k:pilot['counts'][k]+2*(ma['counts'].get(k,0)+mb['counts'].get(k,0)) for k in CAPS}
    forecast['rows']+=1000
    remaining_cpu=sum(r['attempts'][-1]['cpu'] for r in LAUNCHES if r['tag'].startswith('pilot_'))
    cpu_forecast=200+cpu()+len(LAUNCHES)+2*(remaining_cpu+2)+20
    gate={'utc':utc(),'forecast':forecast,'caps':CAPS,'cpu_forecast':cpu_forecast,'cpu_cap':600,
          'row_delivery_reserve':1000,'cpu_delivery_extra':20,
          'passed':all(forecast[k]<=CAPS[k] for k in CAPS) and cpu_forecast<=600}
    write(D/'AUTHORIZING_FORECAST.json',gate)
    if not gate['passed']: raise RuntimeError('FACTOR_TWO_BUDGET_GATE')
    for route in ('A','B'):
        out=G/('main_'+route)
        launch('main_'+route,['run',str(out),route,'full','id','none'])
    comparison=compare(G/'main_A',G/'main_B')
    ca=consumer(G/'main_A'); cb=consumer(G/'main_B')
    if not (ca['accepted'] and cb['accepted'] and all(x['equal'] for x in comparison)):
        checkpoint('FAILED_MAIN',{'comparison':comparison}); raise RuntimeError('MAIN_REBUILD_FAILURE')
    checkpoint('COMPLETE',{'comparison':comparison,'summary':ca,'controls':controls})

if __name__=='__main__':
    try: main()
    except BaseException as e:
        if OWN is not None:
            if OWN.poll() is None: OWN.send_signal(signal.SIGINT)
            try: OWN.wait(timeout=5)
            except subprocess.TimeoutExpired: OWN.kill(); OWN.wait()
        write(D/'STOP.json',{'utc':utc(),'exception':repr(e),'counts':aggregate(),'cpu':cpu(),
                            'launches':LAUNCHES,'owned_child_collected':OWN is None or OWN.poll() is not None})
        raise
