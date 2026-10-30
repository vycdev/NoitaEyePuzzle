from common725 import *
from evaluate725 import *
from report725 import *
import sys,random
P=read(D/'PROTOCOL.json');A=read(D/'ALLOCATION.json')
def verifyfreeze():
    for x in P['pins']:
        p=D/x['path'];assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],x['path']
def generate(jobs,name):
    inp=G/(name+'.jobs.json');ans=G/(name+'.answers.json');save(inp,jobs)
    node(D/'factory725.cjs','packets',inp,ans)
    return ans,read(pathlib.Path(str(ans)+'.inputs.json'))
def search_group(inputs,name,cap):
    results=[]
    for q in inputs:
        clock(name+'_'+q['id']+'_before')
        if (D/'STAGE3_START.json').exists():
            stageleft=read(D/'STAGE3_START.json')['deadline_unix']-time.time()
            if stageleft<1:raise TimeoutError('Stage3 measured40-minute limit')
            cap=min(cap,max(.1,stageleft-1))
        z=solve(q['S'],name+'/'+q['id'],cap=cap)
        path=G/name/q['id']/'result.json';save(path,z);results.append((q['id'],path))
        print(json.dumps({'id':q['id'],'complete':z['complete'],'keys':len(z['keys']),'seconds':z['seconds'],'nodes':z['nodes']}),flush=True)
    seal_outputs(results,D/(name.upper()+'_SEAL.json'));return results
def pilot():
    clock('stage3_pilot_before');verifyfreeze();ans,inputs=generate(A['pilot'],'pilot')
    save(D/'STAGE3_START.json',{'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'deadline_unix':time.time()+2400})
    results=search_group(inputs,'pilot',P['timing_pilot_seconds']);verify_seal(results,D/'PILOT_SEAL.json')
    p=read(ans)[0];z=read(results[0][1]);row=evaluate(p,z,P['timing_pilot_seconds']);save(D/'TIMING_PILOT.json',{'row':row,'excluded_from_gate':True,'controls_preceded_generation':True})
    clock('stage3_pilot_checkpoint')
def main():
    start=time.monotonic();clock('stage3_main_before');verifyfreeze()
    ans,inputs=generate(A['gate'],'gate');results=search_group(inputs,'gate',P['case_seconds']);verify_seal(results,D/'GATE_SEAL.json')
    # The gate answers are not opened until all four solver outputs are sealed.
    truth=read(ans);gate=[evaluate(p,read(path),P['case_seconds']) for p,(_,path) in zip(truth,results)]
    validate_rows(gate);save(D/'GATE_ROWS.json',gate)
    accepted={i:read(path)['keys'] for i,path in results}
    clock('stage3_gate_checkpoint')
    cans,cinputs=generate(A['coverage'],'coverage');cresults=search_group(cinputs,'coverage',P['coverage_case_seconds']);verify_seal(cresults,D/'COVERAGE_SEAL.json')
    ctruth=read(cans);coverage=[]
    for p,(_,path) in zip(ctruth,cresults):
        r=evaluate(p,read(path),P['coverage_case_seconds']);r.update(geometry=p['geometry'],language=p['language']);coverage.append(r);accepted[p['id']]=read(path)['keys']
    save(D/'COVERAGE.json',coverage);clock('stage3_coverage_checkpoint')
    nans,ninputs=generate(A['null_factory'],'nulls')
    for job in A['null_uniform']:
        rng=random.Random(job['trial']);s=[]
        for L in LENGTHS:
            seq=[rng.randrange(83)]
            for _ in range(L-1):
                c=rng.randrange(82);seq.append(c+(c>=seq[-1]))
            s.append(seq)
        ninputs.append({'id':job['id'],'role':'null','S':s})
    save(G/'null_inputs.json',ninputs)
    nresults=search_group(ninputs,'nulls',P['case_seconds']);verify_seal(nresults,D/'NULLS_SEAL.json')
    ntruth=read(nans)
    for q in ntruth:truth_verify(q)
    nullrows=[]
    for q,(_,path) in zip(ninputs,nresults):
        z=read(path);certify(z,q['S']);scores=[language_score(k['pt']) for k in z['keys']]
        nullrows.append({'id':q['id'],'kind':q['id'].rsplit('_',1)[0],'complete':z['complete'],'key_cubes':len(z['keys']),'legal_keys':legal_completions(z),'nodes':z['nodes'],'seconds':z['seconds'],'process_seconds':z['process_seconds'],'language_scores':scores,'readable':sum(x['readable'] for x in scores)})
        if z['keys']:accepted[q['id']]=z['keys']
    save(D/'NULL_ROWS.json',nullrows)
    null={'groups':len(nullrows),'complete':sum(x['complete'] for x in nullrows),'accepted_keys':sum(x['legal_keys'] for x in nullrows),'readable':sum(x['readable'] for x in nullrows),'accepted_margin':0,'seconds':sum(x['process_seconds'] for x in nullrows),'nodes':sum(x['nodes'] for x in nullrows)}
    save(D/'NULL_SUMMARY.json',null);save(D/'ACCEPTED_KEYS.json',accepted)
    controls=read(D/'CONTROLS.json');summary=from_files(D/'GATE_ROWS.json',D/'CONTROLS.json',D/'NULL_SUMMARY.json',D,P['case_seconds'])
    save(D/'STAGE3.json',{'seconds_main':time.monotonic()-start,'within40minutes':time.monotonic()-start<2400,'planted_physical_characters':(len(truth)+len(ctruth)+len(ntruth))*1027,'coverage_caps':[x['geometry'] for x in coverage if not x['complete']],'coverage_misses':[x['geometry'] for x in coverage if not x['success']],'verdict':summary['verdict']})
    clock('stage3_main_checkpoint')
def validation():
    clock('validation_before');verifyfreeze()
    selected=A['gate']+A['coverage'][:4]
    ans,_=generate(selected,'validation_regenerated');new=read(ans)
    original=read(G/'gate.answers.json')+read(G/'coverage.answers.json')[:4]
    assert canonical(new)==canonical(original)
    for p in new:truth_verify(p)
    empty=G/'empty_rebuild';assert not empty.exists();empty.mkdir()
    z=from_files(D/'GATE_ROWS.json',D/'CONTROLS.json',D/'NULL_SUMMARY.json',empty,P['case_seconds'])
    assert canonical(z)==canonical(read(D/'SUMMARY.json')) and (empty/'TABLE.md').read_bytes()==(D/'TABLE.md').read_bytes()
    # Serial independent build, same complete algorithm, distinct compiler optimization.
    subprocess.run(['clang++','-O1','-std=c++17',str(D/'solver725.cpp'),'-o',str(G/'solver725_second')],check=True)
    checks=[];nulls=read(G/'null_inputs.json')
    for q in [x for x in nulls if x['id'].startswith('uniform_')][:2]:
        other=solve(q['S'],'recount/'+q['id'],cap=P['case_seconds'],binary='solver725_second')
        old=read(G/'nulls'/q['id']/'result.json')
        assert other['nodes']==old['nodes'] and other['selector_branches']==old['selector_branches'] and other['keys']==old['keys']
        assert [(x['geometry'],x['nodes']) for x in other['cells']]==[(x['geometry'],x['nodes']) for x in old['cells']]
        checks.append({'id':q['id'],'nodes':other['nodes'],'keys':len(other['keys']),'exact_recount':True})
    save(D/'VALIDATION.json',{'status':'PASS','regenerated_gate':4,'regenerated_coverage':4,'regenerated_packets_canonical_exact':True,'empty_directory_table_JSON_and_Markdown_exact':True,'second_build_null_recounts':checks,'every_plant_physical_reencrypt_decode':True,'all_returned_cubes_certified':True,'freeze_verified':True})
    clock('validation_checkpoint')
if __name__=='__main__':{'pilot':pilot,'main':main,'validate':validation}[sys.argv[1]]()
