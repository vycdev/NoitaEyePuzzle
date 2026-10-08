"""Post-answer, four-case decomposition only; never searches or modifies selections."""
import hashlib,importlib.util,json,math,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
OUT=pathlib.Path(__file__).resolve().parent
TRIAL=ROOT/'results/recency_legal_seed_design_v1/attempt_06'
def sha(b):return hashlib.sha256(b).hexdigest()
def loadj(p):return json.loads(p.read_bytes())
def independent_legal(bodies,m):
    # Independently replay each body chronologically, tracking last cipher label
    # seen within each selected plaintext-character stream.
    violations=[]
    for bi,body in enumerate(bodies):
        last={}
        for pos,q in enumerate(body):
            c=m[q]
            if last.get(c)==q:violations.append({'body_index':bi,'position':pos,'cipher_label':q,'plain_index':c})
            last[c]=q
    return not violations,violations
def main():
    menu=loadj(OUT/'DIAGNOSTIC_MENU.json');freeze=loadj(OUT/'DIAGNOSTIC_FREEZE.json');receipt=loadj(OUT/'EXECUTION.json')
    assert receipt['status']=='EXECUTION_AUTHORIZED_BY_DIAGNOSTIC_MENU' and receipt['input_opened'] is False and receipt['truth_opened'] is False
    assert sha((OUT/'DIAGNOSTIC_MENU.json').read_bytes())==freeze['menu_sha256']==receipt['menu_sha256']
    assert sha((OUT/'DIAGNOSTIC_FREEZE.json').read_bytes())==receipt['freeze_sha256']
    for pin in menu['source_pins']:assert sha((ROOT/pin['path']).read_bytes())==pin['sha256'],pin['path']
    assert sha((TRIAL/'SELECTION.json').read_bytes())==menu['selection_sha256']
    assert sha((TRIAL/'SELECTION_FREEZE.json').read_bytes())==menu['selection_freeze_sha256']
    prep=loadj(TRIAL/'PREPARE_RESULT.json')
    input_raw=(TRIAL/'SOLVER_INPUT.json').read_bytes();truth_raw=(TRIAL/'TRUTH_SEPARATE.json').read_bytes()
    assert sha(input_raw)==menu['fixture_sha256_expected']==prep['fixture_sha256']
    assert sha(truth_raw)==menu['truth_sha256_expected']==prep['truth_sha256']
    solver=json.loads(input_raw);truth=loadj(TRIAL/'TRUTH_SEPARATE.json');selection=loadj(TRIAL/'SELECTION.json')
    cases={x['case_id']:x for x in solver['cases']};truths={x['case_id']:x for x in truth['cases']};selected={x['case_id']:x for x in selection['cases']}
    results={}
    for cid,expected_hash in menu['case_result_sha256_expected'].items():
        p=TRIAL/f'CASE_RESULT_{cid}.json';assert sha(p.read_bytes())==expected_hash,cid
        results[cid]=loadj(p)
    spec=importlib.util.spec_from_file_location('frozen_run_attempt06',TRIAL/'run.py');run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)
    rows=[]
    for cid in menu['cases']:
        case=cases[cid];t=truths[cid];sel=selected[cid]['selected'];m=sel['map'];alphabet=case['alphabet'];to_char=list(alphabet)
        truechars=t['key_label_to_plain_character'];true_map=[alphabet.index(ch) for ch in truechars]
        mismatch=[i for i,(a,b) in enumerate(zip(m,true_map)) if a!=b]
        occ=[0]*len(m)
        for body in case['ciphertext_bodies']:
            for q in body:occ[q]+=1
        selected_ok,selected_violations=independent_legal(case['ciphertext_bodies'],m)
        truth_ok,truth_violations=independent_legal(case['ciphertext_bodies'],true_map)
        scorer=run.NativeScorer(case)
        try:scores=scorer.score_batch([tuple(m),tuple(true_map)])
        finally:scorer.close()
        selected_text=scores[tuple(m)];truth_text=scores[tuple(true_map)]
        selected_channel=run.channel(case['ciphertext_bodies'],m);truth_channel=run.channel(case['ciphertext_bodies'],true_map)
        selected_joint=selected_text+selected_channel;truth_joint=truth_text+truth_channel
        finalists=results[cid].get('finalists',[]);truth_in=any(row.get('map')==true_map for row in finalists)
        if len(mismatch)!=1:ambiguity='not_single_entry'
        else:
            q=mismatch[0]
            counts_true={c:sum(x==c for x in true_map) for c in range(len(alphabet))}
            counts_sel={c:sum(x==c for x in m) for c in range(len(alphabet))}
            ambiguity={'label':q,'cipher_occurrences':occ[q],'true_character':to_char[true_map[q]],'selected_character':to_char[m[q]],'true_character_class_size':counts_true[true_map[q]],'selected_character_class_size':counts_sel[m[q]],'rare_label_by_occurrences':occ[q]<=2}
        rows.append({'case_id':cid,'status':'POST_ANSWER_DIAGNOSTIC','mismatch_label_count':len(mismatch),'mismatch_labels':[{'label':q,'truth_char':to_char[true_map[q]],'selected_char':to_char[m[q]],'cipher_occurrences':occ[q]} for q in mismatch],'changed_label_occurrences':sum(occ[q] for q in mismatch),'single_entry_ambiguity':ambiguity,'true_map_in_frozen_finalists':truth_in,'finalist_count':len(finalists),'independent_legality':{'selected_legal':selected_ok,'selected_violation_count':len(selected_violations),'truth_legal':truth_ok,'truth_violation_count':len(truth_violations)},'objective':{'selected_raw_text':selected_text,'truth_raw_text':truth_text,'selected_minus_truth_raw_text':selected_text-truth_text,'selected_recency_channel':selected_channel,'truth_recency_channel':truth_channel,'selected_minus_truth_recency_channel':selected_channel-truth_channel,'selected_joint':selected_joint,'truth_joint':truth_joint,'selected_minus_truth_joint':selected_joint-truth_joint,'frozen_selected_joint':sel['joint_score'],'selected_joint_matches_frozen_within_1e-8':abs(selected_joint-sel['joint_score'])<1e-8},'per_body_raw_text_delta_selected_minus_truth':[a-b for a,b in zip(scorer.cache[tuple(m)]['body_log_masses'],scorer.cache[tuple(true_map)]['body_log_masses'])]})
    report={'status':'COMPLETE_POST_ANSWER_DIAGNOSTIC','analysis_menu_sha256':sha((OUT/'DIAGNOSTIC_MENU.json').read_bytes()),'analysis_script_sha256':sha(pathlib.Path(__file__).read_bytes()),'source_freeze_sha256':sha((OUT/'DIAGNOSTIC_FREEZE.json').read_bytes()),'input_sha256':sha(input_raw),'truth_sha256':sha(truth_raw),'no_search_or_optimization':True,'no_selection_changes':True,'cases':rows}
    (OUT/'DIAGNOSTIC_RESULT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'cases':[{k:r[k] for k in ('case_id','mismatch_label_count','changed_label_occurrences','true_map_in_frozen_finalists')} for r in rows]}))
if __name__=='__main__':main()
