from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
D=ROOT/'results/recency_legal_seed_design_v1'
ctx=ROOT/'results/context_search_trial_v1';lex=ROOT/'results/lexical_selection_diagnostic_v1'
base=ROOT/'results/recency_language_trial_v1';soft=ROOT/'results/soft_recency_search_attempt02'
plant=ROOT/'results/recency_natural_plant_v1/recency_natural_plant_v1.py'
paths=[OUT/'freeze.py',OUT/'merge_repair.py',OUT/'contextual_text_scorer.cpp',OUT/'contextual_text_scorer.exe',OUT/'TRIAL_MENU.json',OUT/'DESIGN.md',OUT/'native_scorer_control.py',OUT/'NATIVE_CONTROL_INPUT.txt',OUT/'contextual_model.py',OUT/'prepare.py',OUT/'run.py',OUT/'evaluate.py',OUT/'throughput_benchmark.py',
 ROOT/'results/contextual_lexical_trial_v1/contextual_refiner.cpp',ROOT/'results/contextual_lexical_trial_v1/contextual_refiner.exe',
 lex/'run.py',lex/'en_token_probabilities.json',lex/'fi_token_probabilities.json',ctx/'en.ngram.json.gz',ctx/'fi.ngram.json.gz',ROOT/'scripts/context_rerank_v1.py',
 ROOT/'scripts/homophonic_anneal.cpp',base/'baseline.exe',base/'case_01.weights.txt',base/'case_02.weights.txt',soft/'soft_recency_anneal.cpp',soft/'soft_recency_anneal.exe',plant,
 ROOT/'data/reference_texts/kalevala_english_pg5186.txt',ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt']
pins=[];seen=set()
for p in paths:
 rel=p.relative_to(ROOT).as_posix()
 if rel not in seen:pins.append({'path':rel,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()});seen.add(rel)
rec={'created_utc':datetime.now(timezone.utc).isoformat(),'status':'SOURCE_FROZEN_BEFORE_TINY_CONTROLS_AND_TARGET_GENERATION','pins':pins,'controls':{'pure_self_test':'pending after freeze','native_text_oracle':'pending after freeze'},'menu_path':'results/recency_legal_seed_design_v1/attempt_03/TRIAL_MENU.json','truth_access':False,'scope':'Synthetic solver source and frozen model/kernel pins only. No targets or truth accessed.'}
with (OUT/'SOURCE_FREEZE.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(rec,f,ensure_ascii=False,indent=2);f.write('\n')
print(json.dumps({'status':rec['status'],'pin_count':len(pins)}))
