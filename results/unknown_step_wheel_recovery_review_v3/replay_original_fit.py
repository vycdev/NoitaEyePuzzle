import ast, hashlib, importlib.util, json, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
P=ROOT/'results/unknown_step_wheel_recovery_v1'
SOURCE=P/'recover.py'; MENU=P/'menu.json'
EXPECTED_SOURCE='1e7f422563ec7a43beb62da53519f2a3dc21a35dba5e78aaf1afaf77b8494149'
EXPECTED_MENU='58c8d8fb944226b859083a27a5fe12d604fdc05917aa538039468d34960f733b'
M=83; EXPECTED_LENGTHS=[115,115,114,114,114,114,114,114]


def is_interval(q):
    if len(q)==M: return True
    return any(all((start+j)%M in q for j in range(len(q))) for start in range(M))


def source_interface_check(text):
    tree=ast.parse(text)
    fit=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='fit')
    args=[a.arg for a in fit.args.args]
    assert args==['streams','k']
    fit_names={n.id for n in ast.walk(fit) if isinstance(n,ast.Name)}
    assert not fit_names.intersection({'planted_x','planted_Q','withheld','truth','plant'})
    main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    calls=[n for n in ast.walk(main) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='fit']
    assert len(calls)==1 and len(calls[0].args)==2
    return {'fit_parameters':args,'fit_calls':1,'fit_call_argument_count':2,
            'fixed_optimizer_seed':314159265,'fit_has_no_planted_truth_or_withheld_names':True}


def direct_coverage(x,q,streams):
    edges=[(u,v) for body in streams for u,v in zip(body,body[1:])]
    count=sum((x[v]-x[u])%M in q for u,v in edges)
    return {'covered':count,'total':len(edges),'fraction':count/len(edges) if edges else 1.0}


def main():
    total_start=time.monotonic()
    source_raw=SOURCE.read_bytes(); menu_raw=MENU.read_bytes()
    source_sha=hashlib.sha256(source_raw).hexdigest(); menu_sha=hashlib.sha256(menu_raw).hexdigest()
    assert source_sha==EXPECTED_SOURCE and menu_sha==EXPECTED_MENU
    interface=source_interface_check(source_raw.decode('utf-8-sig'))
    spec=importlib.util.spec_from_file_location('frozen_recovery_source',SOURCE)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    optimizer_inputs=json.loads((P/'optimizer_inputs.json').read_text(encoding='utf-8'))
    truth=json.loads((P/'truth_and_withheld.json').read_text(encoding='utf-8'))
    result=json.loads((P/'result.json').read_text(encoding='utf-8'))
    completion=json.loads((P/'COMPLETION.json').read_text(encoding='utf-8'))
    assert len(optimizer_inputs)==len(truth)==len(result['cases'])==2 and completion['actual_input_access'] is False
    assert result['scope'].startswith('synthetic only')
    comparisons=[]
    for i,(opt,plant,reported) in enumerate(zip(optimizer_inputs,truth,result['cases'])):
        seed=opt['seed_label']; train=opt['training_streams']; x=plant['planted_x']; q=set(plant['planted_Q']); held=plant['withheld_stream']
        assert seed==plant['seed']==reported['seed'] and opt['k']==reported['Q_size']==27
        assert len(x)==M and sorted(x)==list(range(M))
        assert len(q)==27 and 0 not in q and len(q)==len(plant['planted_Q']) and not is_interval(q)
        assert len(train)==8 and [len(b) for b in train]==EXPECTED_LENGTHS and train==plant['training_streams']
        assert len(held)==114 and all(0<=z<M for b in train for z in b) and all(0<=z<M for z in held)
        planted_train=direct_coverage(x,q,train); planted_hold=direct_coverage(x,q,[held])
        assert planted_train==reported['planted_control_training_coverage']
        assert planted_hold==reported['planted_control_withheld_coverage']
        # Exactly one original-settings call per unchanged training input; no withheld/truth passed.
        case_start=time.monotonic()
        fitted=module.fit([list(body) for body in train],27)
        fit_seconds=round(time.monotonic()-case_start,3)
        key=fitted.pop('key')
        learned=set(module.learned_steps(key,train,27))
        learned_train=module.edge_coverage(key,learned,train)
        learned_hold=module.edge_coverage(key,learned,[held])
        affine=module.affine_equivalent(key,x)
        comparisons.append({'seed':seed,'fit_seconds':fit_seconds,
          'reported_training_uncovered':reported['optimizer_training_uncovered'],
          'replayed_training_uncovered':fitted['training_uncovered'],
          'reported_best_initial_uncovered':reported['optimizer_best_initial_uncovered'],
          'replayed_best_initial_uncovered':fitted['best_random_start_uncovered'],
          'reported_learned_key_holdout':reported['learned_key_holdout_step_coverage'],
          'replayed_learned_key_holdout':learned_hold,
          'reported_affine_equivalent':reported['affine_equivalent_key_recovered'],
          'replayed_affine_equivalent':affine,
          'reported_optimizer_budget':reported['optimizer_budget'],
          'replayed_optimizer_budget':{k:fitted[k] for k in ('accepted_swaps','proposed_swaps','fixed_restart_count','fixed_swaps_per_restart')},
          'learned_key_training_coverage':learned_train,
          'planted_training_coverage':planted_train,'planted_withheld_coverage':planted_hold,
          'fitted_key':key,'learned_steps':sorted(learned)})
        replay_path=Path(__file__).parent/f'case_{i}_replay.json'
        replay_path.write_text(json.dumps(comparisons[-1],indent=2)+'\n',encoding='utf-8')
        assert fitted['training_uncovered']==reported['optimizer_training_uncovered']
        assert fitted['best_random_start_uncovered']==reported['optimizer_best_initial_uncovered']
        assert learned_hold==reported['learned_key_holdout_step_coverage']
        assert affine==reported['affine_equivalent_key_recovered']
        assert comparisons[-1]['replayed_optimizer_budget']==reported['optimizer_budget']
    total_seconds=round(time.monotonic()-total_start,3)
    all_match=(len(comparisons)==2)
    outcome={'status':'UNKNOWN' if not all_match else 'PASS','disposition':'NOT_READY_FOR_ACTUAL',
      'producer_source_sha256':source_sha,'menu_sha256':menu_sha,
      'optimizer_inputs_sha256':hashlib.sha256((P/'optimizer_inputs.json').read_bytes()).hexdigest(),
      'truth_and_withheld_sha256':hashlib.sha256((P/'truth_and_withheld.json').read_bytes()).hexdigest(),
      'result_sha256':hashlib.sha256((P/'result.json').read_bytes()).hexdigest(),
      'scope':'Synthetic calibration only. No actual input, raw body, ninth message, archive, or corpus accessed. Exact original fit called once per unchanged case; no tuning.',
      'source_review':interface,'elapsed_seconds':total_seconds,'replay_cases':comparisons,
      'assessment':'The fixed-budget heuristic is independently replayable and its planted controls are valid. Its failure to recover these two known arbitrary-Q keys is UNKNOWN calibration, not evidence against the arbitrary-Q wheel model. Actual-data use is not justified by failed recovery.',
      'limits':'Replay validates deterministic output for the same optimizer implementation, not solver competence. No new plant or optimization settings were tested.'}
    (Path(__file__).parent/'review.json').write_text(json.dumps(outcome,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':outcome['status'],'cases':len(comparisons),'elapsed_seconds':total_seconds,
      'affine_equivalent':[x['replayed_affine_equivalent']['equivalent'] for x in comparisons],
      'holdout':[x['replayed_learned_key_holdout']['covered'] for x in comparisons]}))

if __name__=='__main__': main()

