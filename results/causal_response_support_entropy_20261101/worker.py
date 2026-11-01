print('STEP836_WORKER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,signal,time,json,hashlib,resource
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
resource.setrlimit(resource.RLIMIT_CPU,(60,61))
D=Path(__file__).resolve().parent
G=D/'generated'
sys.path.insert(0,str(D))
import science as s

def utc():
    return datetime.now(timezone.utc).isoformat()

def write(path,obj):
    path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')

def heartbeat(stage):
    write(G/'heartbeat.json',{'utc':utc(),'cpu':time.process_time(),'stage':stage})

def seal(folder,names):
    pins={}
    for name in names:
        data=(folder/name).read_bytes()
        pins[name]={'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    write(folder/'SEALED.json',pins)
    return pins

def save_catalogue(name,method):
    folder=G/name
    folder.mkdir()  # empty-storage requirement; no overwrite
    heartbeat(name+'_producer')
    obj=s.object_produce(method)
    report=s.render(obj)
    (folder/'REPORT.md').write_text(report)
    result=s.consumer((folder/'REPORT.md').read_text())
    write(folder/'CATALOGUE.json',obj['catalogue'])
    write(folder/'PHYSICAL.json',{'physical':obj['physical'],'summary':obj['physical_summary']})
    write(folder/'RECURRENCE.json',obj['recurrence'])
    write(folder/'DECISION.json',obj['decision'])
    write(folder/'CONSUMER.json',result)
    pins=seal(folder,('CATALOGUE.json','PHYSICAL.json','RECURRENCE.json','DECISION.json','REPORT.md','CONSUMER.json'))
    assert result['pass'],result
    assert obj['decision']['verdict']=='THEOREM_AND_COUNTS_COMPLETE'
    heartbeat(name+'_sealed')
    return obj,pins

def run_route(base,name,folder,legal=False):
    folder.mkdir()
    heartbeat('route_'+name)
    report=s.route(base,name)
    # This is the only consumer entry, fed the actual persisted full report.
    (folder/'REPORT.md').write_text(report)
    result=s.consumer((folder/'REPORT.md').read_text())
    write(folder/'CONSUMER.json',result)
    pins=seal(folder,('REPORT.md','CONSUMER.json'))
    assert result['evidence']['report_parse_entered']
    assert result['pass']==legal,(name,result)
    if name!='report_truncation':
        assert result['evidence']['parsed'] and result['evidence']['semantic_entered'],(name,result)
        assert result['evidence']['physical_checked'],(name,result)
    return {'name':name,'expected_pass':legal,'consumer':result,'sealed':pins}

def compare_dirs(left,right):
    # Called only after both whole directories are sealed. Never from B.
    lp=json.loads((left/'SEALED.json').read_text())
    rp=json.loads((right/'SEALED.json').read_text())
    assert lp==rp,(left,right,'HASH_MISMATCH')
    for name in lp:
        assert (left/name).read_bytes()==(right/name).read_bytes(),name
    return {'pass':True,'files':lp,'total_bytes':sum(v['bytes'] for v in lp.values())}

mode=sys.argv[1]
started=utc()
heartbeat(mode+'_entry')
try:
    if mode=='probe':
        def interrupted(sig,frame):
            print('OWN_PROBE_INTERRUPT_COLLECTABLE',flush=True)
            raise SystemExit(130)
        signal.signal(signal.SIGINT,interrupted)
        print('OWN_PROBE_READY',flush=True)
        signal.pause()
    elif mode=='controls':
        base,pins=save_catalogue('controls_A','A')
        records=[]
        for name in s.FAULTS:
            records.append(run_route(base,name,G/('control_'+name)))
        for name in s.LEGAL:
            records.append(run_route(base,name,G/('legal_'+name),True))
        write(D/'CONTROLS.json',{'baseline':pins,'routes':records,
                               'faults_rejected':len(s.FAULTS),'legal_passed':len(s.LEGAL)})
    elif mode=='pilot':
        base,pa=save_catalogue('pilot_A','A')
        other,pb=save_catalogue('pilot_B','B')
        comparison=compare_dirs(G/'pilot_A',G/'pilot_B')
        routes=[run_route(base,n,G/('pilot_fault_'+n))
                for n in ('pilot_support','uniform','history_alias')]
        larger=[{'n':r['n'],'a':r['a'],'l':r['l'],'support':r['f_support'],
                 'r_values':[v['r'] for v in r['spectrum']]}
                for r in base['recurrence'] if len(r['spectrum'])>1]
        if not larger:
            # Frozen fallback; its extra route would exceed the original
            # route count, so STOP, retain PROOF_PARTIAL rather than silently
            # authorize another catalogue/consumer. Paper counterexample makes
            # absence itself a proof/check discrepancy.
            raise AssertionError('PROOF_COUNTEREXAMPLE_NOT_SEEN;STOP')
        write(D/'PILOT.json',{'comparison':comparison,'routes':routes,
                            'nonuniform_cells':larger,'fallback_not_needed':True})
    elif mode=='main':
        assert json.loads((D/'BUDGET_GATE.json').read_text())['pass_budget']
        assert (D/'PILOT.json').exists()
        save_catalogue('main_A','A')
    elif mode=='rebuild':
        # No primary path is read or passed into this implementation.
        save_catalogue('rebuild_B','B')
    elif mode=='compare':
        receipt=compare_dirs(G/'main_A',G/'rebuild_B')
        # Primary output is first opened here after rebuild seals.
        rec=json.loads((G/'rebuild_B'/'RECURRENCE.json').read_text())
        physical=json.loads((G/'rebuild_B'/'PHYSICAL.json').read_text())
        receipt['recurrence']=rec
        receipt['physical_summary']={m:{k:v for k,v in x.items() if k!='functions'}
                                     for m,x in physical['summary'].items()}
        write(D/'REBUILD.json',receipt)
    else:
        raise ValueError(mode)
finally:
    if mode!='probe':
        write(D/('STAGE_'+mode.upper()+'.json'),{'before_utc':started,'after_utc':utc(),
                                             'counters':dict(s.COUNTS),'own_cpu':time.process_time()})
        heartbeat(mode+'_exit')
