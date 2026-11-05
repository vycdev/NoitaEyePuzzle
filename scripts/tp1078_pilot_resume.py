"""Storage-only append-log continuation of the sealed1078pilot; same ordered calls."""
from tp1078_pilot import *
def run_resume():
    clock('stage1_resume_before');jobs=verify();m=runner_module();m.preflight();records=read(G/'BATCHES1078.json');power_pass=read(R/'POWER1078.json')['status']=='PASS';stop_reason=None
    assert records and records[-1]['done']==records[-1]['end']-records[-1]['begin']
    cursor=records[-1]['end'];batch=records[-1]['batch']+1
    logpath=G/'BATCH_LOG1078.jsonl';assert not logpath.exists()
    with logpath.open('w')as f:
        for rec in records:f.write(canon(rec)+'\n')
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
        rec=dict(batch=batch,begin=cursor,end=end,control_replay=ctl,done=z['done'],caps=z['caps'],status=z['status'],wall_seconds=time.monotonic()-before,result=pin(work/'RESULT.json'));records.append(rec)
        with logpath.open('a')as f:f.write(canon(rec)+'\n')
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
    write(G/'BATCHES1078.json',records)
    rr=extract_rows();names={x['name']for x in rr};assert len(names)==len(rr)
    write(G/'ROWS1078.json',rr);write(G/'UNRUN1078.json',[dict(name=j['name'],phase=j['phase'],kind=j['kind'],source_kind=j['source_kind'],rank=j['rank'])for j in jobs if j['name']not in names])
    write(R/'PILOT_CHECKPOINT1078.json',dict(status=stop_reason or('COMPLETE'if len(rr)==len(jobs)else'TIME_LIMIT_UNRUN_REMAINDER'),completed=len(rr),unrun=len(jobs)-len(rr),power_pass=power_pass,rows=pin(G/'ROWS1078.json'),batches=pin(G/'BATCHES1078.json'),unrun_manifest=pin(G/'UNRUN1078.json'),outputs_sealed_before_price=True,output_digest=digest({x['name']:x['output_sha256']for x in rr})))
    clock('stage1_checkpoint',completed=len(rr),unrun=len(jobs)-len(rr),stop=stop_reason)


if __name__=="__main__":run_resume()
