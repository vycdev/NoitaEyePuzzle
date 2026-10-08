"""Post-answer raw contextual scoring of exactly four selected maps plus their true maps."""
from datetime import datetime,timezone
import hashlib,json,math,os,subprocess,sys
from pathlib import Path
import contextual_score as cs
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
OLD=ROOT/'results/lexical_recovery_trial_v1';OLDOUT=OLD/'attempt02';CTX=ROOT/'results/context_search_trial_v1';FROZEN=ROOT/'results/lexical_selection_diagnostic_v1'
def sha(p):return hashlib.sha256(p if isinstance(p,bytes) else p.read_bytes()).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def native_input(lang,case,maps):
 alphabet=case['alphabet'];ids={c:i for i,c in enumerate(alphabet)}
 ngram=cs.load_json(CTX/f'{lang}.ngram.json.gz');old=json.loads((FROZEN/f'{lang}_token_probabilities.json').read_bytes())
 wb=cs.wb_class()(ngram);words,meta=cs.recover_word_distribution(old,wb,alphabet)
 rows=ngram['counts'];lines=[f'{len(alphabet)} {len(rows)}']
 for row in rows:
  t=row['tokens'];lines.append(str(len(t))+' '+' '.join(map(str,t))+' '+str(row['count']))
 lines.append(str(len(words)))
 for w,q in words.items():lines.append(str(len(w))+' '+' '.join(str(ids[c]) for c in w)+' '+format(q,'.17g'))
 lines.append(str(len(case['ciphertext_bodies'])))
 for b in case['ciphertext_bodies']:lines.append(str(len(b))+' '+' '.join(map(str,b)))
 lines.append(str(len(maps)))
 for m in maps:lines.append(' '.join(map(str,m)))
 return ('\n'.join(lines)+'\n').encode('ascii'),meta
def main():
 started=json.loads((OUT/'STARTED.json').read_bytes())
 for p in started['source_menu_model_pins']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
 diag_sources=[Path(__file__),OUT/'contextual_score.py',OUT/'contextual_refiner.cpp',OUT/'contextual_refiner.exe',OUT/'native_controls.py',OUT/'STARTED.json']
 diag_pins=[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p)} for p in diag_sources]
 save('DIAGNOSTIC_RETRY_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'status':'FROZEN_BEFORE_OLD_MENU_READ',
  'source_and_base_pins':diag_pins,'menu_pins':started['source_menu_model_pins'],
  'candidate_menu':'Exactly four old frozen selected maps and their known true maps; no alternates and no optimizer.',
  'scoring':'Exact raw contextual boundary-mass logs by body; sum over independently reset bodies. Compare each selected map only to its case true map. No ranking across cases.',
  'scope':'Post-answer diagnostic only; no new targets or Eye/private/raw/ninth/scratch input.'})
 # Source and assessment menu are pinned above before any content is parsed.
 selection=json.loads((OLDOUT/'SELECTION.json').read_bytes());fixture=json.loads((OLD/'SOLVER_INPUT.json').read_bytes());truth_raw=(OLD/'TRUTH_SEPARATE.json').read_bytes()
 assert sha(truth_raw)==next(p['sha256'] for p in started['source_menu_model_pins'] if p['path'].endswith('TRUTH_SEPARATE.json'))
 truths={x['case_id']:x for x in json.loads(truth_raw)['cases']};selected={x['case_id']:x for x in selection['cases']}
 cases=[];maxerr=0.0;phrase={}
 for case in fixture['cases']:
  cid=case['case_id'];lang='en' if cid.startswith('EN') else 'fi';alphabet=case['alphabet'];truth=truths[cid];sel=selected[cid]
  model,word_meta=cs.load_context_model(lang);true_map=[alphabet.index(c) for c in truth['key_label_to_plain_character']];selected_map=sel['selected_map']
  dec_truth=truth['plain_bodies'];dec_selected=[''.join(alphabet[selected_map[x]] for x in body) for body in case['ciphertext_bodies']]
  true_body=[model.score(x) for x in dec_truth];selected_body=[model.score(x) for x in dec_selected]
  payload,derived=native_input(lang,case,[selected_map,true_map])
  proc=subprocess.run([str(OUT/'contextual_refiner.exe'),'--score-only'],input=payload,capture_output=True,timeout=90,cwd=ROOT)
  if proc.returncode:raise RuntimeError(proc.stderr.decode(errors='replace'))
  native=json.loads(proc.stdout);expected_unique=len({tuple(selected_map),tuple(true_map)})
  assert native['status']=='COMPLETE' and native['legal_unique_input_maps']==expected_unique
  native_by_map={tuple(x['map']):x for x in native['scored']};assert len(native_by_map)==expected_unique
  for m,python_score in [(selected_map,sum(selected_body)),(true_map,sum(true_body))]:
   got=native_by_map[tuple(m)]['raw_log_mass'];err=abs(got-python_score);maxerr=max(maxerr,err);assert err<1e-8,(cid,got,python_score)
  matches=sum(sum(a==b for a,b in zip(x,y)) for x,y in zip(dec_selected,dec_truth));key_hits=sum(a==b for a,b in zip(selected_map,true_map))
  cases.append({'case_id':cid,'language':lang,'body_lengths':[len(x) for x in dec_truth],
   'selected_map_raw_log_mass_by_body':selected_body,'true_map_raw_log_mass_by_body':true_body,
   'true_minus_selected_log_mass_by_body':[t-s for t,s in zip(true_body,selected_body)],
   'selected_map_total_raw_log_mass':sum(selected_body),'true_map_total_raw_log_mass':sum(true_body),
   'true_minus_selected_total_raw_log_mass':sum(true_body)-sum(selected_body),
   'contextual_ranking':'true_above_selected' if sum(true_body)>sum(selected_body) else 'selected_above_true' if sum(true_body)<sum(selected_body) else 'tie',
   'selected_plaintext_matches':matches,'events':sum(map(len,case['ciphertext_bodies'])),'true_key_entries_matched':key_hits,'true_key_entries':83,
   'selected_map_physical_legal':True,'true_map_physical_legal':True,'word_model':word_meta,'native_python_abs_error_selected_and_true_max':max(abs(native_by_map[tuple(m)]['raw_log_mass']-sc) for m,sc in [(selected_map,sum(selected_body)),(true_map,sum(true_body))])})
  if cid=='FI_065':
   targets=['PEITTELEVÄT','HEITTELEVÄT'];hits=[]
   for phrase_text in targets:
    q=model.word_probabilities.get(phrase_text)
    occurrences=[]
    for bi,(got,want) in enumerate(zip(dec_selected,dec_truth)):
     for hay in [got,want]:
      start=hay.find(phrase_text)
      if start>=0:occurrences.append({'body_index':bi,'start':start,'in_selected':hay==got,'word_token_known':q is not None})
    hits.append({'text':phrase_text,'word_token_probability':q,'isolated_raw_log_mass':model.score(phrase_text),'occurrences':occurrences})
   phrase={'FI_065_counterexample_phrases':hits,'isolated_true_minus_wrong_log_mass':model.score('PEITTELEVÄT')-model.score('HEITTELEVÄT')}
 result={'status':'OLD_MENU_CONTEXTUAL_DIAGNOSTIC_COMPLETE','cases':cases,'native_python_max_abs_error':maxerr,
  'FI_065_counterexample':phrase,'no_optimization':True,'only_four_selected_and_four_true_maps_scored':True,
  'normalization_note':'Scores are raw D[n] boundary masses. The same old renewal Z_n is valid by the design erratum, but is omitted because each comparison is within its fixed-length case; no cross-case ranking is made.',
  'scope':'Post-answer score-direction diagnostic only. It is not recovery evidence, calibration, or generalization; no new ciphertext targets were generated.'}
 save('DIAGNOSTIC_RESULT.json',result);print(json.dumps({'status':result['status'],'case_ranks':[{'case_id':x['case_id'],'ranking':x['contextual_ranking'],'true_minus_selected':x['true_minus_selected_total_raw_log_mass']} for x in cases],'FI_065_phrase_gap':phrase.get('isolated_true_minus_wrong_log_mass'),'native_python_max_abs_error':maxerr},ensure_ascii=False))
if __name__=='__main__':main()
