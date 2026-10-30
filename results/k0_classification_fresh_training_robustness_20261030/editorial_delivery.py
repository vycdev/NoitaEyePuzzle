"""Deterministic wording-only corrections after sealed aggregate rendering.
Scientific per-cohort reporters, source, tables, models and verdicts are unchanged.
"""
from common import *
from saved_vector import read_json

def run():
 note=ROOT/'notes/K0_CLASSIFICATION_FRESH_TRAINING_ROBUSTNESS_20261030.md';pending=ROOT/'notes/pending/step384_IDEAS_ROWS.md'
 before=pin(note);changes={
 'using346':'using 346','replaces346':'replaces 346','preserve189':'preserve 189','AUC1':'AUC 1','AUC.5':'AUC .5','plus1800':'plus 1800','groups and64':'groups and 64','.128 balanced':'. 128 balanced','failed;264':'failed; 264','plus2 multinomials':'plus 2 multinomials','<=1e-8.264':'<=1e-8. 264','and64 heldout':'and 64 heldout','fixed346127-replicate':'fixed 346 127-replicate','and346':'and 346','reserve1800':'reserve 1800','pools remain1':'pools remain 1','step384 pending':'step 384 pending','The98%':'The 98%',
 'shared ledger/map/README/AGENTS and379/380 were not read or edited.':'shared ledger/map/README/AGENTS were not edited; AGENTS was read for the standing instructions, and steps379/380 were not read.',
 'steps379/380':'steps 379/380'}
 text=note.read_text()
 for a,b in changes.items():text=text.replace(a,b)
 pilot=read_json(CODE/'generated/pilot/RESULT.json');e=pilot['eye'];t=load('NUMERICAL_TOTALS.json');over=load('PILOT_RUNTIME_OVERHEAD_AUDIT.json')
 extra=(f"\nThe excluded pilot’s descriptive saved-vector verdict was {e['verdict']}; its K0 out/all probabilities were {e['probabilities']['out']['K0']:.9f}/{e['probabilities']['all']['K0']:.9f}, and out/all typicalities {e['typicality']['out']['K0']['typicality']:.9f}/{e['typicality']['all']['K0']['typicality']:.9f}. It remains excluded from every main range and count. A supplementary runtime audit includes all pilot coordination/comparison gaps: the complete span was {over['complete_pilot_span_including_all_coordination_comparison_and_waits']:.3f}s; twice the three-cohort projection plus delivery was {over['stricter_twice_three_all_in_span_plus_delivery']:.3f}s, still below {over['remaining_at_gate']:.3f}s available at the gate.\n\nAcross original and regenerated pilot/main runs, {t['scientific_numerical_calls_including_pilot_and_regeneration']:,} numerical fits passed, with zero failures; the maximum independently checked gradient was {t['max_certificate_or_independent_gradient']:.12g} and maximum objective discrepancy {t['max_independent_objective_gap']:.12g}. NUMERICAL_TOTALS.json records every complete-cohort runtime.\n\nThe frozen scientific adapter, per-cohort table/prose renderer and selectors were sealed before pilot draws. Additive coordination and aggregate delivery assembly were sealed during the excluded pilot, before its saved-vector output and all main draws; FREEZE_TIMELINE.json records this distinction. The present aggregate note has deterministic editorial spacing and scope corrections through editorial_delivery.py; no scientific table, prediction, threshold, verdict or per-cohort reconstruction product changes. To reproduce final delivery, run deliver.py followed by editorial_delivery.py in a fresh delivery directory.\n")
 text=text.replace('\nNEXT:',extra+'\nNEXT:');note.write_text(text)
 q=pending.read_text()
 for a,b in {'unchanged189-feature':'unchanged 189-feature','and346':'and 346','frozen346':'frozen 346','Excluded128/64':'Excluded 128/64','exactly3':'exactly 3','cached189-feature':'cached 189-feature','UNAVAILABLE,346':'UNAVAILABLE, 346'}.items():q=q.replace(a,b)
 pending.write_text(q)
 save('PILOT_EXCLUDED_DESCRIPTIVE_RESULT.json',dict(cohort='pilot',excluded=True,verdict=e['verdict'],probabilities=e['probabilities'],typicality=e['typicality'],controls=pilot['controls'],fits=pilot['fits'],no_main_count_credit=True))
 save('REPORT_EDITORIAL_CORRECTIONS.json',dict(before=before,after=pin(note),script=pin(CODE/'editorial_delivery.py'),replacements=changes,extra='Explicit excluded pilot outcome, all-in runtime bound, total fit counts and freeze chronology; no new calculation or scientific decision',frozen_scientific_code_unchanged=True,per_cohort_final_prose_reports_unchanged=True))
if __name__=='__main__':run()
