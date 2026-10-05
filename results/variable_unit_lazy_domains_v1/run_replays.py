from pathlib import Path
import contextlib,hashlib,itertools,json,sys,time
ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE)); import solver
CONTROLS=ROOT/'results/variable_unit_bidirectional_calibration_v1/controls.json'
CASES=[ROOT/f'results/variable_unit_bidirectional_calibration_v1/case_{i}.json' for i in range(3)]
BASE=ROOT/'scratch/variable_unit_template_solver_v1/solver.py'
TEMPLATE_RESULT=ROOT/'scratch/variable_unit_template_solver_v1/COMPLETION.json'
PRIOR=ROOT/'scratch/variable_unit_lazy_chain_v2/attempt_2/fullsize_replay_summary.json'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def readjson(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def check_frozen():
    m=readjson(HERE/'STARTED.json')
    paths=[(HERE/'solver.py',m['sources']['lazy_domain_solver']['sha256']),
           (Path(__file__),m['sources']['replay_driver']['sha256']),
           (BASE,m['sources']['template_solver']['sha256']),
           (CONTROLS,m['sources']['controls']['sha256']),
           (TEMPLATE_RESULT,m['sources']['template_completion']['sha256']),
           (PRIOR,m['sources']['prior_full_fixture_summary']['sha256'])]
    for p,h in paths:
        if sha(p)!=h:raise ValueError('frozen hash mismatch '+str(p))
    for p,r in zip(CASES,m['sources']['full_fixtures']):
        if sha(p)!=r['sha256']:raise ValueError('fixture hash mismatch '+str(p))
    return m

def save_once(path,obj):
    with path.open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')

def compare_domain_sets(bodies,texts,maxw):
    indexes={s:solver.occurrence_index(s,maxw) for s in set(texts)}
    rows=[]
    for body in bodies:
        row={}
        for i,c in enumerate(body):row.setdefault(c,[]).append(i)
        rows.append(row)
    labels=sorted({c for b in bodies for c in b})
    chain={'lazy_state_visits':0,'lazy_fallbacks':0,'lazy_forced_fallbacks':0,'lazy_true':0,'lazy_false':0}
    allowed,metrics=solver.make_unit_predicate(bodies,texts,maxw,indexes,rows,chain)
    total=0;checked=0
    for c in labels:
        occurrences=[(bi,row[c]) for bi,row in enumerate(rows) if c in row]
        origin=min(occurrences,key=lambda x:len(indexes[texts[x[0]]]))[0]
        eager=set()
        for unit in indexes[texts[origin]]:
            if all(solver.chain_possible(pos,indexes[texts[bi]].get(unit,[]),len(unit),
                                         len(bodies[bi]),len(texts[bi]),maxw,chain)
                   for bi,pos in occurrences):eager.add(unit)
        candidate_units=set()
        for bi,_ in occurrences:candidate_units.update(indexes[texts[bi]])
        for unit in candidate_units:
            lazy=allowed(c,unit);eager_member=unit in eager;checked+=1
            if lazy!=eager_member:raise AssertionError(f'domain mismatch label={c} unit={unit!r} eager={eager_member} lazy={lazy}')
        total+=len(eager)
    return {'status':'PASS','labels':len(labels),'membership_pairs_checked':checked,'eager_domain_entries':total,
            'lazy_distinct_membership_tests':metrics['lazy_domain_units_tested'],'lazy_cache_hits':metrics['lazy_domain_cache_hits'],
            'lazy_occurrence_checks':metrics['lazy_domain_occurrence_checks']}

def selector_controls():
    t=solver.select_local_template([[0,1,0],[0,0]])
    if (t['body_index'],t['start'],t['width'],t['threshold'])!=(1,0,2,1):raise AssertionError(f'selector regression {t}')
    return t

def do_controls():
    data=readjson(CONTROLS);cases=data['oracle_cases']
    if len(cases)!=180:raise ValueError(f'expected 180 controls; got {len(cases)}')
    selector=selector_controls();start=time.perf_counter();verified=matched=0;equiv=[];statuses=[]
    with (HERE/'controls_solver.log').open('x',encoding='utf-8') as log:
        for i,c in enumerate(cases):
            eq=compare_domain_sets(c['bodies'],c['texts'],c['max_unit_length']);equiv.append(eq)
            with contextlib.redirect_stdout(log):r=solver.solve(c['bodies'],c['texts'],c['max_unit_length'],node_cap=200000)
            expected='MATCHED_FINITE_SOURCE' if c['expected_match'] else 'EXCLUDED_FINITE_SOURCE'
            if r['status']!=expected:raise AssertionError(f'control {i}: {r["status"]} != {expected}')
            statuses.append(r['status'])
            if r['status']=='MATCHED_FINITE_SOURCE':
                with contextlib.redirect_stdout(log):solver.verify(c['bodies'],c['texts'],r,c['max_unit_length'])
                matched+=1;verified+=1
    out={'schema':'variable-unit-lazy-domains-controls-v1','status':'PASS','count':len(cases),'matched':matched,
         'literal_verified_matches':verified,'expected_statuses_all_match':True,'per_case_domain_equivalence':'PASS',
         'domain_membership_pairs_checked':sum(x['membership_pairs_checked'] for x in equiv),
         'eager_domain_entries_across_cases':sum(x['eager_domain_entries'] for x in equiv),
         'lazy_distinct_tests_in_equivalence_checks':sum(x['lazy_distinct_membership_tests'] for x in equiv),
         'lazy_cache_hits_in_equivalence_checks':sum(x['lazy_cache_hits'] for x in equiv),
         'selector_global_shortest_regression':selector,'statuses':statuses,'elapsed_seconds':time.perf_counter()-start,
         'inputs_sha256':sha(CONTROLS)}
    save_once(HERE/'controls_result.json',out);print(json.dumps(out,ensure_ascii=False))

def do_case(i):
    p=CASES[i];data=readjson(p);bodies=data['cipher_bodies'];text=data['source_text'];texts=[text]*len(bodies);maxw=max(data.get('unit_length_domain',[1,2,3]))
    proof_start=time.perf_counter();proof=compare_domain_sets(bodies,texts,maxw);proof['elapsed_seconds']=time.perf_counter()-proof_start
    start=time.perf_counter()
    with (HERE/f'case_{i}_solver.log').open('x',encoding='utf-8') as log:
        with contextlib.redirect_stdout(log):r=solver.solve(bodies,texts,maxw,node_cap=200000)
        if r['status']=='MATCHED_FINITE_SOURCE':
            with contextlib.redirect_stdout(log):solver.verify(bodies,texts,r,maxw)
    elapsed=time.perf_counter()-start;key=r.get('key') or {};places=r.get('placements')
    planted=dict(data['key']);keymatch=bool(places) and all(key.get(int(c))==v for c,v in planted.items())
    plain=[''.join(key[c] for c in b) for b in bodies] if places else None
    plainmatch=plain==data['plaintext_bodies'];offsets=[places[j][0] for j in range(len(bodies))] if places else None
    offsetmatch=offsets==data['known_source_offsets']
    out={'schema':'variable-unit-lazy-domains-fixture-v1','case':f'case_{i}','status':r['status'],
         'prior_template_solver_status':'MATCHED_FINITE_SOURCE','status_matches_prior_template_solver':r['status']=='MATCHED_FINITE_SOURCE',
         'nodes':r['nodes'],'node_cap':200000,'solver_elapsed_seconds':elapsed,'domain_equivalence':proof,
         'key_labels':len(key),'all_returned_witnesses_literal_verified':r['status']=='MATCHED_FINITE_SOURCE',
         'planted_key_exact':keymatch,'plaintexts_exact':plainmatch,'planted_offsets_exact':offsetmatch,
         'template_scan_seconds':r.get('local_template_scan_seconds'),'template_candidate_starts':r.get('local_template_candidate_starts'),
         'lazy_domain_units_tested':r.get('lazy_domain_units_tested'),'lazy_domain_cache_hits':r.get('lazy_domain_cache_hits'),
         'lazy_domain_occurrence_checks':r.get('lazy_domain_occurrence_checks'),'chain_metrics':r.get('chain_metrics'),
         'input_sha256':sha(p)}
    if r['status']=='UNKNOWN_NODE_CAP':out['status']='UNKNOWN_NODE_CAP'
    elif r['status']!='MATCHED_FINITE_SOURCE' or not(keymatch and plainmatch and offsetmatch):raise AssertionError(f'fixture {i} witness/status mismatch')
    save_once(HERE/f'case_{i}_result.json',out);print(json.dumps(out,ensure_ascii=False))

if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: run_replays.py controls|case_0|case_1|case_2')
    frozen=check_frozen()
    if sys.argv[1]=='controls':do_controls()
    elif sys.argv[1] in ('case_0','case_1','case_2'):do_case(int(sys.argv[1][-1]))
    else:raise SystemExit('unknown mode')
