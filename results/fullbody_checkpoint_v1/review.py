"""Saved-result and literal natural-witness review, no Eye input access."""
import hashlib
import importlib.util
import json
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
BENCH=ROOT/'results/fullbody_natural_benchmark_v1'
MENU=[('window','EN','new'),('window','FI','new'),('whole','EN','base'),('whole','EN','new'),('whole','FI','base'),('whole','FI','new')]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,v):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(v,f,indent=2);f.write('\n')
def main():
 selected=[BENCH/'STARTED.json',ROOT/'results/variable_unit_fullbody_gate_v1/COMPLETION.json',
  ROOT/'results/variable_unit_fullbody_audit_v1/EXECUTION.json',ROOT/'results/fullbody_integration_review_v1/COMPLETION.json',
  ROOT/'results/fullbody_integration_review_v1/SOLVER_COMPLETION.json',ROOT/'results/coordinate_triplet_design_v1/INCIDENT.json',
  ROOT/'results/language_constraint_design_v1/attempt_v3/STARTED.json',ROOT/'results/language_constraint_design_v1/attempt_v3/vowel_harmony_gate.py']
 for stage,lang,variant in MENU:
  case=BENCH/f'{stage}_{lang}_{variant}'
  selected.extend([case/'EXECUTION.json',case/'PROCESS_STATUS.json',case/'RESULT.json'])
 save('REVIEW_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'driver_sha256':sha(Path(__file__)),
  'pins':{p.relative_to(ROOT).as_posix():sha(p) for p in selected},
  'menu':'Verify all six fixed benchmark cases and source identities, independently reconstruct four successful literal source witnesses, compare node counts, verify finite synthetic receipts, classify source-only/deferred/quarantined branches. Only the two pinned public reference books may be read; no Eye/raw/ninth/private input.'})
 save('REVIEW_EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})
 manifest=read(BENCH/'STARTED.json')
 for path,expected in manifest['pins'].items():assert sha(ROOT/path)==expected,path
 source={}
 for lang,entry in manifest['corpora'].items():
  p=ROOT/entry['path'];assert sha(p)==entry['sha256']
  lines=p.read_text(encoding='utf-8').splitlines()
  first=[i for i,s in enumerate(lines) if s.startswith('*** START OF THE PROJECT GUTENBERG EBOOK ') and s.rstrip().endswith('***')]
  last=[i for i,s in enumerate(lines) if s.startswith('*** END OF THE PROJECT GUTENBERG EBOOK ') and s.rstrip().endswith('***')]
  assert len(first)==len(last)==1 and first[0]<last[0]
  text=unicodedata.normalize('NFC',unicodedata.normalize('NFC','\n'.join(lines[first[0]+1:last[0]])).upper())
  source[lang]=''.join(c for c in text if c in entry['alphabet'])
  assert len(source[lang])==entry['length']
 rows=[];literal_messages=0
 for stage,lang,variant in MENU:
  case=BENCH/f'{stage}_{lang}_{variant}';r=read(case/'RESULT.json');ps=read(case/'PROCESS_STATUS.json')
  assert ps['status']=='PROCESS_COMPLETE' and ps['returncode']==0
  assert (r['stage'],r['language'],r['variant'])==(stage,lang,variant)
  if r['status']=='MATCHED_FINITE_SOURCE':
   entry=manifest['corpora'][lang];data=read(ROOT/f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json')
   plant=data['plant'];key={int(k):v for k,v in r['solver']['key'].items()}
   used=set(c for b in plant['bodies'] for c in b)
   assert set(key)==used and all(1<=len(v)<=3 for v in key.values())
   assert all(key[c]==data['dictionary'][c] for c in used)
   text=source[lang][entry['start']:entry['start']+8000] if stage=='window' else source[lang]
   decoded=[''.join(key[c] for c in b) for b in plant['bodies']]
   assert decoded==plant['plaintexts']==r['decoded']
   base=entry['start'] if stage=='whole' else 0
   expected=[[a+base,b+base] for a,b in zip(plant['starts'],plant['ends'])]
   assert r['spans']==expected
   for plain,(a,b) in zip(decoded,r['spans']):assert text[a:b]==plain;literal_messages+=1
   assert all(r['checks'].values())
  else:
   assert lang=='EN' and stage=='whole' and r['status']=='UNKNOWN_NODE_CAP'
   assert r['solver']['nodes']==200000 and r['solver']['key'] is None and r['decoded'] is None
  rows.append({'case':case.name,'status':r['status'],'nodes':r['solver']['nodes'],'seconds':r['elapsed_seconds'],
   'used_labels':len(r['used_labels']),'placement_gate_metrics':r['solver'].get('placement_gate_metrics')})
 assert literal_messages==32
 assert rows[4]['nodes']-rows[5]['nodes']==47
 synth=read(ROOT/'results/variable_unit_fullbody_gate_v1/COMPLETION.json')
 assert synth['status']=='PASS' and synth['tiny_mask_comparisons']==123571
 assert synth['summary']['wrong_maps']==80 and synth['summary']['fullbody_rejects_after_unary_and_motif_pass']==52
 assert all(len(p['positive'])==9 and p['labels']==83 and p['events']==914 for p in synth['plants'])
 peer=read(ROOT/'results/variable_unit_fullbody_audit_v1/EXECUTION.json')
 assert peer['counts']['exact_bitset_agreements']==peer['counts']['rows']==24
 assert peer['sha256']==peer['source_pin_rechecked']==sha(ROOT/'results/variable_unit_fullbody_gate_v1/gate.py')
 cache=read(ROOT/'results/fullbody_integration_review_v1/COMPLETION.json')
 controls=read(ROOT/'results/fullbody_integration_review_v1/SOLVER_COMPLETION.json')
 assert cache['status']==controls['status']=='PASS' and cache['random_mask_comparisons']==512
 vp=ROOT/'results/language_constraint_design_v1/attempt_v3/vowel_harmony_gate.py'
 vs=read(vp.parent/'STARTED.json');assert sha(vp)==vs['source_sha256']
 spec=importlib.util.spec_from_file_location('vowel_review',vp);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
 assert len(v.POSITIVE)==6 and len(v.NEGATIVE)==4
 assert all(v.simple_finnish_word_ok(x) for x in v.POSITIVE) and not any(v.simple_finnish_word_ok(x) for x in v.NEGATIVE)
 incident=read(ROOT/'results/coordinate_triplet_design_v1/INCIDENT.json')
 assert 'instruction breach' in incident['classification']
 save('REVIEW_RESULT.json',{'status':'PASS_SCOPED_REVIEW','previous_goal_turn':'PROGRESS','goal':'ACTIVE_UNSOLVED',
  'synthetic_gate':{'tiny_masks':123571,'independent_masks':24,'independent_start_positions':143,'bounded_cache_random_masks':512,
   'generated_plants':4,'events_per_plant':914,'labels_per_plant':83,'true_partial_keys_per_plant':9,
   'wrong_maps':80,'new_rejections_after_two_old_checks_pass':52},
  'natural_benchmark':{'cases':rows,'independently_checked_literal_messages':32,'same_used_key_and_spans':True,
   'english_both_unknown_at_200000_nodes':True,'finnish_node_reduction':47,
   'material_search_improvement_demonstrated':False,'single_run_wall_times':'Descriptive only; no stable timing ratio or significance claim.'},
  'source_only_branches':{'wheel':'No new tractable invariant established. Joint eight-body translated-support optimization is unimplemented and uncalibrated.',
   'finnish':'Ten finite word controls pass. Historical grammar supports simple-word vowel harmony, but independent word boundaries, normalization and exception handling are prerequisites. No Eye language test.',
   'reference':'https://www.gutenberg.org/files/59795/59795-h/59795-h.htm'},
  'quarantine':{'directory':'results/coordinate_triplet_design_v1','decision':'NOT_ADMITTED_AS_EXCLUSION',
   'reason':'Worker accessed the isolated reused first-eight snapshot despite assignment prohibition, without synthetic controls. Original result and incident preserved; its wording does not alter accepted research conclusions.'},
  'provenance_limits':['First compact peer STARTED pins producer but not oracle/driver hashes; its limited provenance remains disclosed. The later root512-case and solver controls have complete source pins.',
   'Producer integration control attempt1 failed parsing; attempt2 remains unexecuted and was superseded by root controlled integration proof.'],
  'new_authorized_actual_search':False,'eye_solution':False,
  'next':'Do not repeat the capped Eye search. A cheaper placement check tied to the currently anchored span is a possible new design; it needs a separate prospective correctness and full-source capability test.'})
 print(json.dumps({'status':'PASS_SCOPED_REVIEW','literal_messages':32,'material_search_gain':False,'eye_solution':False}))
if __name__=='__main__':main()
