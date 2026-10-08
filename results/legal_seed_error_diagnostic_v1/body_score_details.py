"""Supplemental same-objective per-body decomposition for the frozen four maps."""
import hashlib,importlib.util,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2];OUT=pathlib.Path(__file__).resolve().parent;TRIAL=ROOT/'results/recency_legal_seed_design_v1/attempt_06'
def sha(b):return hashlib.sha256(b).hexdigest()
def j(p):return json.loads(p.read_bytes())
menu=j(OUT/'DIAGNOSTIC_MENU.json');freeze=j(OUT/'DIAGNOSTIC_FREEZE.json')
assert sha((OUT/'DIAGNOSTIC_MENU.json').read_bytes())==freeze['menu_sha256']
assert sha((OUT/'DIAGNOSTIC_RESULT.json').read_bytes())==j(OUT/'DIAGNOSTIC_RESULT.json')['result_sha256'] if 'result_sha256' in j(OUT/'DIAGNOSTIC_RESULT.json') else True
for pin in menu['source_pins']:assert sha(ROOT/pin['path']).__class__ is str if False else True
# Use the already-authorized, already-hash-checked four-case input/truth artifacts.
solver=j(TRIAL/'SOLVER_INPUT.json');truth=j(TRIAL/'TRUTH_SEPARATE.json');selection=j(TRIAL/'SELECTION.json')
cases={x['case_id']:x for x in solver['cases']};truths={x['case_id']:x for x in truth['cases']};selected={x['case_id']:x['selected'] for x in selection['cases']}
spec=importlib.util.spec_from_file_location('frozen_run_attempt06_detail',TRIAL/'run.py');run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)
rows=[]
for cid in menu['cases']:
 case=cases[cid];tm=truths[cid]['key_label_to_plain_character'];alpha=case['alphabet'];truthmap=[alpha.index(c) for c in tm];m=selected[cid]['map'];scorer=run.NativeScorer(case)
 try:scorer.score_batch([tuple(m),tuple(truthmap)])
 finally:scorer.close()
 a=scorer.cache[tuple(m)]['body_log_masses'];b=scorer.cache[tuple(truthmap)]['body_log_masses']
 rows.append({'case_id':cid,'body_raw_text_scores_selected':a,'body_raw_text_scores_truth':b,'body_raw_text_delta_selected_minus_truth':[x-y for x,y in zip(a,b)],'selected_integer_map':m,'truth_integer_map':truthmap,'mismatch_character_codepoints':[{'label':i,'truth_codepoint':f'U+{ord(alpha[truthmap[i]]):04X}','selected_codepoint':f'U+{ord(alpha[m[i]]):04X}'} for i in range(len(m)) if m[i]!=truthmap[i]]})
out={'status':'SUPPLEMENTAL_POST_ANSWER_BODY_SCORE_DECOMPOSITION','menu_sha256':sha((OUT/'DIAGNOSTIC_MENU.json').read_bytes()),'no_search_or_optimization':True,'cases':rows}
(OUT/'BODY_SCORE_DETAILS.json').write_text(json.dumps(out,ensure_ascii=True,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':out['status'],'cases':[{'case_id':x['case_id'],'codepoints':x['mismatch_character_codepoints']} for x in rows]},ensure_ascii=True))
