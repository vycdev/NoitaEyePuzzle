#!/usr/bin/env python3
import json,hashlib,pathlib,subprocess,math
P=pathlib.Path(__file__).resolve().parent; root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9'); producer=root/'results/rising_hazard_theory_20261030'; source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/rising_hazard_theory_20261030')
def load(p):return json.loads(p.read_text())
def sh(b):return hashlib.sha256(b).hexdigest()
def near(x,y):return abs(x-y)<1e-12
S=load(P/'SEALED_RECOUNT.json'); R=load(P/'generated/empty_rebuild/checkpoint.json'); assert S['books']==R
files={}
for name in ('NATURAL_K.json','DIAGNOSTIC_CORRECTIONS.json'):
 b=(producer/name).read_bytes(); assert b==(source/name).read_bytes()
 committed=subprocess.check_output(['git','show',f'2f2c5f41:results/rising_hazard_theory_20261030/{name}'],cwd=root); assert b==committed
 files[name]={'sha256':sh(b),'bytes':len(b),'commit':'2f2c5f41'}
N=load(producer/'NATURAL_K.json'); C=load(producer/'DIAGNOSTIC_CORRECTIONS.json'); F=load(P/'FREEZE.json'); checks=[]
assert N['status']=='PASS' and N['catalog_pin']['sha256']==F['protocol_sha256'] and len(N['books'])==len(S['books'])==9
for x,y,pin in zip(N['books'],S['books'],F['books']):
 alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if y['language']=='fi' else '')+' '
 t=(P/'generated/full'/f"{y['book']}.normalized.txt").read_text()
 encoded=bytes(alpha.index(ch)+1 for ch in t)
 tests={'catalog_fields':all(x[k]==pin[k] for k in ('book','language','path','bytes','sha256')),'raw_pin_fields':x['pin']['sha256']==y['raw_sha256'] and x['pin']['bytes']==pin['bytes'] and x['pin']['path']==str(pathlib.Path(F['allowlist_root'])/pin['path']),'normalized_length':x['normalized_length']==y['normalized_characters'],'normalized_encoded_hash':sh(encoded)==x['normalized_encoded_pin']['sha256'] and len(encoded)==x['normalized_encoded_pin']['bytes'],'normalized_encoded_path':x['normalized_encoded_pin']['path'].endswith('/generated/book'+str(y['book'])+'.bin'),'count':x['eligible_fork_pairs']==y['count'],'contexts':x['contexts_with_fork']==y['fork_contexts'],'overlap':x['overlapping_phrase_pairs']==y['overlap_lt10'],'all_bins':x['histogram']==[0]+y['hist']}
 assert all(tests.values()),tests
 checks.append({'book':y['book'],'fields':tests})
lang={}
for l in ('en','fi'):
 x=N['languages'][l]; y=S['mixtures'][l]; c=C['geometric_censoring']['corrected'][l]
 tests={'all_mixture_bins':all(near(a,b) for a,b in zip(x['equal_book_mixture'],[0]+y['hist'])) and len(x['equal_book_mixture'])==129,'mean':near(x['mean_observed_exposure'],y['mean_min']),'stop_mass':near(x['uncensored_stop_mass'],y['stop_mass']),'historical_q':near(x['geometric_q'],1-y['stop_mass']/y['mean_min']) and near(x['geometric_q'],c['original_reported_q']),'historical_stop':near(x['geometric_MLE_stop'],y['stop_mass']/y['mean_min']),'overflow':near(x['overflow_ge128'],y['hist'][-1]),'book_count':x['books']==sum(b['language']==l for b in S['books']),'corrected_q':near(c['corrected_geometric_MLE_q'],y['censored_q']),'corrected_exposure':near(c['corrected_trial_exposure'],y['trial_exposure']),'corrected_stop':near(c['stop_mass'],y['stop_mass']),'p_le4':near(c['empirical_p_K_le4'],y['p_le4']),'p_le8':near(c['empirical_p_K_le8'],sum(y['hist'][:8]))}
 assert all(tests.values()),tests
 lang[l]={'fields':tests,'historical_q':x['geometric_q'],'mean_min':y['mean_min'],'p_le4':y['p_le4'],'corrected_q':y['censored_q']}
# Correction's deck material is outside the natural duration census and is not independently assessed.
out={'producer_files':files,'books':checks,'languages':lang,'numeric_fields_match':True,'producer_descriptive_status_definition_sampling_reviewed':True,'non_duration_correction_deck_claim':'NOT_ASSESSED','rebuild_histograms_equal':True,'verdict':'PARTIAL','reason':'The artificial pre-pilot route did not implement historical-schema/prose reconstruction or an independently known whole-book histogram with unequal-size mixture; its synthetic mutation checks were generic structural comparisons. Numerical full census agrees, but these requested pre-pilot controls were not satisfied.'}
(P/'COMPARISON.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out['languages'],indent=2))
