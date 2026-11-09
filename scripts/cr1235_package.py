"""Build concrete frozen long-job packages; request only the task-selected one."""
from cr1235_common import *
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-cribmenu_job_1220')
DONOR=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')

def request(name,script,hours,purpose):
    return dict(name=name,step=1235,command=[PY,'-B','scripts/'+script,'--resume'],max_hours=hours,workers=1,purpose=purpose)

def codepins():
    pp=[p for p in sorted((ROOT/'scripts').glob('cr1235_*.py'))if p.name not in('cr1235_package.py','cr1235_report.py')]
    pp+=[ROOT/'generated/cd1186/cd1186_solver',ROOT/'scripts/fs1076_readability.py',ROOT/'scripts/m74g_1014_v3.py',ROOT/'scripts/sd1151_common.py',ROOT/'scripts/m101_1175_models.py',ROOT/'scripts/m97_1149_models.py',ROOT/'scripts/m101_1175_decoder.py',ROOT/'scripts/cf1232_job.py',ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json',ROOT/'results/free_select_1076_20261105/SCORER1076.json',ROOT/'results/marathon84_1073_20261105/SCORER1073.json',ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md',ROOT/'scripts/cr1235_transport_replay.cpp']
    return [pin(p)for p in pp]

def transport_draft():
    setup();clock('stage4_transport_draft')
    p=ROOT/'results/contgate_1226_20261109';name='SWAP_REGISTER83__V_FREE_TRANSPORT1';old=read(p/f'FREEZE1226_{name}.json');gate=read(ROOT/old['gate']['path'])
    assert pin(ROOT/old['gate']['path'])==old['gate']and gate['status']=='PASS'and gate['successes']==4
    assert all(r['status']=='UNSAT'for r in gate['nulls'])
    assert all(r['correct']==1027 and r['full_reencryption']for r in gate['plants'])
    for k in('model','root','solver','independent'):assert pin(ROOT/old[k]['path'])==old[k]
    # Compare every copied scientific function/constant, allowing import names only.
    maps=[('cg1226_models.py','cr1235_transport_models.py'),('cg1226_transport.py','cr1235_transport.py'),('cg1226_transport_root.py','cr1235_transport_root.py'),('cg1226_transport_solver.py','cr1235_transport_solver.py')]
    for a,b in maps:
        def clean(p):return ast.dump(ast.Module(body=[n for n in ast.parse(p.read_text()).body if not isinstance(n,(ast.Import,ast.ImportFrom))],type_ignores=[]),include_attributes=False)
        assert clean(ROOT/'scripts'/a)==clean(ROOT/'scripts'/b),(a,b)
    assert (ROOT/'scripts/cr1235_transport_replay.cpp').read_bytes()==(ROOT/'scripts/cg1226_transport_replay.cpp').read_bytes()
    eye=read(p/f'EYE1226_{name}.json');assert eye['rows'][0]['status']=='CAPPED'
    seal=read(p/f'SEAL_Eye_{name}.json');calls=[dict(id='Eye_'+name,kind='real',cap_seconds=86400,source=seal['input']|dict(path=str(DONOR/seal['input']['path'])),ciphertext_field='ct')]
    q=read(p/'REQUEST_DRAFT_1226.json');assert len(q['comparison_requests'])==6
    for r in q['comparison_requests']:
        assert r['status']=='UNSUBMITTED'and r['host']==old['host']and r['freeze']==pin(p/f'FREEZE1226_{name}.json')
        source=r['source']|dict(path=str(DONOR/r['source']['path']))
        calls.append(dict(id=r['tag'],kind='parent'if'parent'in r['tag']else'contrast',cap_seconds=r['cap_seconds'],source=source,ciphertext_field=r['ciphertext_field']))
    availability=[]
    for j in calls:
        s=j['source'];path=Path(s['path']);exists=path.exists();size=path.stat().st_size if exists else None
        availability.append(dict(id=j['id'],path=str(path),exists=exists,expected_bytes=s['bytes'],actual_bytes=size,size_matches=size==s['bytes'],executor_payload_read=False))
    f=dict(utc=utc(),status='DRAFT_READY_FOR_SYNTHETIC_LIFECYCLE_TEST',host=old['host'],gate=old['gate'],previous_freeze=pin(p/f'FREEZE1226_{name}.json'),previous_capped_Eye_receipt=pin(p/f'EYE1226_{name}.json'),calls=calls,pins=codepins(),input_availability=availability,gate_hash_verified=True,copied_scientific_ASTs_identical=True,input_guard='Hash-only preflight of the pushed frozen program verifies exactSHA256/bytes before a selected transport request. It does not parse a packet or fit a puzzle key. Only accepted jobcopy parses source packets read-only from lane2 and exports host+ct, after repeating every hash check. Any mismatch aborts before fitting.',rules='Authorized24hcompletion of copy-freeEyecall plus only6unstarted comparisons at their frozen3600s caps; no retry ofparent0/1; same literal decoder/fair16orientation schedule. AnySAT legal physical1027cellreencryption and unchangedA27v3. CapsUNKNOWN. This call is not settled by the copy-dependentS3literal-copy root.',max_hours=32,workers=1,total_solver_hours=sum(j['cap_seconds']for j in calls)/3600)
    dump('FREEZE_TRANSPORT1235',f)
    req=request('transport_recap_job_1235','cr1235_transport_job.py',32,'Complete the gated1226copy-free SWAP_REGISTER83 V_FREE_TRANSPORT1 Eye call at24hours and six frozen unstarted comparisons; exact physical replay, unchangedA27v3, capsUNKNOWN.')
    tested=(R/'TRANSPORT_RESUME_TEST1235.json').exists()
    draft=dict(status='READY_UNSUBMITTED'if tested else'UNSUBMITTED_DRAFT',request=req,freeze=pin(R/'FREEZE_TRANSPORT1235.json'),input_availability=availability,kill_resume_test_pending=not tested,lifecycle_test=pin(R/'TRANSPORT_RESUME_TEST1235.json')if tested else None)
    draft['preflight_required_before_request']=True
    draft['preflight_command']=[PY,'-B','scripts/cr1235_transport_job.py','--verify-frozen-inputs']
    dump('REQUEST_DRAFT_TRANSPORT1235',draft)
    if tested:dump('REQUEST_DRAFT_1235',draft)
    checkpoint('stage4 transport alternative frozen metadata and hashguarded draft')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();dump('TRANSPORT_PUSH1235',dict(utc=utc(),commit=commit,freeze=pin(R/'FREEZE_TRANSPORT1235.json'),pushed_before_request=True))
    checkpoint('stage4 transport offline pushedfreeze proof')

def recap_freeze():
    setup();clock('stage4_recap_freeze');power=read(R/'CAPLADDER1235.json');assert power['status']=='POWERED_RECAP'
    col=read(R/'JOBCOLLECT1235.json');assert col['status']=='COLLECTED'and not col['verified_real_SAT']
    assert read(R/'RESUME_TEST1235.json')['status']=='PASS'
    original=JOB/'results/cribmenu_job_1220/generated/CHECKPOINT.json';assert pin(original)==col['checkpoint_pin']
    raw=original.read_bytes();bp=G/'inputs/previous_checkpoint.json';bp.write_bytes(raw)
    calls=read(G/'inputs/recap_calls.json');assert pin(G/'inputs/recap_calls.json')==col['recap_calls']
    cap=power['job_cap_seconds'];charge=cap+6;setup_seconds=1800;n=min(len(calls),int((43.5*3600-setup_seconds)//charge));kept=calls[:n];cut=calls[n:]
    cp=G/'inputs/frozen_recap_calls.json';write(cp,kept)
    eye=JOB/'generated/cj1220/jobrun/eye_packet.json';parents=JOB/'generated/cj1220/jobrun/parents.json'
    eye_pin=pin(eye);assert eye_pin['sha256']==read(ROOT/'results/cribjob2_1220_20261109/FREEZE_JOB1220.json')['packet_sha256']
    f=dict(utc=utc(),status='FREEZE_JOB1235',calls=pin(cp),call_list=[dict(id=j['id'],kind=j['kind'],index=j['index'],parent=j.get('parent'),SHA256=sha(json.dumps(j,sort_keys=True,separators=(',',':')).encode()))for j in kept],cut=[dict(id=j['id'],kind=j['kind'],index=j['index'])for j in cut],cap_seconds=cap,workers=1,internal_hours=43.5,max_hours=44,call_charge_seconds=charge,setup_seconds=setup_seconds,charged_solver_and_guard_hours=(len(kept)*charge+setup_seconds)/3600,baseline=pin(bp),eye_output=eye_pin,parents_output=pin(parents),collection=pin(R/'JOBCOLLECT1235.json'),power=pin(R/'CAPLADDER1235.json'),resume_test=pin(R/'RESUME_TEST1235.json'),A27_v3_SHA=RULE,pins=codepins(),rules='Only originalCAPPEDcalls execute in frozen rank order realthenpaireddecoy, thencappedparents. Decided pair companions carry unchanged from originalcheckpoint without another solver call. CombinedMENU_EXCESS uses complete equal prefixes, caps/unrun stop prefix. AllSAT legal independentphysical1027cellreencryption and unchangedA27v3; capsUNKNOWN. No model/setting changes beyond poweredcap. Every durable finished call includingCAPPED skipped onrestart. Checkpoint/PROGRESS each60s and percall; RESULT atfinish; no network/Git.',input_authorization='Only finished1220jobemitted Eye/cache andparents output artifacts; executor did no Eye fit; acceptednewjob only.')
    dump('FREEZE_JOB1235',f);checkpoint('stage4 FREEZE_JOB1235 before request')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();dump('FREEZE_PUSH1235',dict(utc=utc(),commit=commit,freeze=pin(R/'FREEZE_JOB1235.json'),pushed_before_request=True))
    checkpoint('stage4 offline pushedrecapfreeze proof')

def queue(submit=False):
    setup();clock('stage4_jobqueue')
    previous=read(R/'JOBQUEUE1235.json')if(R/'JOBQUEUE1235.json').exists()else{}
    if submit and previous.get('submitted'):
        print('Already submitted this step; preserved existing request receipt.',flush=True);return
    col=read(R/'JOBCOLLECT1235.json')if(R/'JOBCOLLECT1235.json').exists()else{}
    power=read(R/'CAPLADDER1235.json')if(R/'CAPLADDER1235.json').exists()else{}
    a=col.get('status')=='COLLECTED'and power.get('status')=='POWERED_RECAP'and(R/'FREEZE_JOB1235.json').exists()
    hashes=read(R/'TRANSPORT_INPUT_HASHES1235.json')if(R/'TRANSPORT_INPUT_HASHES1235.json').exists()else{}
    b=(R/'FREEZE_TRANSPORT1235.json').exists()and(R/'TRANSPORT_RESUME_TEST1235.json').exists()and hashes.get('status')=='PASS'and hashes.get('freeze')==pin(R/'FREEZE_TRANSPORT1235.json')
    choice='recap'if a else'transport'if b and col.get('status')=='COLLECTED'else'none'
    if choice=='recap':
        f=read(R/'FREEZE_JOB1235.json');req=request('cribrecap_job_1235','cr1235_job.py',44,'Powered longercap completion of all frozen1220capped real/paireddecoy/parent opening puzzle calls; exact physical replay and unchangedA27v3, completeequalprefix MENU_EXCESS, capsUNKNOWN.');calls=len(f['call_list'])
    elif choice=='transport':
        f=read(R/'FREEZE_TRANSPORT1235.json');assert all(r['size_matches']for r in f['input_availability']);req=read(R/'REQUEST_DRAFT_TRANSPORT1235.json')['request'];calls=len(f['calls'])
    else:req=None;calls=0
    q=dict(utc=utc(),status='READY'if req else'NO_SUBMISSION',choice=choice,request=req,calls=calls,reasons=dict(recap='Eligible'if a else'NeedsPOWERED_RECAP, finished1220collection and lifecycle test',transport='Gated4/4exact and4/4nullUNSAT; copieddecoderunchanged; inputhashguardbeforefitting; lifecycle verified'if b else'Ready synthetic-tested alternative; source hash-only preflight deferred until selection'if(R/'TRANSPORT_RESUME_TEST1235.json').exists()else'Draft/lifecycle unavailable'),collection_status=col.get('status'),powered_status=power.get('status'),submitted=False)
    dump('JOBQUEUE1235',q);checkpoint('stage4 jobqueue concrete selected request')
    if submit and req:
        status=job_status('stage4_before_request')
        dest=ROOT/'results/longjob/generated/REQUEST.json';assert not dest.exists(),'EXISTING_REQUEST_DO_NOT_OVERWRITE'
        write(dest,req);q.update(status='REQUESTED',submitted=True,runner_before_request=status,request_path=str(dest.relative_to(ROOT)),request_pin=pin(dest));dump('JOBQUEUE1235',q);checkpoint('stage4 selected longjob request submitted')

def recap_draft():
    setup();clock('stage5_unsubmitted_recap_draft')
    col=read(R/'JOBCOLLECT1235.json');power=read(R/'CAPLADDER1235.json')
    assert col['status']=='COLLECTED'and read(R/'RESUME_TEST1235.json')['status']=='PASS'
    calls=read(G/'inputs/recap_calls.json');cap=power.get('job_cap_seconds') or 1800
    n=min(len(calls),int((43.5*3600-1800)//(cap+6)))
    req=request('cribrecap_job_1235','cr1235_job.py',44,'Longer-cap completion of frozen1220capped opening puzzle calls ONLY after a separately eligible POWERED_RECAP freeze; complete paired prefix comparison, exact physical replay, capsUNKNOWN.')
    draft=dict(utc=utc(),status='BLOCKED_BY_FROZEN_POWER_RULE'if power['status']!='POWERED_RECAP'else'UNSUBMITTED_DRAFT',request=req,calls=pin(G/'inputs/recap_calls.json'),call_list=[dict(id=j['id'],kind=j['kind'],index=j['index'],SHA256=sha(json.dumps(j,sort_keys=True,separators=(',',':')).encode()))for j in calls[:n]],cut=[j['id']for j in calls[n:]],provisional_cap_seconds=cap,total_charged_hours=(n*(cap+6)+1800)/3600,lifecycle_test=pin(R/'RESUME_TEST1235.json'),power_receipt=pin(R/'CAPLADDER1235.json'),reason='Stage4(a)requiresPOWERED_RECAP. Frozen empirical rule was not met; a tested program cannot substitute for that rule. New direction and fresh pre-frozen adequate calibration required before any actual recap request. No extra Eye call authorized by this draft.',ready_code_and_lifecycle=True,scientifically_eligible=power['status']=='POWERED_RECAP')
    dump('REQUEST_DRAFT_RECAP1235',draft);dump('REQUEST_DRAFT_1235',draft);checkpoint('stage5 killresume tested unsubmittedrecap draft with explicit power blocker')

if __name__=='__main__':
    if sys.argv[1]=='transport':transport_draft()
    elif sys.argv[1]=='recap':recap_freeze()
    elif sys.argv[1]=='queue':queue('--submit'in sys.argv)
    elif sys.argv[1]=='recap-draft':recap_draft()
