"""Checkpoint integrity and selection review; saved results only."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
TRIAL=ROOT/'results/recency_language_trial_v1'


def sha(raw):return hashlib.sha256(raw).hexdigest()


def read(path):return json.loads(path.read_bytes())


def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def main():
    paths=[TRIAL/name for name in ('RUN_STARTED.json','BASELINE_STARTED.json','SELECTION.json',
           'EVALUATION_STARTED.json','EVALUATION_RESULT.json','EVALUATION_COMPLETION.json')]
    paths+=[ROOT/'results/recency_recovery_audit_v1/AUDIT_RESULT.json',
            ROOT/'results/recency_recovery_audit_v1/AUDIT_INPUT_PINS.json',OUT/'OFFSET_REVIEW_RESULT.json']
    save('REVIEW_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),
         'source_sha256':sha(Path(__file__).read_bytes()),
         'pins':{p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in paths},
         'scope':'Saved output, protocol, source and selection integrity only. No Eye or reference corpus input.'})
    run=read(TRIAL/'RUN_STARTED.json');baseline=read(TRIAL/'BASELINE_STARTED.json')
    for protocol in (run,baseline,read(TRIAL/'EVALUATION_STARTED.json')):
        for path,digest in protocol['pins'].items():assert sha((ROOT/path).read_bytes())==digest,path
    selection=read(TRIAL/'SELECTION.json');evaluation=read(TRIAL/'EVALUATION_RESULT.json')
    assert read(TRIAL/'EVALUATION_COMPLETION.json')['result_sha256']==sha((TRIAL/'EVALUATION_RESULT.json').read_bytes())
    independent=read(ROOT/'results/recency_recovery_audit_v1/AUDIT_RESULT.json')
    assert independent['run_count']==6 and independent['all_maps_physically_legal'] and independent['all_objectives_match'] and independent['all_input_limits_ok']
    assert independent['input_pins_sha256']==sha((ROOT/'results/recency_recovery_audit_v1/AUDIT_INPUT_PINS.json').read_bytes())
    selected_rows=[]
    for selected,metrics,expected_chars,expected_keys,baseline_chars in zip(selection['selected'],evaluation['cases'],[131,191],[10,14],[912,913]):
        cid=selected['case_id'];assert metrics['case_id']==cid
        all_runs=[]
        for seed in run['seeds'][cid]:
            filename=f'{cid}_{seed}.json';raw=(TRIAL/'runs'/filename).read_bytes()
            assert sha(raw)==selection['runs'][filename]
            outcome=json.loads(raw);assert outcome['status']=='COMPLETE_LEGAL'
            assert outcome['candidate']['proposals_completed']==50000
            assert outcome['candidate']['dpll_nodes']<=500000
            all_runs.append(outcome)
        best=max(all_runs,key=lambda r:r['candidate']['score'])
        assert best['seed']==selected['selected_seed'] and best['candidate']==selected['candidate']
        scored=next(r for r in metrics['constrained_runs'] if r['selected'])
        assert scored['seed']==selected['selected_seed']
        assert scored['character_matches']==expected_chars and scored['exact_key_entries']==expected_keys
        assert scored['score_gap_to_known_key']>0 and scored['physically_legal']
        unconstrained=read(TRIAL/f'baseline_{cid}.json')['candidate']
        winner=max(unconstrained['restart_results'],key=lambda r:r['train_score'])
        assert winner['map']==unconstrained['map'] and winner['train_score']==unconstrained['train_score']
        reference=metrics['baseline_selected']
        assert reference['character_matches']==baseline_chars and reference['exact_key_entries']==82
        assert reference['physically_legal'] and reference['score_gap_to_known_key']<0
        selected_rows.append({'case_id':cid,'constrained_characters':expected_chars,'constrained_key_entries':expected_keys,
                              'baseline_characters':baseline_chars,'baseline_key_entries':82,
                              'baseline_wrong_key_score_advantage':-reference['score_gap_to_known_key'],
                              'constrained_score_gap_to_true_key':scored['score_gap_to_known_key']})
    assert not evaluation['constrained_complete_recovery'] and not evaluation['baseline_complete_recovery']
    offset=read(OUT/'OFFSET_REVIEW_RESULT.json');assert offset['status']=='PASS_SYNTHETIC_ONLY'
    result={'status':'PASS_PROGRESS_UNSOLVED','previous_goal_turn':'PROGRESS',
            'recovery':selected_rows,'selection_frozen_and_unchanged':True,
            'all_six_maps_physically_valid_and_independent_objectives_match':True,
            'full_recovery_gate':'FAILED_FOR_BOTH_SELECTED_METHODS',
            'interpretation':'The greedy legal-only search is far below an available correct-key score. Separately, a larger-budget existing solver finds legal wrong maps above the true-key score, so the unchanged objective cannot prefer the correct keys over those counterexamples.',
            'budget_limit':'Different proposal budgets:150000constrained versus2400000baseline perlanguage; not an equal-cost comparison.',
            'offset_decision':'Stop pair-only top4body-offset screen after synthetic discrimination failure; no Eye run.',
            'provenance':['Solver inputs contain only sanitized ciphertext and weights trained on first60%of normalized reference sources. All8constructed cipher bodies are fitted; no withheld-body claim.',
                          'Native solver v1 is frozen for all6trials. Later accounting repair attempt02 is controls-only and was not substituted into this trial.',
                          'Initial independent legality evaluator wrongly tested plaintext adjacency; preservedv1 is invalid. Correctedv2 uses class-specific ciphertext memory and passes29484oracle cases.',
                          'Public research pages contain derived all-nine facts and report no complete decoder; those summaries are not an untouched validation set. No raw ninth was read.'],
            'new_eye_input_access':False,'eye_plaintext_or_key':False,'all_nine_decoder':False,
            'next':'Define better exploration plus a text objective/candidate-uncertainty rule that can distinguish rare-symbol errors. Freeze fresh controls before reading their known answers. Do not rerun the unchanged greedy menu or weak offset screen.'}
    save('REVIEW_RESULT.json',result)
    save('REVIEW_COMPLETION.json',{'utc':datetime.now(timezone.utc).isoformat(),'status':result['status'],
          'result_sha256':sha((OUT/'REVIEW_RESULT.json').read_bytes())})
    print(json.dumps({'status':result['status'],'recovery':selected_rows,'new_eye_input_access':False}))


if __name__=='__main__':main()
