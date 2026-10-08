"""Revised source-pin receipt for run_v2 after driver audit; no saved input access."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
SOURCES=[
 'results/contextual_eye_search_v1/prepare_v2.py','results/contextual_eye_search_v1/prepare_v2b.py','results/contextual_eye_search_v1/run_v2.py',
 'results/contextual_eye_search_v1/MENU_v2.json','results/contextual_eye_search_v1/contextual_model_v2.py','results/contextual_eye_search_v1/contextual_refiner_v2.cpp',
 'results/contextual_eye_search_v1/controls.py','results/contextual_eye_search_v1/native_controls.py',
 'results/contextual_eye_search_v1/PREPARED.json','results/contextual_eye_search_v1/PREPARED_v2.json','results/contextual_eye_search_v1/MENU.json',
 'results/contextual_fresh_recovery_v1/STARTED.json','results/contextual_fresh_recovery_v1/CONTROLS.json','results/contextual_fresh_recovery_v1/RUN_SUMMARY.json',
 'results/contextual_lexical_design_v1/ERRATUM.md','results/contextual_lexical_design_v1/NORMALIZER_CHECK.json','scripts/context_rerank_v1.py',
 'results/context_search_trial_v1/en.ngram.json.gz','results/context_search_trial_v1/fi.ngram.json.gz',
 'results/lexical_selection_diagnostic_v1/en_token_probabilities.json','results/lexical_selection_diagnostic_v1/fi_token_probabilities.json',
 'results/recency_language_trial_v1/baseline.exe','results/recency_language_trial_v1/case_01.weights.txt','results/recency_language_trial_v1/case_02.weights.txt',
 'results/soft_recency_search_attempt02/soft_recency_anneal.exe','results/contextual_lexical_trial_v1/contextual_refiner.exe',
 'data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt','results/coordinate_order_eye_v1/RESULT.json']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 meta=json.loads((ROOT/'results/coordinate_order_eye_v1/RESULT.json').read_bytes());pins=[{'path':r,'sha256':sha(ROOT/r)} for r in SOURCES]
 data={'status':'PREPARED_V2B_WAITING_FOR_INDEPENDENT_REVIEW_AND_ROOT_GO','utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'menu_sha256':sha(OUT/'MENU_v2.json'),'representation_sha256':meta['representation_sha256'],'representation_path':'results/coordinate_order_eye_v1/REPRESENTATION.json','representation_opened':False,'review_artifact':'Explicit path required at run_v2.py start REVIEW_ARTIFACT; JSON status must be exactly PASS.','protocol':'Frozen EN/FI seeds 2026100851/52; same objective and schedule as MENU_v2; no fitting; all eight bodies fitted; no holdout.','pre_input_execution_markers':'Exclusive per-language EXECUTION_<LANG>_v2.json and EXECUTION_SELECT_v2.json are written before any saved representation read.','selection_outputs':'All finalists/map/texts/physics/objective; stable choice hash; independently aggregated per-body Python score audit.'}
 with (OUT/'PREPARED_v2b.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({'status':data['status'],'pins':len(pins),'menu_sha256':data['menu_sha256'],'representation_sha256':data['representation_sha256'],'representation_opened':False}))
if __name__=='__main__':main()

