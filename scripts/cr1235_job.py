"""Resumable frozen longer-cap opening puzzle job. No network or Git."""
from cr1235_common import *
from cr1235_runtime import Native,fullcrib
from cr1235_model import config,check
from cr1235_collect import summary,replay
import signal

STOP=False
def stopping(signum,frame):
    global STOP
    STOP=True

def report(state,jobs,phase,current=None):
    combined=dict(state.get('baseline',{}));combined.update(state['rows'])
    ss=summary(combined)
    return dict(phase=phase,utc=utc(),started_utc=state['started_utc'],completed=len(state['rows']),planned=len(jobs),remaining=len(jobs)-len(state['rows']),current=current,statuses=dict(collections.Counter(r['status']for r in state['rows'].values())),by_kind={k:dict(collections.Counter(r['status']for r in state['rows'].values()if r['kind']==k))for k in('real','decoy','parent','synthetic')},combined_original_menu=ss,candidate_ids=[k for k,v in state['rows'].items()if v.get('candidate')],best_results=[dict(id=k,A27_v3=v.get('A27_v3'),exact_reencryption=v.get('exact_reencryption'))for k,v in state['rows'].items()if v.get('candidate')],workers=1,caps_are_UNKNOWN=True,free_bytes=shutil.disk_usage(ROOT).free)

def main():
    setup();assert int(os.environ.get('LONGJOB_WORKERS','1'))in(1,2)
    synthetic='--synthetic'in sys.argv
    signal.signal(signal.SIGTERM,stopping);signal.signal(signal.SIGINT,stopping)
    if synthetic:
        f=read(G/'inputs/rehearsal_plan.json');jobs=f['calls'];base=G/'rehearsal';out=base/'state';baseline={}
    else:
        assert ROOT.name=='NoitaEyePuzzle-longjob-cribrecap_job_1235','ONLY_ACCEPTED_FROZEN_JOB_CAN_READ_INPUT'
        f=read(R/'FREEZE_JOB1235.json');proof=read(R/'FREEZE_PUSH1235.json')
        assert proof['freeze']==pin(R/'FREEZE_JOB1235.json')and proof['pushed_before_request']
        for p in f['pins']:assert pin(ROOT/p['path'])==p,('FROZEN_DRIFT',p['path'])
        assert pin(R/'CAPLADDER1235.json')==f['power']
        assert read(R/'CAPLADDER1235.json')['status']=='POWERED_RECAP'
        jobs=read(ROOT/f['calls']['path']);assert pin(ROOT/f['calls']['path'])==f['calls']
        assert pin(ROOT/f['baseline']['path'])==f['baseline']
        baseline=read(ROOT/f['baseline']['path'])['rows'];base=G/'jobrun';out=ROOT/'results/cribrecap_job_1235/generated'
        while shutil.disk_usage(ROOT).free<5*1024**3 and not STOP:
            write(out/'PROGRESS.json',dict(phase='PAUSED_DISK_BEFORE_IMPORT',utc=utc(),free_bytes=shutil.disk_usage(ROOT).free));time.sleep(30)
        if STOP:return 143
        # The previous frozen job emitted these exact artifacts. The executor
        # never opens any original Eye packet for this resubmission.
        for key in('eye_output','parents_output'):
            p=f[key];raw=Path(p['path']).read_bytes();assert sha(raw)==p['sha256']and len(raw)==p['bytes']
            write(base/(key+'.json'),json.loads(raw))
        eye=read(base/'eye_output.json');eye=eye.get('ct',eye.get('ciphertext'));parents=read(base/'parents_output.json')
        jobs=[j|dict(ct=eye if j['kind']in('real','decoy')else parents[j['parent']]['ct'])for j in jobs]
    base.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    sf=out/'CHECKPOINT.json';state=read(sf)if sf.exists()else dict(started_utc=utc(),rows={},baseline=baseline,attempts={})
    assert state['baseline']==baseline
    cap=f['cap_seconds'];cfg=config(6);active=None
    end=dt.datetime.fromisoformat(state['started_utc'])+dt.timedelta(hours=f.get('internal_hours',43.5))
    def save(phase,current=None):
        write(sf,state);write(out/'PROGRESS.json',report(state,jobs,phase,current))
    def preflight(tag,outer):
        assert shutil.disk_usage(ROOT).free>=5*1024**3,'DISK_FLOOR'
        assert(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=outer))<end,'JOB_TIME_LIMIT'
    save('RUNNING')
    try:
        for j in jobs:
            id=j['id']
            if id in state['rows']:continue
            if STOP:break
            if(end-dt.datetime.now(dt.timezone.utc)).total_seconds()<cap+10:break
            while shutil.disk_usage(ROOT).free<5*1024**3 and not STOP:save('PAUSED_DISK',id);time.sleep(30)
            if STOP:break
            n=state['attempts'].get(id,0);o=None
            if n:
                op=base/f'outputs/{id}_a{n-1}.json';rp=base/f'logs/{id}_a{n-1}.resource.json'
                if op.exists()and rp.exists():
                    rr=read(rp)
                    if rr['reason']=='EXIT'and rr['returncode']==0:o=read(op)|dict(output=pin(op),resource=pin(rp),wall_seconds=rr['seconds'])
            if o is None:
                state['attempts'][id]=n+1;save('RUNNING',id)
                spec=dict(config=cfg,ct=j['ct'],crib=fullcrib(j['letters']))
                if synthetic and j.get('supplied'):spec.update(supplied=j['supplied'],tau=j['tau'],sigma=j['sigma'])
                active=Native(spec,cap,f'{id}_a{n}',folder=base,preflight=preflight);last=time.monotonic()
                while not active.poll():
                    if STOP:break
                    if time.monotonic()-last>=60:save('RUNNING',id);last=time.monotonic()
                    if shutil.disk_usage(ROOT).free<5*1024**3:active.stop();active=None;break
                    time.sleep(.5)
                if STOP:
                    if active:active.stop();active=None
                    break
                if active is None:save('PAUSED_DISK',id);return 75
                assert active.resource['reason']in('EXIT','TIME'),active.resource
                o=active.output;active=None
            check(o,cfg,j['ct'])
            row={k:v for k,v in j.items()if k not in('ct','letters','supplied','tau','sigma')};row.update(status=o['status'],solver_seconds=o.get('seconds'),wall_seconds=o['wall_seconds'],output=o.get('output'),resource=o.get('resource'))
            if o['status']=='SAT':
                assert replay(o)==j['ct']
                assert all(row[:12]==[ABC.index(c)for c in text]for row,text in zip(o['plaintext'],j['letters']))
                from cr1235_readability import score
                row.update(exact_reencryption=True,A27_v3=score(o['plaintext']))
                row['candidate']=j['kind']=='real'and bool(row['A27_v3']['accepted_v3'])
            state['rows'][id]=row;save('RUNNING');print(json.dumps(dict(event='completed',id=id,status=row['status'],wall_seconds=row['wall_seconds'])),flush=True)
        if STOP:return 143
        phase='FINISHED'if len(state['rows'])==len(jobs)else'TIME_LIMIT';write(out/'RESULT.json',report(state,jobs,phase));save(phase);return 0
    except Exception as e:
        write(out/'RESULT.json',report(state,jobs,'FAILED')|dict(error=repr(e)));raise
    finally:
        if active is not None:active.stop()
        save('STOPPED'if STOP else read(out/'PROGRESS.json')['phase'])

if __name__=='__main__':sys.exit(main())
