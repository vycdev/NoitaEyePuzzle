"""Prepare the explicit EN/FI menu and source pins; does not open saved representation."""
from datetime import datetime, timezone
import hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; OUT=Path(__file__).resolve().parent
R=ROOT/'results'
SOURCES=[
 'results/contextual_eye_search_v1/prepare.py','results/contextual_eye_search_v1/run.py',
 'results/contextual_eye_search_v1/contextual_model.py','results/contextual_eye_search_v1/contextual_refiner.cpp',
 'results/contextual_eye_search_v1/controls.py','results/contextual_eye_search_v1/native_controls.py',
 'results/contextual_fresh_recovery_v1/STARTED.json','results/contextual_fresh_recovery_v1/CONTROLS.json',
 'results/contextual_fresh_recovery_v1/RUN_SUMMARY.json','results/contextual_lexical_design_v1/ERRATUM.md',
 'results/contextual_lexical_design_v1/NORMALIZER_CHECK.json','scripts/context_rerank_v1.py',
 'results/context_search_trial_v1/en.ngram.json.gz','results/context_search_trial_v1/fi.ngram.json.gz',
 'results/lexical_selection_diagnostic_v1/en_token_probabilities.json','results/lexical_selection_diagnostic_v1/fi_token_probabilities.json',
 'results/recency_language_trial_v1/baseline.exe','results/recency_language_trial_v1/case_01.weights.txt','results/recency_language_trial_v1/case_02.weights.txt',
 'results/soft_recency_search_attempt02/soft_recency_anneal.exe',
 'results/contextual_lexical_trial_v1/contextual_refiner.exe',
 'data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt',
 'results/coordinate_order_eye_v1/RESULT.json']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2);f.write('\n')
def main():
 result=json.loads((R/'coordinate_order_eye_v1/RESULT.json').read_bytes())
 menu={'schema':'contextual_eye_search_v1_menu','languages':['EN','FI'],'cases':[{'case_id':'EN','language':'English','alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZ','seed':2026100851,'bodies':['east1','west1','east2','west2','east3','west3','east4','west4'],'body_lengths':[98,102,117,101,136,123,118,119]},{'case_id':'FI','language':'Finnish','alphabet':'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ','seed':2026100852,'bodies':['east1','west1','east2','west2','east3','west3','east4','west4'],'body_lengths':[98,102,117,101,136,123,118,119]}],
 'source_representation':{'path':'results/coordinate_order_eye_v1/REPRESENTATION.json','expected_sha256':result['representation_sha256'],'expected_metadata_sha256':'results/coordinate_order_eye_v1/RESULT.json'},
 'model':'Fixed 0.5 empirical word distribution from frozen first-60% token probabilities plus 0.5 order-five Witten-Bell character model from frozen first-60% counts; no fitting.',
 'search':{'baseline':'results/recency_language_trial_v1/baseline.exe','soft':'results/soft_recency_search_attempt02/soft_recency_anneal.exe','restarts':12,'proposals_per_restart':200000,'per_process_timeout_seconds':60,'seed_policy':'One specified seed per language; fixed seed written to solver input.'},
 'refinement':{'binary':'results/contextual_lexical_trial_v1/contextual_refiner.exe','legal_unique_inputs_top_k':4,'max_improving_steps':10,'moves':'All legal one-label reassignments and two-label swaps; choose best strict improvement, deterministic lexicographic tie handling.','timeout_seconds':300},
 'selection':'Highest objective among legal refined finalists; objective raw contextual log boundary mass across eight body resets plus uniform depth-one recency log probability (coefficient 1); lexicographic integer map tie break.',
 'outputs':['All baseline/soft candidates and restart records','All unique legal refiner inputs and all final refined finalists','Chosen map per language with full decoded eight-body text','Per-body raw contextual log mass, recency-channel log probability, joint objective, legality and body lengths','Stable selection hash before interpretation'],
 'scope':'Exploratory application to eight saved bodies; all eight are fitted, no holdout, language ranking is not proof of language or key.'}
 save('MENU.json',menu)
 pins=[]
 for rel in SOURCES:
  pins.append({'path':rel,'sha256':sha(ROOT/rel)})
 save('PREPARED.json',{'status':'PREPARED_WAITING_FOR_INDEPENDENT_REVIEW_AND_ROOT_GO','utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'menu_sha256':sha(OUT/'MENU.json'),'representation_sha256':result['representation_sha256'],'frozen_menu':'MENU.json','actual_saved_representation_opened':False,'started_record_created':False,'truth_or_candidates_opened':False})
 print(json.dumps({'status':'PREPARED','pins':len(pins),'menu_cases':['EN','FI'],'representation_sha256':result['representation_sha256'],'actual_saved_representation_opened':False}))
if __name__=='__main__':main()

