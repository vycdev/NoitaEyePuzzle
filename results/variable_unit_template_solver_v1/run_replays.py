from pathlib import Path
import hashlib,json,sys,time
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); import solver
CONTROLS=ROOT/'results/variable_unit_bidirectional_calibration_v1/controls.json'
CASES=[ROOT/f'results/variable_unit_bidirectional_calibration_v1/case_{i}.json' for i in range(3)]
BASE=ROOT/'scratch/variable_unit_lazy_chain_v2/attempt_2/lazy_solver.py'
PRIOR=ROOT/'scratch/variable_unit_lazy_chain_v2/attempt_2/fullsize_replay_summary.json'

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def check_frozen():
    m=json.loads((HERE/'STARTED.json').read_text(encoding='utf-8'))
    for p,h in [(HERE/'solver.py',m['sources']['integrated_solver']['sha256']),
                (Path(__file__),m['sources']['replay_driver']['sha256']),
                (BASE,m['sources']['frozen_lazy_base']['sha256']),
                (CONTROLS,m['sources']['controls']['sha256']),
                (PRIOR,m['sources']['prior_full_fixture_summary']['sha256'])]:
        if sha(p)!=h: raise ValueError('frozen hash mismatch: '+str(p))
    for p,r in zip(CASES,m['sources']['full_fixtures']):
        if sha(p)!=r['sha256']: raise ValueError('fixture hash mismatch: '+str(p))
    return m

def save_once(path,obj):
    with path.open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,ensure_ascii=False,indent=2); f.write('\n')

def selector_controls():
    t=solver.select_local_template([[0,1,0],[0,0]])
    if (t['body_index'],t['start'],t['width'],t['threshold'])!=(1,0,2,1):
        raise AssertionError(f'global shortest selector regression: {t}')
    t2=solver.select_local_template([[7,7]])
    if (t2['body_index'],t2['width'],t2['threshold'])!=(0,2,1):
        raise AssertionError(f'small-body width-2 selector regression: {t2}')
    if solver.local_template_starts(t2['labels'],'aaaa',2)!=[0,1,2]:
        raise AssertionError('max-width-2 overlapping starts regression')
    if solver.local_template_starts(t2['labels'],'aaaa',1)!=[0,1,2]:
        raise AssertionError('max-width-1 overlapping starts regression')
    return {'global_shortest_counterexample':t,'small_body_width2':t2,'parameterized_width1_and_2_pass':True}

def do_controls(m):
    x=json.loads(CONTROLS.read_text(encoding='utf-8-sig'))
    cases=x['oracle_cases']
    if len(cases)!=180: raise ValueError(f'expected 180 controls; got {len(cases)}')
    selected=selector_controls(); start=time.perf_counter(); statuses=[]; verified=0; matches=0
    logpath=HERE/'controls_solver.log'
    with logpath.open('x',encoding='utf-8') as log:
        import contextlib
        for i,c in enumerate(cases):
            with contextlib.redirect_stdout(log):
                r=solver.solve(c['bodies'],c['texts'],c['max_unit_length'],node_cap=200000)
            expected='MATCHED_FINITE_SOURCE' if c['expected_match'] else 'EXCLUDED_FINITE_SOURCE'
            statuses.append({'index':i,'expected':expected,'actual':r['status'],'ok':r['status']==expected})
            if r['status']!=expected: raise AssertionError(f'control {i}: {r["status"]} expected {expected}')
            if r['status']=='MATCHED_FINITE_SOURCE':
                with contextlib.redirect_stdout(log): solver.verify(c['bodies'],c['texts'],r,c['max_unit_length'])
                matches+=1; verified+=1
    out={'schema':'variable-unit-template-controls-result-v1','status':'PASS','started_sha256':sha(HERE/'STARTED.json'),'case_count':len(cases),'selector_controls':selected,'matches':matches,'literal_verified_matches':verified,'statuses':statuses,'elapsed_seconds':time.perf_counter()-start,'node_cap':200000,'input_sha256':sha(CONTROLS)}
    save_once(HERE/'controls_result.json',out); print(json.dumps({k:out[k] for k in ('status','case_count','matches','literal_verified_matches','elapsed_seconds','selector_controls')}))

def do_case(index,m):
    p=CASES[index]; d=json.loads(p.read_text(encoding='utf-8-sig')); bodies=d['cipher_bodies']; source=d['source_text']; sources=[source]*len(bodies); maxw=max(d.get('unit_length_domain',[1,2,3])); start=time.perf_counter()
    log=HERE/f'case_{index}_solver.log'
    with log.open('x',encoding='utf-8') as f:
        import contextlib
        with contextlib.redirect_stdout(f): r=solver.solve(bodies,sources,maxw,node_cap=200000)
        if r['status']=='MATCHED_FINITE_SOURCE':
            with contextlib.redirect_stdout(f): solver.verify(bodies,sources,r,maxw)
    elapsed=time.perf_counter()-start
    planted=dict(d['key']); key=r.get('key') or {}; placements=r.get('placements')
    keymatch=bool(placements) and all(key.get(int(k))==v for k,v in planted.items())
    plains=[''.join(key[c] for c in body) for body in bodies] if placements else None
    plainmatch=plains==d['plaintext_bodies']
    offsets=[placements[i][0] for i in range(len(bodies))] if placements else None
    offsetmatch=offsets==d['known_source_offsets']
    expected_prior='MATCHED_FINITE_SOURCE'
    out={'schema':'variable-unit-template-full-fixture-result-v1','case':f'case_{index}','status':r['status'],'status_matches_prior_lazy':r['status']==expected_prior,'prior_lazy_status':expected_prior,'nodes':r['nodes'],'elapsed_seconds':elapsed,'node_cap':200000,'all_returned_witnesses_literal_verified':r['status']=='MATCHED_FINITE_SOURCE','key_labels':len(key),'planted_key_exact':keymatch,'plaintexts_exact':plainmatch,'planted_offsets_exact':offsetmatch,'template_scan_seconds':r.get('local_template_scan_seconds'),'template_candidate_starts':r.get('local_template_candidate_starts'),'template_body_index':r.get('local_template_body_index'),'template_token_start':r.get('local_template_token_start'),'template_token_width':r.get('local_template_token_width'),'template_repeat_constraints':r.get('local_template_repeat_constraints'),'template_threshold':r.get('local_template_threshold'),'baseline_domain_candidate_tests':r.get('domain_candidate_tests'),'baseline_backtracking_seconds':r.get('backtracking_seconds'),'input_sha256':sha(p)}
    if r['status']=='MATCHED_FINITE_SOURCE' and not (keymatch and plainmatch and offsetmatch): raise AssertionError(f'case {index} did not recover planted witness exactly')
    if r['status']=='UNKNOWN_NODE_CAP': out['status']='UNKNOWN_NODE_CAP'
    elif r['status']!='MATCHED_FINITE_SOURCE': raise AssertionError(f'case {index} unexpected {r["status"]}')
    save_once(HERE/f'case_{index}_result.json',out); print(json.dumps(out,ensure_ascii=False))

if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: run_replays.py controls|case_0|case_1|case_2')
    m=check_frozen()
    mode=sys.argv[1]
    if mode=='controls': do_controls(m)
    elif mode in ('case_0','case_1','case_2'): do_case(int(mode[-1]),m)
    else: raise SystemExit('unknown replay mode')
