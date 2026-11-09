"""Collect finished recap and hand the slot to the unchanged transport draft."""
from cb1236_common import *
defs(ROOT/'scripts/cf1232_job.py',{'summary','replay'},globals())
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-cribrecap_job_1235')
OUT=JOB/'results/cribrecap_job_1235/generated'
OLD=ROOT/'results/cribrecap_1235_20261109'

def watch():
    clock('runner_watch');s=job_status('1235_watch')
    # The runner-owned status log is outside the running job directory.
    raw=(Path.home()/'eyeloop/longjob/job.log').read_text();calls=[]
    for line in raw.splitlines():
        try:
            x=json.loads(line)
            if x.get('event')=='completed':calls.append(x)
        except ValueError:pass
    last=calls[-10:];mean=sum(x.get('wall_seconds',0)for x in last)/max(1,len(last));remaining=max(0,39-len(calls))
    x=dict(utc=utc(),runner=s,completed_from_runner_log=len(calls),last_calls=last,last10_mean_seconds=mean,remaining=remaining,estimated_finish_if_recent_rate_continues=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=remaining*mean)).isoformat(),estimate_scope='Recent own1235runner calls only, not cap-times-count; estimate is conditional and not a job verdict.',job_directory_reads=0)
    dump('JOBWATCH1236',x);return s

def collect():
    setup();clock('stage1_collect');s=watch();assert ' running,'not in s and ' starting,'not in s,'JOB_STILL_RUNNING'
    result=read(OUT/'RESULT.json');state=read(OUT/'CHECKPOINT.json');assert result['phase']=='FINISHED'and result['completed']==39
    f=read(OLD/'FREEZE_JOB1235.json');base=read(ROOT/f['baseline']['path']);assert pin(ROOT/f['baseline']['path'])==f['baseline']
    assert state['baseline']==base['rows'];expected={x['id']for x in f['call_list']};assert set(state['rows'])==expected
    rows=dict(state['baseline']);rows.update(state['rows']);ss=summary(rows);assert ss==result['combined_original_menu']and len(rows)==1146
    old=read(ROOT/'results/cribjob2_1220_20261109/FREEZE_JOB1220.json');bank=read(ROOT/old['ranked_real']['path']);decoy=read(ROOT/old['ranked_decoy']['path'])
    for label in ('ranked_real','ranked_decoy'):assert pin(ROOT/old[label]['path'])==old[label]
    sats=[];eye=None;parents=None
    for id,r in rows.items():
        if r['status']!='SAT':continue
        # Original outputs remain in the finished1220copy; recap outputs in1235.
        donor=JOB if id in state['rows'] else Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-cribmenu_job_1220')
        op=donor/r['output']['path'];actual=pin(op);assert actual['sha256']==r['output']['sha256']and actual['bytes']==r['output']['bytes'];o=read(op);assert o['status']=='SAT'
        if r['kind']in('real','decoy'):
            if eye is None:
                ep=Path(f['eye_output']['path']);assert pin(ep)==f['eye_output'];z=read(ep);eye=z.get('ct',z.get('ciphertext'))
            ct=eye
        else:
            if parents is None:
                pp=Path(f['parents_output']['path']);assert pin(pp)==f['parents_output'];parents=read(pp)
            ct=parents[r['parent']]['ct']
        assert replay(o)==ct
        opening=(decoy if r['kind']=='decoy'else bank)[r['index']]['letters'];assert all(q[:12]==[ABC.index(c)for c in t]for q,t in zip(o['plaintext'],opening))
        from cb1236_readability import score
        sf=score(o['plaintext']);v=dict(id=id,kind=r['kind'],output=actual,independent_physical_reencryption=True,characters=1027,A27_v3=sf,readable=bool(sf['accepted_v3']));sats.append(v)
        if r['kind']=='real'and v['readable']:
            dump('ALERT1236',v|dict(plaintext=o['plaintext'],key=o['key'],tau=o['tau'],sigma=o['sigma']));raise RuntimeError('TIER2_READABLE_REAL_STOP')
    pairs=[];ex=[];caps=[]
    for i in range(317):
        a=rows[f'real_{i}'];b=rows[f'decoy_{i}'];qual=a['status']=='UNSAT'and b['status']in('SAT','UNSAT');pairs.append(dict(index=i,real=a['status'],decoy=b['status'],excluded=qual))
        if qual:ex.append(dict(rank=i,entry_id=bank[i]['id'],real=a['status'],decoy=b['status']))
    caps=[dict(id=id,kind=r['kind'],index=r['index'],parent=r.get('parent'))for id,r in rows.items()if r['status']=='CAPPED']
    matched={k:dict(collections.Counter(r['status']for r in rows.values()if r['kind']==k and r['index']<64))for k in('real','decoy','parent')}
    dump('EXCLUSIONS1236_BANK1193',dict(utc=utc(),count=len(ex),entries=ex,pairs=pairs,scope='FrozenBANK1193 M1-6C12 literal openings only; UNSATreal and decidedpaireddecoy; capsUNKNOWN.'))
    dump('JOBCOLLECT1236',dict(utc=utc(),status='COLLECTED',runner=s,result=pin(OUT/'RESULT.json'),checkpoint=pin(OUT/'CHECKPOINT.json'),summary=ss,SAT_verifications=sats,all_SAT_verified=True,remaining_caps=caps,matched_first64=matched,exclusions=len(ex),no_readable_Eye=not any(x['kind']=='real'and x['readable']for x in sats),solver_calls=0))
    checkpoint('stage1 finalBANK1193 collection allSAT replay and completeprefix')

def submit():
    setup();clock('stage2_preflight');assert read(R/'JOBCOLLECT1236.json')['status']=='COLLECTED';s=job_status('stage2_before_submission');assert ' running,'not in s and ' starting,'not in s
    d=read(OLD/'REQUEST_DRAFT_1235.json');f=read(ROOT/d['freeze']['path']);assert pin(ROOT/d['freeze']['path'])==d['freeze'];assert d['status']=='READY_UNSUBMITTED'and not d['kill_resume_test_pending']
    lifecycle=ROOT/d['lifecycle_test']['path'];assert pin(lifecycle)==d['lifecycle_test'];assert read(lifecycle)['status']=='PASS'and read(lifecycle)['no_finished_work_repeated']
    assert read(OLD/'TRANSPORT_PUSH1235.json')['freeze']==d['freeze']
    for e in f['pins']:assert pin(ROOT/e['path'])==e,('CODE_DRIFT',e['path'])
    assert pin(ROOT/f['gate']['path'])==f['gate']and read(ROOT/f['gate']['path'])['status']=='PASS'
    checks=[]
    for j in f['calls']:
        e=j['source'];a=pin(Path(e['path']));assert a==e,('INPUT_HASH_MISMATCH',j['id']);checks.append(dict(id=j['id'],source=a,matched=True))
    assert len(checks)==7
    dump('TRANSPORT_HASHES1236',dict(utc=utc(),status='PASS',checks=checks,packet_parses=0,puzzle_fits=0,lifecycle=pin(lifecycle),freeze=d['freeze'],request_unchanged=True))
    checkpoint('stage2 unchangedtransport all7hashes lifecycle verified before request')
    dest=ROOT/'results/longjob/generated/REQUEST.json';assert not dest.exists(),'EXISTING_REQUEST'
    write(dest,d['request']);dump('JOB_STATUS1236',dict(utc=utc(),status='REQUESTED',submitted=True,accepted=False,request=d['request'],request_pin=pin(dest),hash_preflight=pin(R/'TRANSPORT_HASHES1236.json'),runner_before=s))
    checkpoint('stage2 unchangedtransport longjob request written')

def acceptance():
    clock('stage2_acceptance');p=R/'JOB_STATUS1236.json'
    if not p.exists():return
    x=read(p);s=job_status('stage2_acceptance');m=read(Path.home()/'eyeloop/longjob/current.json')
    if m.get('name')==x['request']['name']:
        x.update(accepted=True,runner=s,runner_current=m,status='ACCEPTED_'+('RUNNING'if' running,'in s else'OBSERVED'),last_checked_utc=utc());dump('JOB_STATUS1236',x)
        checkpoint('stage2 acceptedtransport job status')

if __name__=='__main__':
    {'watch':watch,'collect':collect,'submit':submit,'acceptance':acceptance}[sys.argv[1]]()
