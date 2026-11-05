"""Frozen exposed joined-prose engineering/power cohort, without cribs."""
from lr1090_solver import *
from lr1090_controls import literal

def prepare():
    clock('engineering_power_freeze_before')
    assert read(R/'CONTROLS1090.json')['status']=='PASS_ALGEBRAIC'
    assert not(R/'ARM_FREEZE1090.json').exists()
    props=read(OLD/'PROPOSALS1086.json');row=next(r for r in props['rows']if r['recipe']=='BANK1');inputs=[];m=recipe('BANK1')
    training=set(read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')['training_ids'])
    for i,case in enumerate(row['cases']):
        assert case['book']not in training
        path=ROOT/case['artifact']['path'];assert sha(path)==case['artifact']['sha256']
        x=read(path);ip=G/f'inputs/BANK1_exposed_plant{i}.json';write(ip,dict(recipe=m,ciphertext=x['ciphertext']))
        inputs.append(dict(kind='plant',case=i,input=pin(ip),exposed_parent=case['artifact'],book=case['book'],seed=case['seed']))
    for i in range(2):
        path=OLDG/f'inputs/power_BANK1_null{i}.json';ip=G/f'inputs/BANK1_strict_null{i}.json'
        x=read(path);write(ip,dict(recipe=m,ciphertext=x['ciphertext']))
        inputs.append(dict(kind='null',case=i,input=pin(ip),historical_input=pin(path),parent=inputs[i]['input'],book=inputs[i]['book'],certificate=pin(OLD/f'BANK1_power_NULLCERT{i}_1086.json')))
    write(R/'ENGINEERING_INPUT_SEAL1090.json',dict(rows=inputs,exposed_development=True,fresh_plants=0,book_disjoint_from_selector=True,before_calls=True,solver_inputs_contain_only_recipe_and_ciphertext=True))
    write(R/'ARM_FREEZE1090.json',dict(before_any_fresh_plant=True,arms=['A','B'],arm_A='Global certified best-first over source letters in breadth-ready order of the shared nine-body ciphertext trie. CP presolve domains and exact Hall matching; factor-admissible SELECTOR1076 upper bound; top five full plaintext classes; strict bound certificate or CAPPED.',arm_B='Width32 action-history beam in breadth-ready trie order; optimistic frozen language-factor ranking; completed histories passed to exact supplied-action circuit for naming and full plaintext-class enumeration. Heuristic results have no top-K certificate.',cap_seconds=600,root_exact_feasibility_probe_seconds=15,node_presolve_seconds=.4,beam_width=32,K=5,source=pin(ROOT/'scripts/lr1090_solver.py'),circuit=pin(CP_SOURCE),circuit_builder_sha256=hashlib.sha256(builder.encode()).hexdigest(),selector=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')['table'],bound_pin=pin(ROOT/'scripts/bf1080_search.cpp'),budget_pin=pin(ROOT/'results/best_first_1080_20261105/SEARCH_BUDGET1080.json'),bound_choice='1080 initial independent-factor bound with4096fallback/upward sums and roundoff slack; optional tighter body-DP disabled.',soft_hint='OFF; no detected passage constrains any plaintext or legality.',source_law='1085joined-prose plants already exposed by1086; no random-rank recovery engineering or opening-template menu.',null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),null_requirement='Conservatively require exact EMPTY, stronger than empty or unreadable.',qualification=pin(R/'CONTROLS1090.json'),inputs=pin(R/'ENGINEERING_INPUT_SEAL1090.json'),engineering_rule='Planted full plaintext class must appear in the returned top5 on each exposed parent. Cohort evaluated only after all12outputs are sealed. Any failed required control means FAILED_CONTROL and no new scientific calls.',power_rule='Same12calls also supply the requested exposed BANK1 power check without repeat: >=2/4 selected top-ranked outputs >=98% with constructive equivalence; both strict nulls exact EMPTY. Otherwise LR_WALL; no fresh plants.',recipes=['BANK1','PORT7','TOPDECK','PORT10','BANK2','H27'],recipe_gate_limit=3,owner_rule=read(R/'PINS1090.json')['owner_rule'],maximum_numerical_processes=2,threads_per_process=1,cohort_execution='Four null calls serially, then four plant calls per arm in two single-worker child processes. No grading or tuning during calls.',seed_range='1090xxxxxx; existing1086exposed parents and strict nulls reused exactly, no new seed draw yet.'))
    clock('engineering_power_frozen',plant_inputs=4,null_inputs=2)
    checkpoint('freeze both language arms and exposed twelve call cohort')

def run(kind,arm=None):
    freeze=read(R/'ARM_FREEZE1090.json');assert sha(ROOT/freeze['source']['path'])==freeze['source']['sha256']
    rows=read(R/'ENGINEERING_INPUT_SEAL1090.json')['rows'];calls=[]
    for aa in (['A','B']if kind=='null'else[arm]):
        for row in [r for r in rows if r['kind']==kind]:
            assert clock('engineering_call_budget',arm=aa,kind=kind,case=row['case'])+600<4800,'80minute power deadline'
            path=ROOT/row['input']['path'];assert sha(path)==row['input']['sha256'];x=read(path)
            o,call=solve(x['recipe'],x['ciphertext'],f'power_{aa}_{kind}{row["case"]}',aa,cap=freeze['cap_seconds'],beam_width=freeze['beam_width'])
            calls.append(dict(arm=aa,kind=kind,case=row['case'],call=call))
            dest=R/(f'POWER_CALLS_{arm}1090.json'if kind=='plant'else'POWER_NULL_CALLS1090.json');write(dest,dict(rows=calls,exposed=True,no_grading=True))

def seal():
    rows=[]
    for name in ['POWER_NULL_CALLS1090.json','POWER_CALLS_A1090.json','POWER_CALLS_B1090.json']:rows+=read(R/name)['rows']
    assert len(rows)==12
    for r in rows:
        for key in ['input','output','trace']:
            p=r['call'][key];assert sha(ROOT/p['path'])==p['sha256']
    write(R/'ENGINEERING_OUTPUT_SEAL1090.json',dict(rows=rows,before_evaluation=True,development_already_exposed=True,fresh_gate_credit=0,freeze=pin(R/'ARM_FREEZE1090.json')))
    clock('stage1_engineering_outputs_sealed',calls=12);checkpoint('seal complete exposed outputs before separate evaluation')

def anatomy(c,truth,h,o):
    vals={v:a for path,row in zip(c.paths,truth)for v,a in zip(path,row)}
    target=[vals[v]if o['arm']=='A'else h[vals[v]]for v in (c.order if o['arm']=='A'else c.action_order)]
    def trueprefix(p):return list(p)==target[:len(p)]
    traces=[json.loads(s)for s in (ROOT/o['trace']['path']).read_text().splitlines()]
    longest=max([len(t['prefix'])for t in traces if 'prefix'in t and trueprefix(t['prefix'])]+[0])
    current=sorted(o['frontier'],key=lambda x:(-x['upper'],x.get('serial',0)))
    front=[dict(rank=i+1,depth=len(x['prefix']),upper=x['upper'])for i,x in enumerate(current)if trueprefix(x['prefix'])]
    lost=None
    for event in traces:
        if event['event']=='beam_selection':
            for x in event['states']:
                if trueprefix(x['prefix'])and not x['retained']:
                    lost=dict(depth=len(x['prefix']),rank=x['rank'],upper=x['upper']);break
        if lost:break
    truthscore=Language().score(truth);best=o['witnesses'][0]['score']if o['witnesses']else None
    return dict(longest_expanded_true_prefix=longest,true_prefix_on_saved_frontier=front,true_prefix_pending=o['pending']is not None and trueprefix(o['pending']['prefix']),first_true_beam_elimination=lost,true_prefix_not_observed_leaving=lost is None,search_depth=o['max_depth'],search_variables=o['search_variables'],visited_circuit_surviving_prefix_counts_by_depth=o['accepted_prefix_counts_by_depth'],prefix_counts_scope='Circuit/Hall survivors visited, not an exhaustive count of globally extendable legal prefixes.',planted_selector_score=truthscore,best_emitted_legal_score=best,planted_minus_best_emitted_legal=None if best is None else truthscore-best,frontier_bound_minus_planted=None if o['frontier_upper']is None else o['frontier_upper']-truthscore)

def grade():
    clock('engineering_power_grade_before');seal=read(R/'ENGINEERING_OUTPUT_SEAL1090.json');rows=read(R/'ENGINEERING_INPUT_SEAL1090.json')['rows'];reports=[]
    for arm in ['A','B']:
        plants=[];nulls=[]
        for r in [r for r in seal['rows']if r['arm']==arm]:
            row=next(z for z in rows if z['kind']==r['kind']and z['case']==r['case']);inp=read(ROOT/row['input']['path']);o=read(ROOT/r['call']['output']['path']);ct=inp['ciphertext'];m=inp['recipe']
            if r['kind']=='null':
                nulls.append(dict(case=r['case'],status=o['status'],classes=len(o['witnesses']),silent=o['status']=='EMPTY'));continue
            saved=read(ROOT/row['exposed_parent']['path']);truth=saved['plaintext'];h=saved['classmap'];assert literal(m,truth,saved['naming'],h)==ct
            assert all(literal(m,w['text'],w['naming'],w['classmap'])==ct for w in o['witnesses'])
            correct=[sum(a==b for a,b in zip(sum(truth,[]),sum(w['text'],[])))for w in o['witnesses']]
            exact_rank=next((i+1 for i,w in enumerate(o['witnesses'])if w['text']==truth),None)
            pass98=bool(correct)and correct[0]>=math.ceil(.98*sum(map(len,truth)))
            equivalence=[]
            if o['witnesses']:
                w=o['witnesses'][0];equivalence=[dict(body=b,offset=t,planted=a,selected=z)for b,(rr,ss)in enumerate(zip(truth,w['text']))for t,(a,z)in enumerate(zip(rr,ss))if a!=z]
                ep=G/f'outputs/equivalence_{arm}_{r["case"]}.json';write(ep,dict(planted_key=dict(naming=saved['naming'],classmap=h),selected_key=dict(naming=w['naming'],classmap=w['classmap']),all_body_reencrypts=True,residuals=equivalence,ciphertext=row['input']))
            an=anatomy(Circuit(m,ct),truth,h,o)
            plants.append(dict(case=r['case'],status=o['status'],classes=len(o['witnesses']),correct_by_rank=correct,planted_exact_rank=exact_rank,engineering_pass=exact_rank is not None,power_pass98=pass98,constructive_equivalence=not equivalence or bool(o['witnesses']),anatomy=an,output=r['call']['output']))
        count=sum(p['power_pass98']for p in plants);ctrl=all(p['engineering_pass']for p in plants);silent=all(n['silent']for n in nulls)
        reports.append(dict(arm=arm,engineering_passes=sum(p['engineering_pass']for p in plants),engineering_status='PASS'if ctrl else'FAILED_CONTROL',power_passes=count,power_status='POWER_PASS'if count>=2 and silent else'LR_WALL',nulls_silent=silent,plants=sorted(plants,key=lambda p:p['case']),nulls=nulls))
    blocked=any(r['engineering_status']!='PASS'or r['power_status']!='POWER_PASS'for r in reports)
    overall='FAILED_CONTROL'if any(r['engineering_status']=='FAILED_CONTROL'for r in reports)else'LR_WALL'if blocked else'READY_FOR_FRESH_PILOT'
    write(R/'POWER1090.json',dict(status=overall,arms=reports,all_outputs_sealed_before_grade=True,strict_nulls=4,fresh_plants=0,gate_credit=0,eye_read_hash_fit=0,anatomy_is_posthoc_not_a_new_selector=True))
    if blocked:
        write(R/'STOP1090.json',dict(status=overall,external_or_rule_blocker='Owner/orchestrator instruction: FAILED_CONTROL stops the step; power requires >=2/4 at98% plus certified equivalence and silent nulls before fresh plants.',recipes=[dict(recipe=name,pilot='NOT_RUN_REQUIRED_CONTROL_OR_POWER_FAILED',gate='NOT_RUN',eye='NOT_AUTHORIZED',eye_classes=None,eye_nulls='NOT_RUN')for name in read(R/'ARM_FREEZE1090.json')['recipes']],better_arm_frozen=None,no_fresh_plants_generated=True))
    clock('stage1_and_power_complete',status=overall,results=[dict(arm=r['arm'],engineering=r['engineering_passes'],power=r['power_passes'])for r in reports]);checkpoint('record exposed engineering and power outcome with wall anatomy')
    print(canon(dict(status=overall,arms=[dict(arm=r['arm'],engineering=r['engineering_passes'],power=r['power_passes'],nulls=r['nulls'])for r in reports])),flush=True)

if __name__=='__main__':
    command=sys.argv[1]
    if command=='prepare':prepare()
    elif command=='nulls':run('null')
    elif command=='worker':run('plant',sys.argv[2])
    elif command=='seal':seal()
    elif command=='grade':grade()
    else:raise ValueError(command)
