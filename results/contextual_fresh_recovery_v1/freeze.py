"""Freeze all prospective sources and model binaries before controls and target creation."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
DESIGN=ROOT/'results/contextual_lexical_design_v1';CTX=ROOT/'results/context_search_trial_v1';LEX=ROOT/'results/lexical_selection_diagnostic_v1';PLANT=ROOT/'results/recency_natural_plant_v1/recency_natural_plant_v1.py'
BASE=ROOT/'results/recency_language_trial_v1';SOFT=ROOT/'results/soft_recency_search_attempt02';OLDCTX=ROOT/'results/contextual_lexical_trial_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 own=[Path(__file__),OUT/'prepare.py',OUT/'run.py',OUT/'evaluate.py',OUT/'controls.py',OUT/'native_controls.py',OUT/'contextual_model.py',OUT/'contextual_refiner.cpp']
 design=[DESIGN/'DESIGN.md',DESIGN/'ERRATUM.md',DESIGN/'NORMALIZER_CHECK.json',DESIGN/'score.py',DESIGN/'SOURCE_FREEZE.json']
 models=[OUT/'contextual_model.py',CTX/'en.ngram.json.gz',CTX/'fi.ngram.json.gz',LEX/'run.py',LEX/'en_token_probabilities.json',LEX/'fi_token_probabilities.json',ROOT/'scripts/context_rerank_v1.py']
 kernels=[ROOT/'scripts/homophonic_anneal.cpp',BASE/'baseline.exe',BASE/'case_01.weights.txt',BASE/'case_02.weights.txt',
  SOFT/'soft_recency_anneal.cpp',SOFT/'soft_recency_anneal.exe',OLDCTX/'contextual_refiner.cpp',OLDCTX/'contextual_refiner.exe']
 refs=[ROOT/'data/reference_texts/kalevala_english_pg5186.txt',ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt',PLANT]
 pins=[];seen=set()
 for p in [*own,*design,*models,*kernels,*refs]:
  rel=p.relative_to(ROOT).as_posix()
  if rel not in seen:pins.append({'path':rel,'sha256':sha(p)});seen.add(rel)
 record={'utc':datetime.now(timezone.utc).isoformat(),'status':'FROZEN_BEFORE_CONTROLS_AND_TARGET_GENERATION','pins':pins,
  'trial_protocol':{'cases':['EN_675','EN_875','FI_675','FI_875'],'source_fractions':[0.675,0.875],
   'seeds':[2026100831,2026100832,2026100833,2026100834],'body_lengths':[98,102,117,101,136,123,118,119],
   'normalization':'Pinned Gutenberg inner text; NFC uppercase; filter to fixed alphabet, as original plant.',
   'allocation_and_encoder':'Original pinned 83-label capped-Hamilton allocation and depth-one recency encoder; deterministic label/encoder seeds; no resampling.',
   'search':'Old baseline and repaired soft binaries; 12 restarts × 200000 proposals per process, 60-second cap each.',
   'refinement':'Existing native contextual raw-mass + uniform-recency objective; top 4 unique legal inputs, at most 10 best improving one-label or two-label-swap moves; 300-second cap per case.',
   'contextual_model':'Fixed 0.5 empirical word branch plus 0.5 order-five Witten-Bell character branch; no fitted/tuned weights.',
   'selection':'Highest legal final objective, lexicographic integer-map tie break; freeze all case selections before opening truth.',
   'fitting':'All eight bodies fitted, no holdout.'},
  'new_version_metadata_correction':'Only removed_unigram_fallback_mass metadata is corrected from .25 to .5; model probabilities/scoring objective remain unchanged.',
  'normalization':'Raw D[n] contextual boundary mass; old renewal Z_n is valid by the pinned erratum and omitted as a constant for same-length within-case selection.',
  'truth_access':False,'scope':'Fresh synthetic Kalevala controls only; no Eye/private/raw/ninth/scratch/GUI/network/install.'}
 with (OUT/'STARTED.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({'status':record['status'],'pinned_sources':len(pins),'case_order':record['trial_protocol']['cases']}))
if __name__=='__main__':main()
