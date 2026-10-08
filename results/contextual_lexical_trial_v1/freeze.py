"""Pin scorer, models and the four-map post-answer diagnostic menu before scoring."""
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
OLD=ROOT/'results/lexical_recovery_trial_v1';OLDOUT=OLD/'attempt02';DESIGN=ROOT/'results/contextual_lexical_design_v1';CTX=ROOT/'results/context_search_trial_v1';LEX=ROOT/'results/lexical_selection_diagnostic_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 sources=[Path(__file__),OUT/'contextual_score.py',OUT/'contextual_refiner.cpp',OUT/'native_controls.py',OUT/'contextual_refiner.exe',ROOT/'scripts/context_rerank_v1.py']
 design=[DESIGN/'DESIGN.md',DESIGN/'ERRATUM.md',DESIGN/'NORMALIZER_CHECK.json',DESIGN/'score.py',DESIGN/'SOURCE_FREEZE.json',DESIGN/'SYNTHETIC_CONTROLS.json']
 models=[CTX/'en.ngram.json.gz',CTX/'fi.ngram.json.gz',LEX/'run.py',LEX/'en_token_probabilities.json',LEX/'fi_token_probabilities.json']
 menu=[OLDOUT/'SELECTION.json',OLD/'SOLVER_INPUT.json',OLD/'TRUTH_SEPARATE.json',OLD/'PREPARE_RESULT.json',OLDOUT/'EVALUATION_RESULT.json']
 pins=[]
 for p in [*sources,*design,*models,*menu]:pins.append({'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)})
 record={'utc':datetime.now(timezone.utc).isoformat(),'status':'FROZEN_BEFORE_CONTEXTUAL_DIAGNOSTIC',
  'source_menu_model_pins':pins,
  'diagnostic_menu':'Only the four already-frozen selected maps and their already-known true maps from lexical_recovery_trial_v1. No baseline/soft alternates, new candidates, optimization, or new target generation.',
  'contextual_model':{'word_branch':'Recover word-only half-mass by subtracting 0.5 times the frozen smoothed-WB unigram fallback from old one-character token entries; require nonnegative tolerance and total recovered mass 0.5, then renormalize to q_word.',
   'character_branch':'Order-five recursive Witten-Bell over frozen first-60%-only en/fi character n-gram tables.','mixture':'Fixed 0.5 word branch and 0.5 character branch.',
   'body_score':'Log raw D[n], summing all latent word and fallback-character segmentations; reset WB context at each body. Preserve both one-character word and fallback edges.',
   'normalization':'Raw boundary mass is used. The contextual-design erratum establishes the old renewal Z_n is also valid; it is omitted because each candidate is compared only against its same-length counterpart. No old normalizer code is called.'},
  'native_refiner_protocol':{'candidate_refinement':'Not used in this post-answer diagnostic; binary is frozen for later prospective use only.',
   'future_menu':'Top four unique legal candidate maps, then at most ten best-improving single-label reassignment or two-label swap moves; tie lexicographically.',
   'future_objective':'Raw contextual log mass plus uniform depth-one recency-channel log probability, coefficient 1.'},
  'target_access':False,'scope':'Post-answer rank-direction check only. No Eye/private/raw/ninth/scratch data.'}
 with (OUT/'STARTED.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,ensure_ascii=False,indent=2);f.write('\n')
 print(json.dumps({'status':record['status'],'pins':len(pins),'menu_items':4,'menu_selection_sha256':next(x['sha256'] for x in pins if x['path'].endswith('attempt02/SELECTION.json'))}))
if __name__=='__main__':main()
