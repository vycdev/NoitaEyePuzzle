"""Seeded uniform tail sample, frozen before calls; original1059 Runner unchanged."""
from tp1078_common import *
import importlib, signal
SEED=1078000001
def runner_module():
    m=importlib.import_module('m69r1059_tail_runner');environment()
    pins=read(R/'PINS1078.json');assert pins['groups']['tail']['status']=='PASS'
    h=next(z['sha256']for z in pins['checks']if z['path']=='scripts/m69r1059_tail_runner.py')
    assert sha(ROOT/'scripts/m69r1059_tail_runner.py')==h
    return m
def freeze():
    clock('stage1_freeze_before');assert (R/'RESERVATIONS1078.json').exists()
    m=runner_module();m.preflight();rng=random.Random(SEED)
    ranks=rng.sample(range(1003,486721),2000);wanted=set(ranks);d2ranks=set(rng.sample(range(1,48573),200));picked={};d2=[]
    manifest=read(TAIL/'generated/tail_package/SHARDS.json')
    for z in manifest['shards']:
        p=ROOT/z['path'];assert sha(p)==z['sha256']
        for e in read(p):
            if e['kind']in ['real','D1']and e['rank']in wanted:picked[e['kind'],e['rank']]=e
            elif e['kind']=='D2'and e['rank']in d2ranks:d2.append(e)
    entries=[picked[k,r]for r in ranks for k in ['real','D1']]+sorted(d2,key=lambda e:e['rank'])
    assert collections.Counter(e['kind']for e in entries)==dict(real=2000,D1=2000,D2=200)
    packets=read(TAIL/'generated/tail_package/PACKETS.json');jobs=[]
    def job(e,phase):
        return dict(name=f'{phase}_{e["kind"]}_{e["rank"]:06d}',A=27,kind=e['kind']if phase=='parent'else'null',source_kind=e['kind'],phase=phase,rank=e['rank'],entry_id=e['id'],arm='A4_A27_R0',raw_input=m.packet(27,packets[phase]['ciphertext'],[[ABC.index(c)for c in b]for b in e['prefixes']]))
    # Four historical planted controls, selected by source order and completed
    # exact status, never by duration. This is1059's canonical replay method,
    # expanded to four distinct packets, and supplies no fresh recovery credit.
    hist=ROOT/'results/marathon72_1002_20261104';meta=read(hist/'GENERATED_MANIFEST1002.json');full=ROOT/meta['full_manifest'];assert sha(full)==meta['sha256'];inv={r['path']:r for r in read(full)['files']}
    calls=[json.loads(s)for s in(hist/'generated/calls1002.jsonl').read_text().splitlines()]
    controls=[r for r in calls if r['name'].startswith(('POWER_A27','GATE_A27'))and r['hits']and r['exhaustive']][:4];assert len(controls)==4
    truth=[]
    for i,c in enumerate(controls):
        ip=hist/'generated/inputs'/(c['name']+'.in');op=hist/'generated/outputs'/(c['name']+'.jsonl')
        for p in [ip,op]:assert sha(p)==inv[str(p.relative_to(ROOT))]['sha256']
        raw=ip.read_text();m.validate_packet(raw,27)
        jobs.append(dict(name=f'control_{i}',A=27,kind='synthetic_control',source_kind='synthetic_control',phase='control',rank=i,arm='A4_A27_R0',raw_input=raw,reference_output_path=str(op.relative_to(ROOT)),reference_output_sha256=sha(op)))
        truth.append(dict(index=i,source_name=c['name'],input=pin(ip),reference_output=pin(op)))
    power=[job(picked[k,r],'parent')for r in ranks[:50]for k in ['real','D1']]+jobs;rng.shuffle(power)
    nulljobs=[job(e,phase)for phase in ['null0','null1','null2','null3']for e in entries];rng.shuffle(nulljobs)
    rest=[job(e,'parent')for e in entries if not(e['kind']in ['real','D1']and e['rank']in set(ranks[:50]))];rng.shuffle(rest)
    jobs=power+nulljobs+rest;assert len(jobs)==21004 and len({j['name']for j in jobs})==21004
    # Opaque numerical job labels hide class and plant placement from the engine.
    for i,j in enumerate(jobs):j['logical_name']=j['name'];j['name']=f'p1078_{i:05d}'
    path=G/'PLAN1078.json';assert not path.exists();write(path,jobs);write(G/'ENTRIES1078.json',entries);write(G/'CONTROL_REFERENCES1078.json',truth)
    write(R/'SHARD1078.json',dict(status='FROZEN_BEFORE_CALLS',seed=SEED,uniform_without_replacement=True,rank_domain=[1003,486720],real=2000,D1=2000,D2=200,parent_nulls=4,calls=21004,power_calls=104,plan=pin(path),entries=pin(G/'ENTRIES1078.json'),control_references=pin(G/'CONTROL_REFERENCES1078.json'),control_rule='Four distinct historical completed planted packets selected in1002source order, status exhaustive with a witness; no duration used. Same canonical replay and independent physical checker asTAIL_CONTROLS1059. No fresh gate credit.',power_rule='Four controls plus first50uniformly drawn real ranks and matched50D1; all four must recover their exact historical text and reencrypt all1027characters.100Eye power calls count in the shard and never repeat.',execution_rule='Unchanged1059Runner class and native60s/1000witness/729keyword limits, one worker. Pilot supervisor supplies sampled raw packets and task-local outputs. Full null sample after power, before remaining parent calls. Null cap/emission or any Eye key stops.',hard_stop_utc=(START+dt.timedelta(minutes=80)).isoformat(),batch_size=64,bootstrap=dict(seed=1078000002,replicates=4000,method='Stratified percentile bootstrap over completed call wall durations by phase and source kind; multiply by frozen full counts; two-worker price is ideal equal-speed division by2, not measured concurrency.'),runner=pin(ROOT/'scripts/m69r1059_tail_runner.py'),controller=pin(Path(__file__)),inputs=[pin(TAIL/'REQUEST_DRAFT_1059_READY.json'),pin(TAIL/'TAIL_CONTROLS1059.json'),pin(TAIL/'generated/tail_package/PACKETS.json')]))
    clock('stage1_frozen',calls=len(jobs))
def publish():
    commit=checkpoint('step1078 freeze uniform Kalevala tail pilot before calls',['scripts/tp1078_common.py','scripts/tp1078_stage0.py','scripts/tp1078_pilot.py',str(R.relative_to(ROOT))])
    write(R/'SHARD_PUSH1078.json',dict(commit=commit,before_calls=True,seal_sha256=sha(R/'SHARD1078.json')))
def verify():
    seal=read(R/'SHARD1078.json');assert subprocess.check_output(['git','show','origin/main:'+str((R/'SHARD1078.json').relative_to(ROOT))])==(R/'SHARD1078.json').read_bytes()
    for key in ['plan','entries','control_references']:
        p=seal[key];assert sha(ROOT/p['path'])==p['sha256']
    return read(G/'PLAN1078.json')
def extract_rows():
    rows=[]
    for p in sorted((G/'pilot').glob('batch_*/calls/*.json')):
        z=read(p);z['receipt_path']=str(p.relative_to(ROOT));rows.append(z)
    return rows
def run():
    clock('stage1_power_before');jobs=verify();m=runner_module();m.preflight();records=[];power_pass=False;stop_reason=None
    cursor=0;batch=0
    while cursor<len(jobs)and elapsed()<4800-80:
        # Controls are isolated replay-mode calls, interspersed with Eye calls.
        # The numerical Runner and its native packet are unchanged in both modes.
        ctl=jobs[cursor]['phase']=='control';end=cursor+1
        if not ctl:
            while end<min(cursor+64,len(jobs))and jobs[end]['phase']!='control'and(end<104 or cursor>=104)and jobs[end]['phase']==jobs[cursor]['phase']:end+=1
        subset=jobs[cursor:end];work=G/'pilot'/f'batch_{batch:05d}';assert work.resolve().is_relative_to(G.resolve())
        runner=m.Runner(subset,work,1,ctl);deadline=4800-elapsed();timer=signal.setitimer(signal.ITIMER_REAL,max(.001,deadline))
        oldhandler=signal.signal(signal.SIGALRM,lambda s,f:runner.on_signal(signal.SIGTERM,f))
        before=time.monotonic()
        try:z=runner.run()
        finally:
            signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,oldhandler);runner.cleanup()
        rec=dict(batch=batch,begin=cursor,end=end,control_replay=ctl,done=z['done'],caps=z['caps'],status=z['status'],wall_seconds=time.monotonic()-before,result=pin(work/'RESULT.json'));records.append(rec);write(G/'BATCHES1078.json',records)
        complete=end-cursor==z['done']
        if ctl:
            row=read(work/'calls/000000.json')if z['done']else{}
            good=bool(row.get('hits'))and all(row.get('replay_comparison',{}).get(k,False)for k in ['keys_and_text_match','status_match','exhaustive_match','semantic_output_hash_match'])and all(h['characters']==1027 and h['reencrypted_all_nine']for h in row.get('emitted',[]))
            if not good:stop_reason='POWER_CONTROL_FAILED';break
        elif z['emitted_keys_and_texts']:
            stop_reason='LEGAL_EYE_OR_NULL_KEY';write(R/'CANDIDATE_SEAL1078.json',dict(before_scoring=True,result=pin(work/'RESULT.json'),batch=batch,keys=z['emitted_keys_and_texts']));break
        elif z['failed_control']:stop_reason=z['failed_control'];break
        if not complete:stop_reason='TIME_LIMIT_UNRUN_REMAINDER';break
        cursor=end;batch+=1
        if cursor==104:
            rr=extract_rows();controls=[x for x in rr if x['phase']=='control'];power_pass=len(controls)==4 and all(x['hits']==1 for x in controls)
            write(R/'POWER1078.json',dict(status='PASS'if power_pass else'FAIL',calls=104,real=50,D1=50,controls=4,exact_reencrypted_controls=sum(x['hits']==1 for x in controls),per_call_timings_recorded=True,outputs_digest=digest({x['name']:x['output_sha256']for x in rr}),control_rows=[dict(name=x['name'],hits=x['hits'],seconds=x['wall_seconds'],reference_match=x['replay_comparison'])for x in controls],fresh_gate_credit=0))
            clock('stage1_power_checkpoint',status='PASS'if power_pass else'FAIL')
            if not power_pass:stop_reason='POWER_CONTROL_FAILED';break
    rr=extract_rows();names={x['name']for x in rr};assert len(names)==len(rr)
    write(G/'ROWS1078.json',rr);write(G/'UNRUN1078.json',[dict(name=j['name'],phase=j['phase'],kind=j['kind'],source_kind=j['source_kind'],rank=j['rank'])for j in jobs if j['name']not in names])
    write(R/'PILOT_CHECKPOINT1078.json',dict(status=stop_reason or('COMPLETE'if len(rr)==len(jobs)else'TIME_LIMIT_UNRUN_REMAINDER'),completed=len(rr),unrun=len(jobs)-len(rr),power_pass=power_pass,rows=pin(G/'ROWS1078.json'),batches=pin(G/'BATCHES1078.json'),unrun_manifest=pin(G/'UNRUN1078.json'),outputs_sealed_before_price=True,output_digest=digest({x['name']:x['output_sha256']for x in rr})))
    clock('stage1_checkpoint',completed=len(rr),unrun=len(jobs)-len(rr),stop=stop_reason)
if __name__=='__main__':{'freeze':freeze,'publish':publish,'run':run}[sys.argv[1]]()
