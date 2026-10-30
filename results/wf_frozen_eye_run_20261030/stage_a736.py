from common736 import *
import sys,shutil
P=read(OLD/'FROZEN_EYE_PROTOCOL.json');IDS=P['catalogue']
def integrity():
    clock('A1_before')
    prior=read(D/'INTEGRITY_A.json');save(D/'INTEGRITY_A_FIRST_PATH_ATTEMPT.json',prior)
    pins=[('solver725.cpp',P['settings']['solver_sha256']),('generated/solver725',P['settings']['binary_sha256']),('generated/geometry.json',P['settings']['geometry_sha256']),('PROTOCOL.json',P['gate_protocol_sha256'])]
    # geometry_sha256 names geometry.json in the committed gate protocol.
    pins += [(x['path'],x['sha256']) for x in read(OLD/'PROTOCOL.json')['pins'] if x['path']=='generated/geometry.txt']
    rows=[{'source':str(OLD/n),'expected_sha256':s,'actual_sha256':sha(OLD/n),'match':sha(OLD/n)==s} for n,s in pins]
    assert all(x['match'] for x in rows),'INTEGRITY_STOP'
    for n in ['solver725.cpp','FROZEN_EYE_PROTOCOL.json','PROTOCOL.json']:shutil.copyfile(OLD/n,G/n)
    for n in ['solver725','geometry.txt','geometry.json']:shutil.copy2(OLD/'generated'/n,G/n)
    save(D/'INTEGRITY_A.json',{'status':'PASS','checks':rows,'first_attempt':'Compared text geometry to JSON pin; corrected path from committed PROTOCOL before any Eye access. Both actual serializations match their own frozen pins.','source_and_binary_unchanged':True})
    clock('A1_checkpoint')
def adapter(source,folder):
    folder.mkdir(parents=True,exist_ok=True)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'adapter736.cjs'),str(source),str(G/'FROZEN_EYE_PROTOCOL.json'),str(folder/'input.txt'),str(folder/'bodies.json')],env=env(),check=True)
def command(folder):return [str(G/'solver725'),str(G/'geometry.txt'),str(folder/'input.txt'),str(folder/'output.json'),'300','none']
def search(folder):
    t=time.monotonic()
    run=subprocess.run(command(folder),env=env(),capture_output=True,timeout=310)
    (folder/'stderr.log').write_bytes(run.stderr)
    save(folder/'process.json',{'exit_code':run.returncode,'process_seconds':time.monotonic()-t})
    seal([folder/'output.json',folder/'output.json.progress.jsonl',folder/'process.json'],folder/'SEAL.json')
    return run.returncode
def physical(key,S):
    # Forward physical decks; no inverse-state propagation or solver calls.
    geometry={x['id']:x for x in read(G/'geometry.json')}[key['geometry']]
    A=key['A'];assert 1<=A<=41 and len(key['choices'])==A
    assert 1<=key['alpha']<=82 and 0<=key['beta']<83
    assert all(b==0 for b in key['choices'][:min(3,A)])
    assert all(b in (-1,0,1) for b in key['choices'])
    actions=[geometry['actions'][a][max(0,key['choices'][a])] for a in range(A)]
    for a,u in enumerate(actions):
        assert sorted(u)==list(range(83)) and all(u[2*b]!=2*a for b in range(A))
    assert len(key['pt'])==len(S)
    for pt,expected in zip(key['pt'],S):
        deck=[(key['alpha']*i+key['beta'])%83 for i in range(83)];got=[]
        for a in pt:
            assert 0<=a<A
            got.append(deck[2*a]);deck=[deck[j] for j in actions[a]]
        assert got==expected,'physical re-encryption failed'
    return {'geometry':key['geometry'],'alpha':key['alpha'],'beta':key['beta'],'A':A,'choices':key['choices'],'bodies':len(S),'characters':sum(map(len,S)),'exact_reencryption':True}
def rows_for(z):
    indexed={r['geometry']:r for r in z.get('cells',[])};rows=[]
    for name in IDS:
        r=indexed.get(name);keys=[q for q in z.get('keys',[]) if q['geometry']==name]
        status='NOT_RUN' if r is None else ('KEYS' if keys else 'NO_KEY' if r['complete'] else 'UNKNOWN_BUDGET')
        rows.append({'geometry':name,'status':status,'nodes':r['nodes'] if r else 0,'seconds':r['seconds'] if r else 0,'selector_branches':None,'selector_branch_note':'frozen binary exposes catalogue total only','key_cubes':len(keys),'complete':bool(r and r['complete'])})
    return rows
def verdict(rows):
    if any(x['status']=='KEYS' for x in rows):return 'KEYS'
    if any(x['status'] in ('UNKNOWN_BUDGET','NOT_RUN') for x in rows):return 'UNKNOWN_BUDGET'
    return 'NO_KEY_COMPLETE'
def render(rows):
    return '|Cell|Status|Nodes|Selector branches|Seconds|\n|---|---|---:|---|---:|\n'+''.join(f"|{x['geometry']}|{x['status']}|{x['nodes']}|not exposed|{x['seconds']:.6f}|\n" for x in rows)
def finalizer(path,folder):
    checkseal(folder/'SEAL.json');z=read(path);S=read(folder/'bodies.json')
    cert=[physical(q,S) for q in z['keys']];rows=rows_for(z)
    summary={'verdict':verdict(rows),'cells_complete':sum(r['complete'] for r in rows),'total_nodes':z['nodes'],'selector_branches_total':z['selector_branches'],'seconds':z['seconds'],'process':read(folder/'process.json'),'key_cubes':len(z['keys']),'certificates':cert,'rows':rows,'decoded_bodies':'Full anonymous index bodies in sealed generated/eye/output.json for every returned cube; no language scorer or fitting.'}
    return summary,render(rows)
def rehearsal():
    clock('A2_before');F=G/'rehearsal';F.mkdir(exist_ok=True)
    q=next(x for x in read(OLD/'generated/gate.answers.json.inputs.json') if x['id']=='gate_en_1')
    save(F/'messages.json',{'messages':{n:{'values':[None,*s]} for n,s in zip(P['standard_repository_loader']['names'],q['S'])}})
    adapter(F/'messages.json',F)
    assert (F/'input.txt').read_bytes()==(OLD/'generated/gate/gate_en_1/input.txt').read_bytes()
    if not (F/'SEAL.json').exists():assert search(F)==0
    checkseal(F/'SEAL.json')
    old=OLD/'generated/gate/gate_en_1/result.json'
    expected=next(x for x in read(OLD/'GATE_SEAL.json')['rows'] if x['id']=='gate_en_1')['sha256']
    assert sha(old)==expected
    assert read(F/'output.json')['keys']==read(old)['keys']
    summary,table=finalizer(F/'output.json',F);save(F/'rehearsal_summary.json',summary)
    cases=[]
    for status in ['KEYS','NO_KEY','UNKNOWN_BUDGET','NOT_RUN']:
        rows=[{'geometry':g,'status':status,'nodes':17,'seconds':0.1,'selector_branches':None,'key_cubes':int(status=='KEYS'),'complete':status in ('KEYS','NO_KEY')} for g in IDS]
        save(F/(status+'.json'),rows);again=read(F/(status+'.json'))
        assert [r['geometry'] for r in again]==IDS
        v=verdict(again);table=render(again);assert table.count('|'+status+'|')==40
        assert v=={'KEYS':'KEYS','NO_KEY':'NO_KEY_COMPLETE','UNKNOWN_BUDGET':'UNKNOWN_BUDGET','NOT_RUN':'UNKNOWN_BUDGET'}[status]
        cases.append({'status':status,'verdict':v,'renderer_rows':40})
    save(D/'ADAPTER_REHEARSAL.json',{'status':'PASS','messages_adapter_byte_identical':True,'saved_input_sha256':sha(F/'input.txt'),'sealed_gate_output_sha256':expected,'identical_accepted_key_cube':True,'independent_physical_certificate':summary['certificates'],'finalizer_renderer':cases,'replay_nodes':summary['total_nodes'],'replay_seconds':summary['seconds']})
    save(D/'RUN_PLAN.json',{'stage':'A','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'budget_seconds_whole_catalogue':300,'workers':1,'command':command(G/'eye'),'loader_command':['node','--single-threaded','--v8-pool-size=1','adapter736.cjs','data/derived/messages.json','generated/FROZEN_EYE_PROTOCOL.json','generated/eye/input.txt','generated/eye/bodies.json'],'pins':read(D/'INTEGRITY_A.json')['checks'],'runner_sha256':sha(__file__),'adapter_sha256':sha(D/'adapter736.cjs'),'standard_loader':P['standard_repository_loader'],'catalogue':IDS,'reading':P['primary_reading'],'prior_information':'Step725 gate and public framing/geometry; published opening tree, no-double and pair facts already known. This is all-nine feasibility, no held-out claim.','allowed_target':'data/derived/messages.json only; exactly slice(1), published names and order','crash_policy':'exclusive EYE_STARTED. One pre-solver startup repair only; after subprocess launch no repeat. Unfinished=UNKNOWN_BUDGET, unstarted=NOT_RUN. Seal before report consumer.','per_cell_selector_branches':'not exposed by immutable binary; null per cell, total reported','verdict_order':['INTEGRITY_STOP','KEYS','UNKNOWN_BUDGET','NO_KEY_COMPLETE']})
    clock('A2_checkpoint')
def eye():
    clock('A3_before')
    for x in read(D/'INTEGRITY_A.json')['checks']:assert sha(pathlib.Path(x['source']))==x['expected_sha256']
    # Require RUN_PLAN to be present in HEAD before opening any actual input.
    subprocess.run(['git','cat-file','-e','HEAD:'+str((D/'RUN_PLAN.json').relative_to(ROOT))],check=True)
    with (D/'EYE_STARTED').open('x') as f:f.write(datetime.datetime.now(datetime.timezone.utc).isoformat()+'\n')
    F=G/'eye';adapter(ROOT/'data/derived/messages.json',F)
    save(D/'SOLVER_STARTED.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':command(F)})
    try:search(F)
    except Exception as e:
        save(F/'crash.json',{'error':repr(e),'run_spent':True})
        seal([F/'output.json',F/'output.json.progress.jsonl',F/'crash.json'],F/'SEAL.json')
        raise
    summary,table=finalizer(F/'output.json',F)
    save(D/'STAGE_A.json',summary);(D/'STAGE_A_TABLE.md').write_text(table)
    shutil.copyfile(F/'SEAL.json',D/'EYE_OUTPUT_SEAL.json')
    seal([F/'input.txt',F/'bodies.json'],D/'EYE_INPUT_RECEIPT.json')
    print(json.dumps({k:v for k,v in summary.items() if k not in ('rows','certificates')}),flush=True)
    clock('A4_checkpoint')
if __name__=='__main__':{'integrity':integrity,'rehearsal':rehearsal,'eye':eye}[sys.argv[1]]()
