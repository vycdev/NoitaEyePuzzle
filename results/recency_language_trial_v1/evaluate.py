"""Evaluate frozen candidates against saved constructed truth, without reselection."""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
BASE=ROOT/'results/recency_natural_plant_v1'
TRUTH=BASE/'recency_natural_plant_v1_TRUTH_SEPARATE_DO_NOT_SUPPLY.json'
TRUTH_SHA='acf467a516db53900e3d10dbf95f8f781011d0d14cc788e90b6286ff7bbad1d9'
FIXTURE=BASE/'recency_natural_plant_v1_SOLVER_INPUT.json'


def sha(raw):return hashlib.sha256(raw).hexdigest()


def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def objective(bodies,mapping,weights,a):
    counts=[0]*a;q=0.0;events=0
    for body in bodies:
        plain=[mapping[x] for x in body]
        for x in plain:counts[x]+=1
        events+=len(plain)
        for i in range(len(plain)-3):
            index=sum(plain[i+j]*a**(3-j) for j in range(4))
            q+=weights[index]
    h=-sum((n/events)*math.log(n/events) for n in counts if n)/math.log(a)
    return {'quad_sum':q,'normalized_entropy':h,'score':q*h,'used_classes':sum(n>0 for n in counts)}


def conflicts(bodies,mapping):
    errors=[]
    for bi,body in enumerate(bodies):
        prior={}
        for i,label in enumerate(body):
            cls=mapping[label]
            if cls in prior and prior[cls][1]==label:
                errors.append([bi,prior[cls][0],i,label])
            prior[cls]=(i,label)
    return errors


def assess(case,target,mapping,weights,reported_score):
    alphabet=case['alphabet'];a=len(alphabet);bodies=case['ciphertext_bodies']
    assert len(mapping)==83 and all(type(c)==int and 0<=c<a for c in mapping)
    true_key=[alphabet.index(c) for c in target['key_label_to_plain_character']]
    expected=target['plain_bodies']
    decoded=[''.join(alphabet[mapping[c]] for c in body) for body in bodies]
    assert [''.join(alphabet[true_key[c]] for c in body) for body in bodies]==expected
    actual_score=objective(bodies,mapping,weights,a)
    assert abs(actual_score['score']-reported_score)<=1e-8*max(1,abs(reported_score))
    true_score=objective(bodies,true_key,weights,a)
    assert not conflicts(bodies,true_key)
    wrong=conflicts(bodies,mapping)
    matched=sum(c==d for got,wanted in zip(decoded,expected) for c,d in zip(got,wanted))
    return {'events':914,'character_matches':matched,'character_accuracy':matched/914,
            'observed_key_entries':83,'exact_key_entries':sum(x==y for x,y in zip(mapping,true_key)),
            'exact_bodies':sum(got==want for got,want in zip(decoded,expected)),
            'per_body_character_matches':[sum(x==y for x,y in zip(got,want)) for got,want in zip(decoded,expected)],
            'all_text_and_key_exact':decoded==expected and mapping==true_key,
            'physical_conflicts':wrong,'physically_legal':not wrong,
            'candidate_objective':actual_score,'true_key_objective':true_score,
            'score_gap_to_known_key':true_score['score']-actual_score['score'],
            'decoded_bodies':decoded}


def main():
    selection=json.loads((OUT/'SELECTION.json').read_bytes())
    assert selection['status']=='FROZEN_BEFORE_KNOWN_ANSWER_EVALUATION'
    models=json.loads((OUT/'MODELS.json').read_bytes())
    baseline_paths=[OUT/('baseline_'+c['case_id']+'.json') for c in selection['selected']]
    assert all(json.loads(p.read_bytes())['status']=='COMPLETE' for p in baseline_paths)
    pins={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in
          [Path(__file__),OUT/'SELECTION.json',OUT/'MODELS.json',OUT/'BASELINE_STARTED.json',*baseline_paths]}
    for p in sorted((OUT/'runs').glob('*.json')):
        assert sha(p.read_bytes())==selection['runs'][p.name]
        pins[str(p.relative_to(ROOT))]=sha(p.read_bytes())
    save('EVALUATION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,
         'expected_truth_sha256':TRUTH_SHA,'scope':'Evaluate all fixed outcomes, preserve prior selection, no replacements or added seeds after truth.',
         'baseline_budget_note':'2.4million proposals per language versus 150000 constrained proposals per language; capability reference, not equal-budget performance comparison.'})
    save('EVALUATION_EXECUTION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat()})
    raw=TRUTH.read_bytes();assert sha(raw)==TRUTH_SHA
    truths=json.loads(raw)['cases']
    fixture_raw=FIXTURE.read_bytes();assert sha(fixture_raw)==models['fixture_sha256']
    cases=json.loads(fixture_raw)['cases']
    answers=[]
    for selected,case,target,model in zip(selection['selected'],cases,truths,models['cases']):
        case_id=case['case_id'];assert selected['case_id']==model['case_id']==case_id
        weight_raw=(OUT/model['weights_file']).read_bytes();assert sha(weight_raw)==model['weights_sha256']
        weights=[float(x) for x in weight_raw.split()]
        records=[]
        for record in selected['run_statuses']:
            r=json.loads((OUT/'runs'/f"{case_id}_{record['seed']}.json").read_bytes())
            assert r['status']=='COMPLETE_LEGAL'
            metrics=assess(case,target,r['candidate']['map'],weights,r['candidate']['score'])
            assert metrics['physically_legal']
            records.append({'seed':record['seed'],'selected':record['seed']==selected['selected_seed'],
                            'dpll_nodes':r['candidate']['dpll_nodes'],'accepted':r['candidate']['accepted_improvements'],
                            **metrics})
        baseline=json.loads((OUT/f'baseline_{case_id}.json').read_bytes())['candidate']
        baseline_metrics=assess(case,target,baseline['map'],weights,baseline['train_score'])
        answers.append({'case_id':case_id,'constrained_runs':records,
                        'baseline_selected':baseline_metrics})
    result={'status':'EVALUATED_FIXED_CANDIDATES','cases':answers,
            'constrained_complete_recovery':all(next(r for r in c['constrained_runs'] if r['selected'])['all_text_and_key_exact'] for c in answers),
            'baseline_complete_recovery':all(c['baseline_selected']['all_text_and_key_exact'] for c in answers),
            'scope':'Two constructed targets only. All eight bodies used for fitting, none held out. Train-only language weights from first60% of sources; target windows after80%. Repeated source phrases may overlap linguistically. No Eye test or plaintext.',
            'selection_unchanged':True,'threshold':'Exact full914characters and all83observed key entries',
            'budget_comparison':'Baseline has a larger fixed search budget and different moves; no equal-cost comparison.'}
    save('EVALUATION_RESULT.json',result)
    save('EVALUATION_COMPLETION.json',{'utc':datetime.now(timezone.utc).isoformat(),
         'status':result['status'],'result_sha256':sha((OUT/'EVALUATION_RESULT.json').read_bytes())})
    print(json.dumps({'constrained_complete_recovery':result['constrained_complete_recovery'],
         'baseline_complete_recovery':result['baseline_complete_recovery'],
         'cases':[{'case_id':c['case_id'],'constrained_selected':{k:next(r for r in c['constrained_runs'] if r['selected'])[k] for k in
                  ('character_matches','exact_key_entries','exact_bodies','candidate_objective','score_gap_to_known_key')},
                   'baseline':{k:c['baseline_selected'][k] for k in ('character_matches','exact_key_entries','exact_bodies','physically_legal','score_gap_to_known_key')}} for c in answers]}))


if __name__=='__main__':main()
