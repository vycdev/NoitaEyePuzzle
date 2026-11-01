print('STEP834_WORKER_ENTRY', flush=True)
import faulthandler
faulthandler.enable()
import os,sys,signal,time,json,hashlib,copy
from pathlib import Path
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
G=D/'generated'
for name in ('tmp','cache'):
    (G/name).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name]='1'
sys.path.insert(0,str(D))
from engine import primary_rows,secondary_rows,histogram_laws,tensor_laws,assemble,decision,independently_resampled_laws
from consumer import canonical,render,consume

def write(path,value):
    path.write_bytes(canonical(value))

def heartbeat(stage):
    write(G/'heartbeat.json',dict(stage=stage,cpu=time.process_time(),wall=time.time(),pid=os.getpid()))

def checkpoint(stage,detail):
    from datetime import datetime,timezone
    line=dict(utc=datetime.now(timezone.utc).isoformat(),stage=stage,cpu=time.process_time(),detail=detail)
    with (D/'CHECKPOINTS.jsonl').open('ab') as f:
        f.write(canonical(line))
    heartbeat(stage)

def seal(directory,obj):
    directory.mkdir(parents=True,exist_ok=False)
    report=render(obj)
    verdict=consume(report)
    files={'OBJECT.json':canonical(obj),'LAWS.json':canonical(obj['laws']),
           'SUPPORT.json':canonical(obj['support']),'WITNESS.json':canonical(obj['support']['witness']),
           'DECISION.json':canonical(obj['decision']),'REPORT.md':report,'CONSUMER.json':canonical(verdict)}
    for name,data in files.items():
        (directory/name).write_bytes(data)
    manifest={name:dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()) for name,data in files.items()}
    write(directory/'SEALED.json',manifest)
    if not verdict['ok']:
        raise RuntimeError('baseline consumer failed:'+repr(verdict))
    return manifest

def clone(value):
    return copy.deepcopy(value)

def physical_mutant(base,name):
    arm='P' if name=='wrong_prefix' else 'F'
    changed=primary_rows(name,only=arm)
    rows=changed+clone([r for r in base['rows'] if r['m']!=arm])
    rows.sort(key=lambda r: (('P','F').index(r['m']),r['k'],r['s']!='',r['s']))
    return assemble(rows,histogram_laws(rows))

def controls(base,out):
    out.mkdir()
    receipts=[]
    mutants={name:physical_mutant(base,name) for name in ('wrong_prefix','independent_reused','shared_split')}
    def route(name,obj,expected,reportswap=None,kind='semantic',physical=False,before=None):
        full=render(obj)
        report=reportswap(full) if reportswap else full
        verdict=consume(report)
        (out/(name+'.md')).write_bytes(report)
        receipt=dict(name=name,expected_accept=expected,accepted=verdict['ok'],pass_control=verdict['ok']==expected,
                     credit=kind,physical_mutation=physical,object_sha256=hashlib.sha256(canonical(obj)).hexdigest(),
                     report_sha256=hashlib.sha256(report).hexdigest(),consumer=verdict,
                     pre_suppression_decision=before,decision=obj['decision'])
        receipts.append(receipt)
        write(out/(name+'.receipt.json'),receipt)
        heartbeat('control:'+name)
    for name,obj in mutants.items():
        route(name,obj,False,physical=True)
    obj=clone(base)
    obj['laws']=independently_resampled_laws(base['rows'])
    from engine import summaries
    obj['summary']=summaries(obj['laws'])
    obj['decision']=decision(obj)
    route('resample',obj,False,physical=True)
    obj=clone(base)
    obj['support']['sizes'][1]=128
    obj['support']['duplicate_multiplicities']['F']={1:128}
    obj['support']['entropy_bits']['F']=7.0
    route('unused_bit',obj,False)
    obj=clone(base)
    counts=obj['laws'][0]['n']
    counts.pop(counts.index(0))
    route('omitted_zero',obj,False,kind='integrity')
    obj=clone(base)
    obj['laws'].pop()
    route('omitted_pair',obj,False,kind='integrity')
    def wrong_probability(report):
        from consumer import parse
        _,obj=parse(report)
        obj['summary']['P']['joint_probability']=[17,128]
        return render(obj)
    route('report_probability',clone(base),False,reportswap=wrong_probability,kind='report_semantic')
    obj=clone(mutants['wrong_prefix'])
    before=clone(obj['decision'])
    obj['decision']=clone(base['decision'])
    route('suppressed_discrepancy',obj,False,physical=True,before=before)
    obj=clone(base)
    obj['completion']='CPU_CAP'
    route('cap_exact',obj,False,kind='integrity')
    obj=clone(base)
    obj['rows'].pop()
    route('omitted_response',obj,False,kind='integrity')
    route('report_verdict',clone(base),False,
          reportswap=lambda b:b.replace(b'Verdict: SHARED_KEY_CONTRAST',b'Verdict: NO_CONTRAST'),kind='report_semantic')
    route('report_truncation',clone(base),False,reportswap=lambda b:b[:-20],kind='interface_only')
    obj=clone(base)
    obj['naming']=[2,0,1]
    obj['reset']=2
    for row in obj['rows']:
        row['w']=''.join(str(obj['naming'][int(c)]) for c in row['w'])
    # Wires in laws/support remain explicitly coordinate-indexed, while body
    # reports use named labels. Consumer normalizes the latter and reset.
    route('legal_naming',obj,True,kind='legal_no_sensitivity')
    obj=clone(base)
    obj['companion']='padding_flip'
    route('legal_padding',obj,True,kind='legal')
    obj=assemble(clone(base['rows']),tensor_laws('independent'),coupling='independent')
    route('legal_independent',obj,True,kind='legal_NO_CONTRAST')
    result=dict(status='PASS' if all(r['pass_control'] for r in receipts) else 'FAILED_CONTROL',
                faults=13,legal=3,receipts=receipts,physical_generation_charge=6912,
                consumer_charge=16*2304)
    write(D/'CONTROLS.json',result)
    if result['status']!='PASS':
        raise RuntimeError('FAILED_CONTROL')

def pilot_false(base,out):
    from engine import summaries
    # Reuse retained mutant rows, no fresh physical catalogue. Cold pilot
    # independently rebuilds the baseline and routes full alternative laws.
    receipts=[]
    for name in ('shared_split','resample'):
        if name=='shared_split':
            from consumer import parse
            _,mutant=parse((G/'controls_faults'/'shared_split.md').read_bytes())
            laws=mutant['laws']
        else:
            laws=tensor_laws('independent')
        obj=clone(base)
        obj['laws']=clone(laws)
        obj['summary']=summaries(laws)
        obj['decision']=decision(obj)
        report=render(obj)
        (out/(name+'.md')).write_bytes(report)
        verdict=consume(report)
        receipts.append(dict(name=name,rejected=not verdict['ok'],fork=obj['decision']['fork'],consumer=verdict))
    result=dict(status='PASS' if all(r['rejected'] for r in receipts) else 'PILOT_STOP',
                exact_sensitivity=True,statistical_power_claim=False,receipts=receipts,
                consumer_charge=2*2304)
    write(D/'PILOT.json',result)
    if result['status']!='PASS':
        raise RuntimeError('PILOT_STOP')

def compare():
    # Read rebuild seal first. Primary output has not been opened by this
    # program before both immutable output seals exist.
    b=G/'rebuild'
    bseal=json.loads((b/'SEALED.json').read_bytes())
    aseal=json.loads((G/'main'/'SEALED.json').read_bytes())
    comparisons={}
    for name,meta in bseal.items():
        right=(b/name).read_bytes()
        left=(G/'main'/name).read_bytes()
        assert hashlib.sha256(right).hexdigest()==meta['sha256']
        assert hashlib.sha256(left).hexdigest()==aseal[name]['sha256']
        comparisons[name]=dict(equal=left==right,bytes=len(left),sha256=meta['sha256'])
    assert all(r['equal'] for r in comparisons.values())
    obj=json.loads((b/'OBJECT.json').read_bytes())
    result=dict(status='REPLICATION_COMPLETE',files=comparisons,summary=obj['summary'],
                support={k:v for k,v in obj['support'].items() if k!='functions'},
                rows=len(obj['rows']),pairs=len(obj['laws']),cells=sum(len(r['n']) for r in obj['laws']),
                physical_rows_charged=76032,producer_parser_atom_occurrence_charge=4105728)
    write(D/'REBUILD.json',result)

def main():
    mode=sys.argv[1]
    checkpoint('before_'+mode,{'output_must_be_absent':mode not in ('compare','probe')})
    if mode=='probe':
        def stop(sig,frame):
            print('OWN_PROBE_INTERRUPT_COLLECTABLE',flush=True)
            raise SystemExit(130)
        signal.signal(signal.SIGINT,stop)
        print('OWN_PROBE_READY',flush=True)
        signal.pause()
        return
    if mode=='compare':
        compare()
    else:
        out=G/mode
        if out.exists():
            raise RuntimeError('storage not empty:'+str(out))
        if mode=='rebuild':
            rows=secondary_rows()
            laws=tensor_laws()
        else:
            rows=primary_rows()
            laws=histogram_laws(rows)
        obj=assemble(rows,laws)
        manifest=seal(out,obj)
        if mode=='controls':
            controls(obj,G/'controls_faults')
        elif mode=='pilot':
            pilot_false(obj,out)
        checkpoint('sealed_'+mode,{'files':manifest,'summary':obj['summary'],
                                 'rows':len(rows),'consumer_charge':2304,'physical_generation_charge':4608})
    checkpoint('after_'+mode,{'complete':True})
    print('STEP834_COMPLETE '+mode,flush=True)

if __name__=='__main__':
    main()
