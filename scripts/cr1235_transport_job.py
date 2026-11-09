"""Frozen completion of the gated1226copy-free puzzle call and six comparisons."""
from cr1235_common import *
import signal

STOP=False
def stopping(signum,frame):
    global STOP
    STOP=True

def verify_frozen_input_hashes():
    """Hash-only preflight of this pushed job; no packet parse or puzzle fit."""
    setup();clock('stage4_frozen_transport_input_hash_preflight')
    f=read(R/'FREEZE_TRANSPORT1235.json');proof=read(R/'TRANSPORT_PUSH1235.json')
    assert proof['freeze']==pin(R/'FREEZE_TRANSPORT1235.json')and proof['pushed_before_request']
    for e in f['pins']:assert pin(ROOT/e['path'])==e,('FROZEN_DRIFT',e['path'])
    assert pin(ROOT/f['gate']['path'])==f['gate']and read(ROOT/f['gate']['path'])['status']=='PASS'
    col=read(R/'JOBCOLLECT1235.json');assert col['status']=='COLLECTED'and not col['verified_real_SAT']
    rows=[]
    for j in f['calls']:
        expected=j['source'];actual=pin(Path(expected['path']));assert actual==expected,('FROZEN_INPUT_HASH_MISMATCH',j['id'])
        rows.append(dict(id=j['id'],source=actual,matched_frozen_SHA256_and_bytes=True))
    dump('TRANSPORT_INPUT_HASHES1235',dict(utc=utc(),status='PASS',freeze=pin(R/'FREEZE_TRANSPORT1235.json'),frozen_job_program=pin(Path(__file__)),rows=rows,payload_parses=0,puzzle_fits=0,scope='Hash-only mode of the pushed frozen program selected for submission; exact allowlisted lane2 files read-only. No packet parsing, plaintext inspection, score or decoder run. Actual parsing/fitting remains restricted to the accepted jobcopy.'))
    checkpoint('stage4 frozenjob hashonly preflight all7exact input commitments')

def independent(spec,o,base):
    from cr1235_transport import atlas_for,replay
    d=spec['host'];assert o['key']in d['orientation_keys']and sorted(o['sigma'])==list(range(83))
    assert list(map(len,o['plaintext']))==L and all(0<=a<27 for row in o['plaintext']for a in row)
    assert replay(d,o['key'],o['sigma'],o['plaintext'])==spec['ct']
    binary=G/'cr1235_transport_replay'
    if not binary.exists():subprocess.run(['clang++','-O2','-std=c++17','scripts/cr1235_transport_replay.cpp','-o',str(binary)],check=True)
    lines=[str(d['index'])+' 9',' '.join(map(str,o['sigma']))]
    for b,row in enumerate(o['plaintext']):
        lines.extend([str(len(row)),' '.join(map(str,row))])
        for t in range(len(row)):lines.append(' '.join(map(str,atlas_for(d,o['key'],b,t))))
    data='\n'.join(lines)+'\n';p=base/'independent_input.txt';p.write_text(data)
    cp=subprocess.run([str(binary)],input=data,text=True,capture_output=True,check=True)
    ct=[list(map(int,line.split()))for line in cp.stdout.splitlines()];assert ct==spec['ct']
    return dict(independent_physical_reencryption=True,characters=1027,cpp=pin(ROOT/'scripts/cr1235_transport_replay.cpp'))

def main():
    setup();assert int(os.environ.get('LONGJOB_WORKERS','1'))in(1,2)
    synthetic='--synthetic'in sys.argv
    signal.signal(signal.SIGTERM,stopping);signal.signal(signal.SIGINT,stopping)
    if synthetic:
        f=read(G/'inputs/transport_rehearsal_plan.json');base=G/'transport_rehearsal';out=base/'state';jobs=f['calls']
    else:
        assert ROOT.name=='NoitaEyePuzzle-longjob-transport_recap_job_1235','ONLY_FROZEN_ACCEPTED_JOB_READS_INPUTS'
        f=read(R/'FREEZE_TRANSPORT1235.json');proof=read(R/'TRANSPORT_PUSH1235.json')
        assert proof['freeze']==pin(R/'FREEZE_TRANSPORT1235.json')and proof['pushed_before_request']
        for e in f['pins']:assert pin(ROOT/e['path'])==e,('FROZEN_DRIFT',e['path'])
        assert pin(ROOT/f['gate']['path'])==f['gate']
        assert read(ROOT/f['gate']['path'])['status']=='PASS'
        base=G/'transport_jobrun';out=ROOT/'results/transport_recap_job_1235/generated';jobs=[]
        for j in f['calls']:
            p=j['source'];raw=Path(p['path']).read_bytes();assert sha(raw)==p['sha256']and len(raw)==p['bytes'],('INPUT_DRIFT',p['path'])
            x=json.loads(raw);ct=x[j['ciphertext_field']];assert list(map(len,ct))==L
            jobs.append({k:v for k,v in j.items()if k not in('source','ciphertext_field')}|dict(spec=dict(host=f['host'],ct=ct)))
    base.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    sf=out/'CHECKPOINT.json';state=read(sf)if sf.exists()else dict(started_utc=utc(),rows={},attempts={})
    end=dt.datetime.fromisoformat(state['started_utc'])+dt.timedelta(hours=31.5)
    def report(phase,current=None):return dict(utc=utc(),phase=phase,completed=len(state['rows']),planned=len(jobs),remaining=len(jobs)-len(state['rows']),current=current,statuses=dict(collections.Counter(r['status']for r in state['rows'].values())),best_results=[dict(id=id,kind=r['kind'],readability=r.get('A27_v3'),exact_reencryption=r.get('independent_physical_reencryption'))for id,r in state['rows'].items()if r['status']=='SAT'],caps_are_UNKNOWN=True,workers=1,copy_free=True)
    def save(phase,current=None):write(sf,state);write(out/'PROGRESS.json',report(phase,current))
    child=None
    try:
        save('RUNNING')
        for j in jobs:
            id=j['id'];cap=j['cap_seconds']
            if id in state['rows']:continue
            if STOP:break
            assert(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+30))<end
            while shutil.disk_usage(ROOT).free<5*1024**3 and not STOP:save('PAUSED_DISK',id);time.sleep(30)
            if STOP:break
            n=state['attempts'].get(id,0);o=None
            if n:
                op=base/f'outputs/{id}_a{n-1}.json';rp=base/f'logs/{id}_a{n-1}.resource.json'
                if op.exists()and rp.exists()and read(rp).get('returncode')==0:
                    o=read(op);rec=read(rp)
            if o is None:
                state['attempts'][id]=n+1;save('RUNNING',id)
                ip=base/f'inputs/{id}_a{n}.json';op=base/f'outputs/{id}_a{n}.json';rp=base/f'logs/{id}_a{n}.resource.json';lp=base/f'logs/{id}_a{n}.log'
                write(ip,j['spec']);op.parent.mkdir(parents=True,exist_ok=True);lp.parent.mkdir(parents=True,exist_ok=True)
                beg=time.monotonic();last=beg;log=lp.open('w');reason='EXIT'
                child=subprocess.Popen([PY,'-B','scripts/cr1235_transport_solver.py',str(ip),str(op),str(cap)],stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy())
                while child.poll()is None:
                    if STOP:reason='OWN_STOP';child.terminate();break
                    if time.monotonic()-beg>cap+15:reason='CAPPED';child.terminate();break
                    if time.monotonic()-last>=60:
                        save('RUNNING',id);last=time.monotonic()
                        if shutil.disk_usage(ROOT).free<3*1024**3:reason='DISK';child.terminate();break
                    time.sleep(1)
                try:rc=child.wait(timeout=10)
                except subprocess.TimeoutExpired:child.kill();rc=child.wait()
                log.close();child=None;rec=dict(returncode=rc,reason=reason,seconds=time.monotonic()-beg,reaped=True)
                write(rp,rec)
                if STOP:break
                if reason=='DISK':save('PAUSED_DISK',id);return 75
                if rc==0 and op.exists():o=read(op)
                elif reason=='CAPPED':o=dict(status='CAPPED',seconds=rec['seconds']);write(op,o)
                else:raise RuntimeError(dict(id=id,resource=rec,log=pin(lp)))
            row=dict(id=id,kind=j['kind'],status=o['status'],seconds=o.get('seconds'),cap_seconds=cap,output=pin(op),resource=pin(rp))
            if o['status']=='SAT':
                row.update(independent(j['spec'],o,base))
                from cr1235_readability import score
                row['A27_v3']=score(o['plaintext']);row['candidate']=j['kind']=='real'and bool(row['A27_v3']['accepted_v3'])
            state['rows'][id]=row;save('RUNNING');print(json.dumps(dict(event='completed',id=id,status=row['status'])),flush=True)
        if STOP:return 143
        phase='FINISHED'if len(state['rows'])==len(jobs)else'TIME_LIMIT';save(phase);write(out/'RESULT.json',report(phase));return 0
    except Exception as e:
        write(out/'RESULT.json',report('FAILED')|dict(error=repr(e)));raise
    finally:
        if child is not None and child.poll()is None:child.kill();child.wait()
        if STOP:save('STOPPED')

if __name__=='__main__':
    if '--verify-frozen-inputs'in sys.argv:verify_frozen_input_hashes()
    else:sys.exit(main())
