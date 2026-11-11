"""Compact TIECORE hand-off, independently replayed scoring and closeout."""
from tk1310_calibrate import *
import inspect

def load_rows(stage):
    p=G/f'{stage}.jsonl'
    return [json.loads(s) for s in p.read_text().splitlines()] if p.exists() else []

def validate_and_finish():
    clock('stage4_before');pilot=read(R/'PILOT.json');main=read(R/'MAIN.json') if (R/'MAIN.json').exists() else None
    assert not pilot['gate_passed'] or main is not None or (R/'STAGE3_BLOCK.json').exists(),'MAIN_REQUIRED_AFTER_PILOT_PASS'
    stage='main' if main is not None else 'pilot';rows=load_rows(stage);cal=main or pilot
    p=read(R/'PROTOCOL.json')
    for f in p['code_pins']:assert pin(ROOT/f['path'])==f
    seals=[json.loads(s) for s in (G/f'{stage}_seals.jsonl').read_text().splitlines()]
    assert len(seals)==len(rows)
    for r,s in zip(rows,seals):assert s==dict(seed=r['seed'],law=r['law'],pipeline=r['pipeline'])
    fresh=aggregate(rows)
    assert all(fresh[k]==cal[k] for k in ('plants','arms','pooled'))
    # Source/key rebuilding is independent of the prior live packets, which
    # were discarded. Replay the first packet in every arm and both sources.
    corpus=corpora();replays=[]
    for law,lang,model in itertools.product(LAWS_USED,('en','fi'),('P','T')):
        r=next((r for r in rows if (r['law'],r['language'],r['source'])==(law,lang,model)),None)
        if not r or 'rules' not in r:continue
        solver,answer=packet(law,lang,model,r['seed'],corpus,r['index']%2,q=.5)
        rt=roundtrip(solver,answer)
        # Recompute an entire blind repair run, not a supplied planted branch.
        plant_id=(stage=='main')*1000000+r['index']*12+list(itertools.product(('en','fi'),('P','T'),LAWS_USED)).index((lang,model,law))
        # A timed list is reproducible by enumerating its recorded first K
        # alternatives. The larger REPLAY budget is verification only; it
        # never changes/regrades the original timed calibration receipt.
        source=inspect.getsource(blind).replace('def blind(ct,plant_id):','def replay_blind(ct,plant_id):').replace('cap=20,enumerate_cap=5000','cap=120,enumerate_cap=REPLAY_COUNT')
        ns=dict(globals(),REPLAY_COUNT=r['pipeline']['alternatives'])
        exec(compile(source,'tk1310_replay_blind','exec'),ns)
        out,partitions,ws=ns['replay_blind'](solver['ciphertext'],plant_id)
        complete=r['pipeline']['enumeration']=='COMPLETE'
        assert out['blind_sha256']==r['pipeline']['blind_sha256'] and out['alternatives_sha256']==r['pipeline']['alternatives_sha256']
        for rule,groups in partitions.items():
            # Independent O(class-size^2) counting without allpairs().
            pair_count=wrong=0
            for group in groups:
                for a,b in itertools.combinations(group,2):
                    pair_count+=1;wrong+=answer['plaintext'][a[0]][a[1]]!=answer['plaintext'][b[0]][b[1]]
            v=r['rules'][rule]
            assert pair_count==v['tied_pairs'] and wrong==v['wrong_pairs'] and len(groups)==v['free_classes']
            assert independent(solver['ciphertext'],[],edges_of(groups))['survives']
        replays.append(dict(law=law,language=lang,source=model,original_enumeration=r['pipeline']['enumeration'],
                            bit_exact_blind_and_independent_scoring=True,first_K_replay=r['pipeline']['alternatives'],repeat_enumeration=out['enumeration'],
                            original_caps_not_regraded=True,**rt))
        clock('stage4_replay_checkpoint',completed=len(replays))
    passing=[]
    if main:
        for rule in RULES:
            if all(a['successful']==a['total'] and a['rules'][rule]['enumeration_caps']==0 and a['rules'][rule]['zero_wrong_share']>=.95 for a in main['arms']):passing.append(rule)
    # The all-repair core is the mandated fallback. Capped lists never earn a
    # claim of certification over all repairs or a success-rule pass.
    best=passing[0] if passing else 'b_intersection'
    s3=read(R/'EYE_S3.json');geo=geometry()['S3']
    if best=='b_intersection':classes=s3['core_classes'];scope='All940 S3 optima; complete exact intersection'
    elif best=='a_selected':classes=geo['classes'];scope='1267/1279 selected S3 optimum'
    else:
        br=read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']['S3']
        e=random.Random(1310039999999).choice(br['optimal_edit_sets']);classes=build(br['original_windows'],br['background'],e);scope='Frozen uniform S3 optimum, seed1310039999999'
    features=collections.defaultdict(lambda:[0,0])
    for r in rows:
        for rule,v in r.get('rules',{}).items():
            for k,(n,w) in v.get('features',{}).items():
                features[f'{rule}|{k}'][0]+=n;features[f'{rule}|{k}'][1]+=w
    feature_rows=[dict(rule=k.split('|')[0],feature=k.split('|')[1],bin=k.split('|')[2],pairs=n,wrong=w,wrong_fraction=w/n) for k,(n,w) in sorted(features.items())]
    dump('FEATURES',dict(rows=feature_rows,scope='Descriptive pooled dependent pair counts; synthetic puncture locations are used only after sealing. No independent-pair confidence intervals or fitted predictor.'))
    rates=json.loads(json.dumps(cal['pooled']))
    uncapped=aggregate([r for r in rows if r['pipeline']['status']=='EXACT_MINIMUM' and not r['pipeline'].get('enumeration_capped',False)])
    for v in uncapped['pooled'].values():v['working_binomial95']=v.pop('zero_wrong95')
    dump('UNCAPPED',dict(**uncapped,scope='Descriptive conditional subset whose timed enumeration finished completely; runtime selection prevents unconditional population transfer.'))
    for rule,v in rates.items():
        aa=[a['rules'][rule] for a in cal['arms'] if rule in a['rules']];alpha=.05/max(1,len(aa));lo=hi=0.
        for a in aa:
            k,n=a['zero_wrong'],a['n'];weight=n/v['n']
            lo+=weight*(0. if not k else float(beta.ppf(alpha/2,k,n-k+1)))
            hi+=weight*(1. if k==n else float(beta.ppf(1-alpha/2,k+1,n-k)))
        v['working_binomial95_from_original_summary']=v.pop('zero_wrong95')
        v['zero_wrong95']=[lo,hi]
    dump('INTERVAL_SCOPE',dict(per_arm='Marginal exact Clopper-Pearson95 within each law/language/source; not simultaneous across arms/rules.',
        pooled='Shared sources across laws and heterogeneous arms prohibit claiming the naive pooled CP as exact. TIE_CORE uses a weighted average of per-arm Bonferroni(.05/12) CP bounds, conservative95 without cross-arm independence. Original PILOT/MAIN pooled CP fields are working summaries only and are preserved.',rates=rates))
    handoff=dict(version='tiecore1310-v1',coordinates='zero-based body clocks, published marker removed',body_order=NAMES,lengths=L,
                 rule=best,scope=scope,stage3_success=bool(passing),passing_rules=passing,
                 fallback_reason=None if passing else 'No rule meets>=95% zero-wrong plants in every calibrated arm with uncapped complete enumeration.',
                 classes=classes,**summary(classes),tie_set=edges_of(classes),tie_set_encoding='Spanning equalities; class list defines all transitive unordered pairs.',
                 class_indexing='Zero-based index in this class list; remap other hand-offs by position coordinates, never reuse1279 class numbers.',
                 eye_core_check=check_core(eye(),classes),selected_branch_free_classes=651,free_class_cost_vs1279=len(classes)-651,
                 calibration_stage=stage,calibration_plants=len(rows),per_rule_rates=rates,per_arm_rates=cal['arms'],
                 per_rule_uncapped_rates=uncapped['pooled'],uncapped_scope='Descriptive complete-enumeration subset; conditional on runtime completion, not an unbiased unconditional rate.',
                 interval_scope=pin(R/'INTERVAL_SCOPE.json'),
                 all_minimum_scope_warning='The Eye S3 core is exhaustive. Plant cores from capped lists are explicitly listed-only, included in descriptive rates and excluded from success credit. U common core is only over the saved5000 list.',
                 solver_instruction='Use this conditional S3 tie set for copies-only comparisons and the frozen Eye run only after the standing synthetic recovery gate authorizes that run. Treat these as source hypotheses; no key or named letters have been recovered.',
                 reliability='Minimum chart repair and even the intersection do not authenticate hidden-letter equality; measured wrong-tie rates accompany this hypothesis.',
                 no_eye_key_fit=True,no_readable_eye_text=True,recovery_gate_credit=0)
    dump('TIE_CORE',handoff)
    guards={}
    for tag in ('S3','U'):
        e=read(R/f'EYE_{tag}.json')
        guards[tag]=dict(union_is_transitive=e['union_is_transitive'],union_classes=e['union_graph_components'],
                         diagnostic_chart=independent(eye(),[],edges_of(e['union_graph_classes'])),
                         used_as_hard_ties=False,reason='Existential ties from mutually alternative repairs are not a joint source hypothesis.')
    dump('UNION_GUARD',guards)
    verification=dict(passed=True,frozen_pins_match=True,sealed_outputs=len(seals),independent_summary_and_binomial_replay=True,
                      source_key_roundtrips_and_complete_blind_replays=replays,core_check=handoff['eye_core_check'],
                      no_eye_decoder=True,no_eye_key_fit=True)
    dump('VERIFICATION',verification)
    dump('SUMMARY',dict(stage0=read(R/'STAGE0.json'),stage1=read(R/'STAGE1.json'),pilot=pilot,
                        main=main,selected_rule=best,passing_rules=passing,eye_free_classes=len(classes),free_class_cost=len(classes)-651))
    clock('stage4_checkpoint',rule=best,free_classes=len(classes),calibration_plants=len(rows),passing_rules=passing)

if __name__=='__main__':validate_and_finish()
