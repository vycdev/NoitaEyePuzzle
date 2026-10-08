"""Evaluate only selections frozen for all four fresh controls."""
from collections import Counter
from datetime import datetime,timezone
import hashlib,importlib.util,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.read_bytes()).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
def physical(bodies,m):
 for b in bodies:
  last={}
  for q in b:
   ch=m[q]
   if last.get(ch)==q:return False
   last[ch]=q
 return True
def channel(bodies,m):
 sizes=Counter(m);total=0.
 for b in bodies:
  last={}
  for q in b:
   ch=m[q];den=sizes[ch]-(1 if ch in last else 0)
   if den<=0 or last.get(ch)==q:return {'legal':False,'log_probability':None}
   total-=math.log(den);last[ch]=q
 return {'legal':True,'log_probability':total}
def metric(case,truth,m,model):
 alpha=case['alphabet'];bodies=case['ciphertext_bodies'];want=truth['plain_bodies']
 got=[''.join(alpha[m[q]] for q in b) for b in bodies];matches=[sum(a==b for a,b in zip(x,y)) for x,y in zip(got,want)]
 truekey=[alpha.index(c) for c in truth['key_label_to_plain_character']];ch=channel(bodies,m)
 raw=sum(model.score(s) for s in got)
 return {'character_matches':sum(matches),'character_accuracy':sum(matches)/914,'per_body_matches':matches,
  'exact_bodies':sum(a==b for a,b in zip(got,want)),'all_8_bodies_exact':got==want,
  'exact_key_entries':sum(a==b for a,b in zip(m,truekey)),'key_entries':83,
  'complete_recovery':got==want and m==truekey,'physical_recency_legal':physical(bodies,m),
  'raw_contextual_log_mass':raw,'uniform_recency_log_probability':ch['log_probability'],'joint_objective':None if not ch['legal'] else raw+ch['log_probability']}
def main():
 selection=json.loads((OUT/'SELECTION.json').read_bytes());assert selection['status']=='FROZEN_BEFORE_TRUTH_ACCESS'
 started=json.loads((OUT/'STARTED.json').read_bytes())
 for p in selection['source_pins']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
 prepared=json.loads((OUT/'PREPARE_RESULT.json').read_bytes());fixture_raw=(OUT/'SOLVER_INPUT.json').read_bytes()
 assert sha(fixture_raw)==prepared['fixture_sha256']
 save('EVALUATION_STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'selection_sha256':sha(OUT/'SELECTION.json'),
  'fixture_sha256':prepared['fixture_sha256'],'expected_truth_sha256':prepared['truth_sha256'],
  'policy':'Read the separated truth only after the complete four-case selection freeze; score every frozen selected map and kernel standalone; never reselect.'})
 truth_raw=(OUT/'TRUTH_SEPARATE.json').read_bytes();assert sha(truth_raw)==prepared['truth_sha256']
 fixture=json.loads(fixture_raw)['cases'];truths={x['case_id']:x for x in json.loads(truth_raw)['cases']}
 spec=importlib.util.spec_from_file_location('contextual_model',OUT/'contextual_model.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 rows=[]
 for c in fixture:
  cid=c['case_id'];tr=truths[cid];lang='en' if cid.startswith('EN') else 'fi';model,word_meta=mod.load_context_model(lang)
  sr=next(x for x in selection['cases'] if x['case_id']==cid);sel=sr['selected_map'];lex=metric(c,tr,sel,model)
  base=json.loads((OUT/f'baseline_{cid}.json').read_bytes())['candidate'];soft=json.loads((OUT/f'soft_{cid}.json').read_bytes())['candidate'];standalones=[]
  standalones.append({'method':'baseline_unconstrained','native_quad_entropy_score':base.get('train_score'),'metrics':metric(c,tr,base['map'],model)})
  standalones.append({'method':'soft_unconstrained','native_quad_entropy_score':soft.get('train_score'),'metrics':metric(c,tr,soft['map'],model)})
  legal=soft.get('legal_best')
  if legal:
   if isinstance(legal.get('snapshot'),dict):legal=legal['snapshot']
   standalones.append({'method':'soft_legal_best','native_quad_entropy_score':legal.get('score'),'metrics':metric(c,tr,legal['map'],model)})
  ref=json.loads((OUT/f'refiner_{cid}.json').read_bytes())['result'];native_selected=next((x for x in ref['finalists'] if x['map']==sel),None);assert native_selected
  assert abs(lex['joint_objective']-native_selected['objective'])<1e-8
  rows.append({'case_id':cid,'source_fraction':c['source_fraction'],'seed':sr['seed'],'selected_contextual_refinement':lex,
   'native_final_objective':native_selected['objective'],'standalone_kernels':standalones,'word_model':word_meta,
   'baseline_status':sr['baseline_status'],'soft_status':sr['soft_status'],'refiner_status':sr['refiner_status']})
 result={'status':'EVALUATED_FROZEN_FRESH_SYNTHETIC_TRIAL','cases':rows,
  'contextual_complete_recovery_cases':sum(x['selected_contextual_refinement']['complete_recovery'] for x in rows),
  'baseline_complete_recovery_cases':sum(next(m for m in x['standalone_kernels'] if m['method']=='baseline_unconstrained')['metrics']['complete_recovery'] for x in rows),
  'soft_legal_complete_recovery_cases':sum(next((m for m in x['standalone_kernels'] if m['method']=='soft_legal_best'),{'metrics':{'complete_recovery':False}})['metrics']['complete_recovery'] for x in rows),
  'selection_unchanged':True,'truth_opened_after_selection_freeze':True,
  'scope':'Four fitted synthetic Kalevala controls at source fractions .675/.875. All 8 bodies fit; no holdout or Eye/private/raw/ninth/scratch input. This does not establish generalization or identify any private key.'}
 save('EVALUATION_RESULT.json',result);save('EVALUATION_COMPLETION.json',{'utc':datetime.now(timezone.utc).isoformat(),'status':result['status'],'result_sha256':sha(OUT/'EVALUATION_RESULT.json')})
 print(json.dumps({'status':result['status'],'contextual_exact':result['contextual_complete_recovery_cases'],'baseline_exact':result['baseline_complete_recovery_cases'],'soft_legal_exact':result['soft_legal_complete_recovery_cases'],'cases':[{'case_id':r['case_id'],'matches':r['selected_contextual_refinement']['character_matches'],'key':r['selected_contextual_refinement']['exact_key_entries'],'elapsed':r['selected_contextual_refinement']['joint_objective']} for r in rows]}))
if __name__=='__main__':main()
