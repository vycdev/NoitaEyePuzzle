"""Predeclared synthetic fallback: prefix-check scheduling, no new Eye fit."""
from tc2_1165_campaign import *
from tc2_1165_horizon_runner import child as observed_child
from tc2_1165_dispatch import normalize

def freeze():
    write(R/'FALLBACK_DECLARATION1165.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_Eye_import=True,condition='Every naming-unknown rung walls; first walled rung inOPEN_L24,OPEN_L12,R.',rung='First such walled rung, selected from frozen ladder only.',batches=[1,256,16,32],scheduling_supplement='Before Eye access, A/CNF hasSAT8andissearching16; batch256retainsallsite links but postpones firstSATcheckuntilthefullpacket, testingwhetherlateconstraintsresolveunderconstrainedprefixsearch. Previous declarationV1retained.',extra_component_probe=dict(rung='A',batch=256,cap=600,plants=[0,1],condition='After first-walled-rung schedules, if enough time remains before200minutes awake; exposed diagnostic only.'),plant_indices=[0,1],cap_seconds=600,interpretation='Same incrementalCNFformula, alternate prefix-check frequencies plus observer-only physical re-encryption of each SAT prefix. All reused synthetic packets are exposed diagnostics, no recovery/gate credit and no actual-input retuning.',implementation=[pin(ROOT/'scripts'/p) for p in ('tc2_1165_fallback.py','tc2_1165_cnf_horizon.py','tc2_1165_horizon_runner.py','tc2_1165_horizon_worker.py')],forecast='A READYdraft requires supported completion forecast<=6000seconds. Linear progress alone is not sufficient for combinatorial search. No long job is submitted by this lane.',schedule='Use synthetic fallback before Eye if stage2deadline allows, or after frozen Eye stage while never touching original Eye input again. Stop each pair if a full600second allowance would exceed200minutes awake; reserve10minutes closeout. At most two numerical children.'))

def call(rung,i,batch):
    check_freeze();tag=f'fallback_b{batch}_{rung}_pilot{i}';packet=rung_packet('pilot'+str(i),rung,600);packet['batch']=batch
    got,rec=observed_child('CNF',packet,tag,600);got,rec=normalize(tag,got,rec)
    row=dict(tag=tag,rung=rung,plant=i,batch=batch,status=got['status'],reason=got['reason'],seconds=rec['seconds'],peak_rss_bytes=max(rec['peak_rss_bytes'],rec['wait4_ru_maxrss_bytes']),output=rec['output'],input=rec['input'],progress=got.get('progress',{}),prefix_witness=pin(G/f'outputs/{tag}.json.prefix.json') if (G/f'outputs/{tag}.json.prefix.json').exists() else None,receipt=rec,reused_exposed_synthetic_case=True,recovery_credit=0)
    write(R/f'FALLBACK_CALL_{tag}.json',row)

def run():
    clock('stage2_fallback_before');d=read(R/'FALLBACK_DECLARATION1165.json')
    for p in d['implementation']:assert pin(ROOT/p['path'])==p
    lad=read(R/'LADDER1165.json');by={r['rung']:r for r in lad['rows']}
    all_wall=all(by.get(r,{}).get('status')=='WALL' for r in ['OPEN_L24','OPEN_L12','R'])
    rung='OPEN_L24' if all_wall else None
    if not rung:write(R/'FALLBACK1165.json',dict(status='NOT_NEEDED_NO_NAMING_UNKNOWN_WALL'));return
    rows=[]
    for batch in d['batches']:
        if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+620>12000:
            rows.append(dict(batch=batch,status='UNRUN_CLOSEOUT_RESERVE'));continue
        procs=[]
        for i in range(2):
            tag=f'fallback_b{batch}_{rung}_pilot{i}';p=R/f'FALLBACK_CALL_{tag}.json'
            if p.exists():continue
            stream=(G/f'tmp/fallback_controller_{tag}.log').open('w');proc=subprocess.Popen([sys.executable,__file__,'single',rung,str(i),str(batch)],stdout=stream,stderr=subprocess.STDOUT);procs.append((proc,stream,tag))
        for proc,stream,tag in procs:
            rc=proc.wait();stream.close();assert rc==0,('FALLBACK_WRAPPER_ERROR',tag,(G/f'tmp/fallback_controller_{tag}.log').read_text()[-2000:])
        calls=[read(R/f'FALLBACK_CALL_fallback_b{batch}_{rung}_pilot{i}.json') for i in range(2)];rows.append(dict(batch=batch,calls=calls));write(R/'FALLBACK1165.json',dict(status='IN_PROGRESS',rung=rung,rows=rows,request_draft='NOT_READY_NO_SUPPORTED_FULL_COMPLETION_FORECAST'))
        clock('stage2_fallback_batch_checkpoint',batch=batch,horizons=[c['progress'].get('solved_prefix_horizon_per_body') for c in calls])
    extra=[]
    if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+620<=12000:
        procs=[]
        for i in range(2):
            tag=f'fallback_b256_A_pilot{i}'
            if (R/f'FALLBACK_CALL_{tag}.json').exists():continue
            stream=(G/f'tmp/fallback_controller_{tag}.log').open('w');proc=subprocess.Popen([sys.executable,__file__,'single','A',str(i),'256'],stdout=stream,stderr=subprocess.STDOUT);procs.append((proc,stream,tag))
        for proc,stream,tag in procs:
            rc=proc.wait();stream.close();assert rc==0,('FALLBACK_COMPONENT_WRAPPER_ERROR',tag)
        extra=[read(R/f'FALLBACK_CALL_fallback_b256_A_pilot{i}.json') for i in range(2)]
    write(R/'FALLBACK1165.json',dict(status='COMPLETE',rung=rung,rows=rows,extra_component_probe=extra,request_draft='NOT_READY_NO_SUPPORTED_FULL_COMPLETION_FORECAST',scope='Reused synthetic diagnostic packets only; no gate credit, second Eye fit, or long-job submission.'))
    clock('stage2_fallback_checkpoint')
if __name__=='__main__':
    if sys.argv[1]=='single':call(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
    else:globals()[sys.argv[1]]()
